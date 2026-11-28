"""Deterministic endpoint and site screening. No AI or hand-labelled candidate rows."""
import collections
import calendar
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import random
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
AS_OF = dt.date(2026, 11, 28)
FIRST = dt.date(2023, 1, 1)
FRESH = AS_OF - dt.timedelta(days=365)
VERY_RECENT = AS_OF - dt.timedelta(days=180)
COUNTRIES = set('Austria|Belgium|Bulgaria|Croatia|Cyprus|Czechia|Czech Republic|Denmark|Estonia|Finland|France|Germany|Greece|Hungary|Iceland|Ireland|Italy|Latvia|Liechtenstein|Lithuania|Luxembourg|Malta|Netherlands|Norway|Poland|Portugal|Romania|Slovakia|Slovenia|Spain|Sweden|Switzerland|United Kingdom'.split('|'))
STATUSES = {'RECRUITING', 'ENROLLING_BY_INVITATION', 'ACTIVE_NOT_RECRUITING', 'COMPLETED'}
INFECTION = re.compile(r'surgical[ -]site(?: wound)? infections?|post[ -]?operative (?:bacterial |wound |surgical site )?infections?|post[ -]?operative infectious complications|post[ -]?surgical infections?|wound infections?|\bSSI(?:s)?\b', re.I)
SURGERY = re.compile(r'surger|surgical|post[ -]?operat|peri[ -]?operat|resection|arthroplast|laparotom|laparoscop|caesarean|cesarean|transplant', re.I)
THIRTY = re.compile(r'\b30(?:th)?\s*(?:post[ -]?operative\s*)?days?\b|\b(?:post[ -]?operative\s*)?days?\s*(?:0\s*[-–]\s*)?30\b|\bPOD\s*30\b', re.I)
EXISTING_INFECTION = re.compile(r'infective endocarditis|osteomyelitis|periprosthetic joint infection|prosthetic joint infection|infected (?:prosthes|implant)|infectious endocarditis|peritonitis', re.I)
MINOR = re.compile(r'wisdom teeth|third molar|dental extraction|tooth extraction|dental implant|periodontal|endodontic', re.I)
READMISSION = re.compile(r'\bre[ -]?admi(?:ssion|ssions|tted)\b', re.I)
LOS = re.compile(r'\b(?:length|duration) of (?:hospital |inpatient |post[ -]?operative )?stay\b|\bhospital stay\b|hospitali[sz]ation (?:duration|length)|days (?:spent )?in hospital', re.I)
ICU = re.compile(r'(?:admi(?:ssion|tted)|transfer).{0,45}(?:\bICU\b|intensive care)|(?:\bICU\b|intensive care).{0,25}admission', re.I)
DELAY = re.compile(r'(?:time|delay).{0,70}diagnos|diagnos.{0,35}delay', re.I)
LABELS = {'readmission':'Readmission', 'length_of_stay':'Hospital stay', 'icu_admission':'ICU admission', 'diagnosis_timing':'Infection diagnosis timing'}
PARTNERS = json.loads((ROOT / 'data/partner-exclusions.json').read_text())['rules']

def norm(v):
    return re.sub(r'\s+', ' ', str(v or '')).strip()

def key(v):
    s = ''.join(x for x in unicodedata.normalize('NFKD', norm(v).casefold()) if not unicodedata.combining(x))
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

def date(v):
    try:
        return dt.date.fromisoformat(v) if isinstance(v, str) and len(v) == 10 else None
    except ValueError:
        return None

def date_upper(v):
    """Latest possible day for a partial date, without inventing day precision."""
    if date(v):
        return date(v)
    try:
        if isinstance(v, str) and re.fullmatch(r'\d{4}-\d{2}', v):
            year, month = map(int, v.split('-'))
            return dt.date(year, month, calendar.monthrange(year, month)[1])
        if isinstance(v, str) and re.fullmatch(r'\d{4}', v):
            return dt.date(int(v), 12, 31)
    except ValueError:
        pass
    return None

def partner_match(facility, city, country):
    for r in PARTNERS:
        if country and country != r['country']:
            continue
        if re.search(r['pattern'], key(facility), re.I) and (not r['city_pattern'] or re.search(r['city_pattern'], key(city), re.I)):
            return r['label']
    return None

def evidence(o, field):
    return {'field': field, 'measure': norm(o.get('measure')), 'time_frame': norm(o.get('timeFrame'))}

def outcome_matches(p):
    found = {'infection_30d': [], **{k:[] for k in LABELS}}
    title = p.get('identificationModule', {}).get('briefTitle', '')
    conditions = ' '.join(p.get('conditionsModule', {}).get('conditions', []))
    surgical_context = bool(SURGERY.search(title + ' ' + conditions))
    for group in ('primaryOutcomes', 'secondaryOutcomes', 'otherOutcomes'):
        for i, o in enumerate(p.get('outcomesModule', {}).get(group, [])):
            measure = norm(o.get('measure'))
            field = f'outcomesModule.{group}[{i}]'
            # Headings only determine endpoints. A passing mention in narrative text earns no point.
            is_infection = bool(INFECTION.search(measure)) or (surgical_context and bool(re.search(r'^(?:incidence|rate|number|occurrence|frequency)?\s*(?:of )?(?:postoperative )?(?:infectious complications|infections)\b', measure, re.I)))
            # An infection-related readmission/accuracy/cost endpoint is not itself an infection-incidence endpoint.
            infection_proxy = READMISSION.search(measure) or LOS.search(measure) or ICU.search(measure) or DELAY.search(measure) or re.search(r'accuracy|sensitivity|specificity|predictive value|\bcost', measure, re.I)
            if is_infection and not infection_proxy and THIRTY.search(norm(o.get('timeFrame'))):
                found['infection_30d'].append(evidence(o, field))
            if READMISSION.search(measure):
                found['readmission'].append(evidence(o, field))
            if LOS.search(measure) and not (re.search(r'\bICU\b|intensive care', measure, re.I) and not re.search(r'hospital|overall|total|ward', measure, re.I)):
                found['length_of_stay'].append(evidence(o, field))
            if ICU.search(measure):
                found['icu_admission'].append(evidence(o, field))
            if DELAY.search(measure) and re.search(r'infect|\bSSI\b', measure, re.I):
                found['diagnosis_timing'].append(evidence(o, field))
    return found

def screen_study(raw):
    p = raw.get('protocolSection', {})
    ident = p.get('identificationModule', {})
    nct, title = norm(ident.get('nctId')), norm(ident.get('briefTitle'))
    if not re.fullmatch(r'NCT\d{8}', nct) or not title:
        return None, 'Missing identifier or title'
    st = p.get('statusModule', {})
    first = date(st.get('studyFirstPostDateStruct', {}).get('date'))
    update = date(st.get('lastUpdatePostDateStruct', {}).get('date'))
    if not first or not FIRST <= first <= AS_OF:
        return None, 'First posted outside 2023–28 Nov 2026 or date missing'
    if not update or not FRESH <= update <= AS_OF:
        return None, 'Record update older than one year, missing or future-dated'
    status = st.get('overallStatus', '')
    if status not in STATUSES:
        return None, 'Not recruiting, ongoing or completed: pending/unknown/stopped excluded'
    design = p.get('designModule', {})
    if not (design.get('studyType') == 'INTERVENTIONAL' or (design.get('studyType') == 'OBSERVATIONAL' and design.get('designInfo', {}).get('timePerspective') == 'PROSPECTIVE')):
        return None, 'Not an interventional trial or explicitly prospective observational study'
    completion = st.get('completionDateStruct', {})
    completed = date_upper(completion.get('date'))
    if status != 'COMPLETED' and completed and completed < AS_OF and completion.get('type') == 'ESTIMATED':
        return None, 'Ongoing label but estimated study completion has passed'
    if status == 'COMPLETED' and (not completed or completed < FIRST or completed > AS_OF):
        return None, 'Completed study has missing, old or future completion date'
    elig = p.get('eligibilityModule', {})
    min_age = norm(elig.get('minimumAge'))
    age_match = re.fullmatch(r'(\d+) Years', min_age)
    adult = bool(age_match and int(age_match.group(1)) >= 18) or (not min_age and 'ADULT' in elig.get('stdAges', []) and 'CHILD' not in elig.get('stdAges', []))
    if not adult or elig.get('healthyVolunteers') is True:
        return None, 'Adult patient population not established or healthy volunteers allowed'
    context = title + ' ' + ' '.join(p.get('conditionsModule', {}).get('conditions', []))
    if EXISTING_INFECTION.search(context):
        return None, 'Treating an established implant/bone/endocardial infection or peritonitis'
    if MINOR.search(context):
        return None, 'Dental procedure outside inpatient surgical focus'
    sponsor_mod = p.get('sponsorCollaboratorsModule', {})
    sponsor = norm(sponsor_mod.get('leadSponsor', {}).get('name'))
    if re.search(r'healthplus', json.dumps(sponsor_mod), re.I):
        return None, 'Healthplus already named as sponsor/collaborator'
    matches = outcome_matches(p)
    if not matches['infection_30d']:
        return None, 'No explicitly named infection endpoint with a 30-day window'
    endpoint_count = sum(bool(matches[k]) for k in LABELS)
    if endpoint_count == 0:
        return None, 'No additional named Healthplus outcome: stay/readmission/ICU/diagnosis time'
    locs = p.get('contactsLocationsModule', {}).get('locations', [])
    if not any(x.get('country') in COUNTRIES for x in locs):
        return None, 'No location in EU/EEA, UK or Switzerland'
    return {'nct_id': nct, 'title': title, 'status': status, 'first_posted': first.isoformat(), 'updated': update.isoformat(), 'sponsor': sponsor,
            'completion': completion.get('date', ''), 'completion_type': completion.get('type', ''),
            'outcomes': matches, 'endpoint_count': endpoint_count, 'recent_update': int(update >= VERY_RECENT),
            'source_url': f'https://clinicaltrials.gov/study/{nct}', 'p': p}, None

def get_contact(p, loc):
    candidates = [(x, 'Site contact') for x in loc.get('contacts', [])]
    candidates += [(x, 'Central study contact; local introduction needed') for x in p.get('contactsLocationsModule', {}).get('centralContacts', [])]
    candidates += [(x, 'Study official; contact details in registry') for x in p.get('contactsLocationsModule', {}).get('overallOfficials', [])]
    for c, level in candidates:
        if norm(c.get('name')):
            return norm(c['name']), level
    return '', 'No named contact in registry'

def csv_row(r):
    out = {k:r[k] for k in ['rank','facility','city','country','score','endpoint_count','site_recruiting','recent_update','nct_id','title','status','site_status','first_posted','updated','completion','completion_type','sponsor','contact_name','contact_scope','source_url']}
    for kind in ['infection_30d', *LABELS]:
        out[kind] = ' | '.join(f'{e["measure"]} [{e["time_frame"]}]' for e in r['outcomes'][kind])
    return out

def main():
    cached = ROOT / '.cache/studies.json'
    if not cached.exists():
        raise SystemExit('Run python scripts/fetch.py to retrieve the public registry data first.')
    raw = json.loads(cached.read_text())
    retrieval = json.loads((ROOT / 'data/retrieval.json').read_text())
    seen_studies, seen_sites = set(), set()
    study_drops, site_drops = collections.Counter(), collections.Counter()
    audit, kept, accepted_studies = [], [], []
    duplicate_studies = 0
    for item in raw:
        nct = item.get('protocolSection', {}).get('identificationModule', {}).get('nctId', '')
        if nct in seen_studies and nct:
            duplicate_studies += 1
            audit.append({'nct_id': nct, 'level':'study', 'reason':'Duplicate NCT identifier'})
            continue
        seen_studies.add(nct)
        r, reason = screen_study(item)
        if reason:
            study_drops[reason] += 1
            audit.append({'nct_id':nct, 'level':'study', 'reason':reason})
            continue
        accepted_studies.append(nct)
        p = r.pop('p')
        for loc in p.get('contactsLocationsModule', {}).get('locations', []):
            facility, city, country = norm(loc.get('facility')), norm(loc.get('city')), norm(loc.get('country'))
            reason = None
            if country not in COUNTRIES:
                reason = 'Outside EU/EEA, UK or Switzerland'
            elif not facility or not city:
                reason = 'Missing facility or city; no inferred replacement'
            elif partner_match(facility, city, country):
                reason = 'Publicly named Healthplus partner: ' + partner_match(facility, city, country)
            elif loc.get('status') in {'WITHDRAWN','TERMINATED','SUSPENDED'}:
                reason = 'Site withdrawn, terminated or suspended'
            elif re.search(r'\bMD\s+PhD\b|,\s*MD\b|,\s*PhD\b', facility, re.I):
                reason = 'Facility field contains an individual with qualifications'
            identity = (nct, key(facility), key(city), country)
            if not reason and identity in seen_sites:
                reason = 'Duplicate study–facility–city–country row'
            if reason:
                site_drops[reason] += 1
                audit.append({'nct_id':nct, 'facility':facility, 'city':city, 'country':country, 'level':'site', 'reason':reason})
                continue
            seen_sites.add(identity)
            name, scope = get_contact(p, loc)
            site_recruiting = int(loc.get('status') == 'RECRUITING' and r['status'] == 'RECRUITING')
            kept.append({**r, 'facility':facility, 'city':city, 'country':country, 'site_status':loc.get('status', 'NOT_REPORTED'),
                         'contact_name':name, 'contact_scope':scope, 'site_recruiting':site_recruiting,
                         'score':r['endpoint_count'] + r['recent_update'] + site_recruiting,
                         'site_key':'|'.join([key(facility), key(city), country])})
    groups = collections.defaultdict(list)
    for r in kept:
        groups[r['site_key']].append(r)
    best_rows = []
    for members in groups.values():
        members.sort(key=lambda r:(-r['score'], -r['endpoint_count'], -date(r['updated']).toordinal(), r['nct_id']))
        best = dict(members[0])
        best['matching_studies'] = len({r['nct_id'] for r in members})
        best['study_ids'] = sorted({r['nct_id'] for r in members})
        best_rows.append(best)
    best_rows.sort(key=lambda r:(-r['score'], -r['endpoint_count'], -r['matching_studies'], -date(r['updated']).toordinal(), r['country'], key(r['facility']), r['nct_id']))
    ranks = {r['site_key']:i+1 for i,r in enumerate(best_rows)}
    for r in best_rows + kept:
        r['rank'] = ranks[r['site_key']]
    kept.sort(key=lambda r:(r['rank'], -r['score'], r['nct_id']))
    recommendations, selected_trials, selected_contacts, selected_sponsors = [], set(), set(), set()
    for r in best_rows:
        contact = key(r['contact_name'])
        if r['nct_id'] in selected_trials or (contact and contact in selected_contacts) or key(r['sponsor']) in selected_sponsors:
            continue
        recommendations.append(r)
        selected_trials.add(r['nct_id']); selected_contacts.add(contact); selected_sponsors.add(key(r['sponsor']))
        if len(recommendations) == 3:
            break
    sample = random.Random(20261128).sample(kept, min(10, len(kept)))
    stats = {'records_pulled':len(raw), 'duplicate_studies':duplicate_studies, 'unique_studies':len(raw)-duplicate_studies,
             'studies_passing_endpoint_screen':len(accepted_studies), 'study_drop_reasons':dict(study_drops),
             'site_drop_reasons':dict(site_drops), 'site_rows_kept':len(kept), 'unique_sites':len(best_rows),
             'unique_studies_kept':len({r['nct_id'] for r in kept}), 'countries':len({r['country'] for r in kept}),
             'missing_named_contact':sum(not r['contact_name'] for r in kept), 'missing_site_status':sum(r['site_status']=='NOT_REPORTED' for r in kept),
             'recruiting_sites':sum(bool(r['site_recruiting']) for r in best_rows), 'uk_sites':sum(r['country']=='United Kingdom' for r in best_rows),
             'as_of':AS_OF.isoformat(), 'source_retrieved':retrieval['finished_utc'], 'sample_seed':20261128}
    unique_kept = {r['nct_id']:r for r in kept}
    stats['study_endpoint_counts'] = {k:sum(bool(r['outcomes'][k]) for r in unique_kept.values()) for k in LABELS}
    assert stats['unique_studies'] == sum(study_drops.values()) + len(accepted_studies)
    analysis = {'stats':stats, 'ranked_sites':best_rows, 'rows':kept, 'top_three':recommendations, 'random_sample':sample,
                'scope_countries':sorted(COUNTRIES), 'labels':LABELS}
    (ROOT / 'data/analysis.json').write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + '\n')
    (ROOT / 'data/exclusions.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n')
    flat = [csv_row(r) for r in kept]
    if not flat or len(recommendations) != 3:
        raise RuntimeError('Insufficient eligible data; do not publish a padded shortlist.')
    with (ROOT / 'periscope-trials.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(flat[0])); writer.writeheader(); writer.writerows(flat)
    report = ['# Data quality report', '', f'As of {AS_OF.isoformat()}. Retrieved {retrieval["finished_utc"]}.', '',
              f'{len(raw):,} registry records pulled; {len(accepted_studies)} studies pass the endpoint screen; {len(kept)} study–site rows retained, representing {len(best_rows)} distinct facility/city/country names across {stats["unique_studies_kept"]} studies. These are registry site names, not a verified count of unique institutions: aliases can remain.', '',
              '## Study exclusions (first failing rule only)', '', '| Reason | Rows |', '|---|---:|']
    report += [f'| {reason} | {count} |' for reason,count in study_drops.items()]
    report += ['', f'Duplicate NCT identifiers: {duplicate_studies}.', '', '## Site exclusions (after study screening)', '', '| Reason | Rows |', '|---|---:|']
    report += [f'| {reason} | {count} |' for reason,count in site_drops.items()]
    report += ['', '## Missing fields and identity handling', '', f'{stats["missing_named_contact"]} retained study–site rows have no named registry contact; {stats["missing_site_status"]} do not report a site-specific status. No contacts, dates or locations are invented. Missing city/facility rows are dropped. Whitespace, accents, case and punctuation are normalised only for deduplication; original display names are retained. Different names are not merged through speculative fuzzy matching.', '',
               'A contact is either explicitly attached to that site or clearly labelled as central/study-level. The published brief links back to the registry for contact details. No email addresses or telephone numbers are republished.', '',
               '## Ten reproducibly sampled retained rows', '', 'Seed 20261128; sampled after deduplication, without replacement. Check the endpoint heading and its time window in each linked registry record.', '',
               '| Site | Trial | Infection endpoint / window | Other endpoints | Score |', '|---|---|---|---|---:|']
    for r in sample:
        e = r['outcomes']['infection_30d'][0]
        others = ', '.join(v for k,v in LABELS.items() if r['outcomes'][k])
        clean = lambda v: str(v).replace('|','/').replace('\n',' ')
        report.append(f'| {clean(r["facility"])} ({r["country"]}) | [{r["nct_id"]}]({r["source_url"]}) | {clean(e["measure"])} / {clean(e["time_frame"])} | {others} | {r["score"]}/6 |')
    report += ['', '## Reproducibility', '', 'The complete search query and pagination URLs, retrieval timestamps and original-response SHA-256 hashes are in data/retrieval.json. Every exclusion is in data/exclusions.json. scripts/fetch.py downloads all pages; scripts/screen.py applies all rules and produces this report, the cleaned CSV and the ranked data. Raw downloads are cached locally and are not published. A later refresh can change registry contents; it must create a new dated analysis.', '', '## Interpretation', '',
               'The 30-day infection endpoint is mandatory. The six-point score awards one point each for explicitly named readmission, hospital stay, ICU admission and infection-diagnosis timing outcomes, one for an update within 180 days, and one for site-specific recruiting status consistent with overall recruiting status. Outcome points come from endpoint headings, not incidental narrative mentions. All additional outcome windows are displayed; they need not be 30 days. Composite endpoints may contain infections alongside other complications: the quoted heading is retained, not re-labelled as a separate infection measure.', '',
               'These are registered measurement plans, not evidence that data have already been collected, recruitment is successful or datasets are available. No patient numbers, clinical effectiveness, EHR compatibility, hospital willingness, staff availability or UK hiring eligibility are inferred. Public partner exclusions are incomplete if partnerships are undisclosed or names differ. Sites in the same multicentre protocol share a measurement plan; they are not independent studies. Top-three recommendations use distinct study identifiers, named contacts and lead sponsors to avoid three approaches into one network.', '']
    (ROOT / 'QUALITY_REPORT.md').write_text('\n'.join(report))
    print(json.dumps(stats, indent=2))
    print('\nTOP THREE')
    for r in recommendations:
        print(r['rank'], r['facility'], r['country'], r['score'], r['nct_id'], r['contact_name'])
    print('\nTEN RANDOM KEPT ROWS')
    for r in sample:
        print(json.dumps({'site':r['facility'], 'nct':r['nct_id'], 'infection':r['outcomes']['infection_30d'][0], 'score':r['score'], 'source':r['source_url']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
