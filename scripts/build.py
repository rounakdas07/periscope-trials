"""Render the entire research brief as static HTML, plus exact-template outreach."""
import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = 'https://rounakdas07.github.io/periscope-trials/'
REPO = 'https://github.com/rounakdas07/periscope-trials'
FUNDING = 'https://www.healthplus.ai/resources/news/healthplus.ai-welcomes-bvp-and-noso-capital-as-new-investor'
EVIDENCE = 'https://www.healthplus.ai/resources/insights/validated-ai-decision-support-to-clinical-evidence'
esc = lambda s: html.escape(str(s), quote=True)
PEOPLE = [
    ('Bart Geerts','Bart','CEO and co-founder','https://nl.linkedin.com/in/bfgeerts'),
    ('Bart Steverink','Bart','CTO and co-founder','https://nl.linkedin.com/in/bartsteverink'),
    ('Hein Schepens','Hein','Chief Operating Officer','https://nl.linkedin.com/in/hein-schepens-53875221'),
    ('Kim van den Wijngaard','Kim','Chief Commercial Officer','https://nl.linkedin.com/in/kvandenwijngaard'),
    ('Siri van der Meijden','Siri','Head of Clinical Affairs','https://nl.linkedin.com/in/sirivandermeijden')
]
CONTEXTS = ['39 sites with matching trial outcomes', 'trial teams tracking surgical infections', 'sites for surgical infection studies']

def message(name, context):
    return f'{name}, I’m a 19-year-old second-year medical student at Nottingham. I built this to show {context}. {LIVE}\n\nI want to learn on a team like Healthplus.ai’s. If you’d let me help part-time, unpaid, I’ll earn a spot.\n\nThanks, Rounak'

def main():
    a = json.loads((ROOT/'data/analysis.json').read_text())
    st = a['stats']; labels = a['labels']; top = a['top_three']
    assert st['site_rows_kept'] == 39, 'Update the dated outreach context after a changed data pull.'
    table = []
    for r in a['ranked_sites']:
        first = r['outcomes']['infection_30d'][0]
        endpoints = ''.join(f'<li><strong>{esc(label)}</strong>: {esc(r["outcomes"][kind][0]["time_frame"])}</li>' for kind,label in labels.items() if r['outcomes'][kind])
        status = r['site_status'].replace('_',' ').lower().capitalize()
        if r['site_status'] == 'NOT_REPORTED': status = 'Site status not reported'
        contact = f'<strong>{esc(r["contact_name"])}</strong><span>{esc(r["contact_scope"])}</span>' if r['contact_name'] else 'No named contact supplied'
        breakdown = f'{r["endpoint_count"]} outcome + {r["recent_update"]} recent update + {r["site_recruiting"]} recruiting'
        table.append(f'''<tr data-nct="{r['nct_id']}" data-rank="{r['rank']}">
<td class="rank" data-label="Rank">{r['rank']}</td>
<th scope="row" data-label="Registry site"><span class="facility">{esc(r['facility'])}</span><span class="place">{esc(r['city'])}, {esc(r['country'])}</span><span class="score">{r['score']}/6 <span class="muted">({esc(breakdown)})</span></span></th>
<td data-label="Registered infection endpoint"><a href="{esc(r['source_url'])}">{esc(r['nct_id'])}</a><span class="trial-title">{esc(r['title'])}</span><span class="endpoint">{esc(first['measure'])}</span><span class="window">{esc(first['time_frame'])}</span></td>
<td data-label="Other relevant outcomes"><ul class="outcomes">{endpoints}</ul></td>
<td data-label="Activity and contact"><span>{esc(status)}</span><br><span class="muted">Study: {esc(r['status'].replace('_',' ').lower())}<br>Updated {esc(r['updated'])}</span><span class="contact">{contact}</span><a class="contact-link" href="{esc(r['source_url'])}#contacts-and-locations">Registry contact details</a></td>
</tr>''')
    # Recommendations are generated from the ranking, not hand-picked hospital rows.
    recs = []
    for r in top:
        endpoint_text = ' and '.join(label.lower() for kind,label in labels.items() if r['outcomes'][kind])
        recs.append(f'<li><a href="{esc(r["source_url"])}"><strong>{esc(r["facility"])}</strong></a> — {esc(endpoint_text)} alongside a registered 30-day infection assessment; {esc(r["contact_name"])} is the named site contact ({r["score"]}/6).</li>')
    drop_rows = ''.join(f'<tr><td>{esc(reason)}</td><td>{n:,}</td></tr>' for reason,n in st['study_drop_reasons'].items())
    csv_data = base64.b64encode((ROOT/'periscope-trials.csv').read_bytes()).decode()
    contents = f'''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>39 European trial-site matches for infection research | Rounak Das</title>
<meta name="description" content="An independent research brief for Healthplus.ai: 2,684 public trial records screened to 39 European site records across 10 studies, with source-linked outcomes and contact routes.">
<meta name="color-scheme" content="light"><style>
:root{{--ink:#20211f;--muted:#62645f;--rule:#d8d9d3;--accent:#235e51;--paper:#fff;}}
*{{box-sizing:border-box}}html{{background:var(--paper);color:var(--ink);scroll-behavior:smooth}}body{{font-family:Georgia,'Times New Roman',serif;font-size:17px;line-height:1.6;margin:0}}main{{max-width:1180px;margin:auto;padding:48px 44px 64px}}a{{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:3px}}a:hover{{text-decoration-thickness:2px}}a:focus-visible{{outline:2px solid var(--accent);outline-offset:4px}}h1{{font-weight:normal;font-size:clamp(30px,3.5vw,46px);line-height:1.13;letter-spacing:-.025em;max-width:960px;margin:0 0 18px}}h2{{font-size:25px;font-weight:normal;line-height:1.25;margin:34px 0 12px}}p{{margin:0 0 15px}}.byline{{color:var(--muted);font-size:15px;padding-bottom:20px;border-bottom:2px solid var(--ink);margin-bottom:23px}}.summary{{max-width:950px;font-size:19px;line-height:1.55}}.recommendations{{max-width:1000px;margin:14px 0 25px;padding-left:24px}}.recommendations li{{padding:3px 0 7px}}.finding{{padding:15px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);max-width:1000px;margin-bottom:29px}}.reading-note{{color:var(--muted);font-size:14px;max-width:1000px;margin-bottom:14px}}table{{border-collapse:collapse;width:100%;font-size:14px;line-height:1.45}}thead th{{text-align:left;vertical-align:bottom;padding:10px 10px;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink);font-weight:normal;color:var(--muted)}}tbody td,tbody th{{vertical-align:top;text-align:left;border-bottom:1px solid var(--rule);padding:17px 10px;font-weight:normal}}.rank{{width:4%;color:var(--muted);font-variant-numeric:tabular-nums}}tbody th{{width:22%}}tbody td:nth-child(3){{width:32%}}tbody td:nth-child(4){{width:20%}}tbody td:nth-child(5){{width:22%}}.facility{{display:block;font-weight:bold;font-size:16px;line-height:1.3}}.place,.score,.trial-title,.endpoint,.window,.contact,.contact span{{display:block}}.place{{color:var(--muted);margin:5px 0 9px}}.score{{font-size:13px}}.score .muted{{display:block}}.trial-title{{margin:5px 0 10px;color:var(--muted);font-size:12px;line-height:1.4}}.endpoint{{font-size:14px}}.window{{color:var(--muted);font-size:13px;margin-top:5px}}.outcomes{{margin:0;padding-left:15px}}.outcomes li{{margin-bottom:7px}}.contact{{margin-top:12px}}.contact span{{font-size:12px;color:var(--muted);margin-top:4px}}.contact-link{{display:block;margin-top:6px;font-size:12px}}.muted{{color:var(--muted)}}.method{{border-top:2px solid var(--ink);margin-top:38px;padding-top:4px;max-width:960px;font-size:15px}}.method h3{{font-size:17px;margin:20px 0 7px}}.method ul{{padding-left:22px}}.method table{{max-width:780px;margin:15px 0}}.method td,.method th{{width:auto!important;padding:8px}}.method td:last-child{{text-align:right;font-variant-numeric:tabular-nums}}.author{{border-top:1px solid var(--rule);margin-top:30px;padding-top:19px;max-width:870px;font-size:15px}}.download{{display:inline-block;margin-top:13px;font-weight:bold;font-size:16px}}footer{{font-size:12px;color:var(--muted);margin-top:28px}}.skip{{position:absolute;top:-80px;left:20px;background:white;padding:10px}}.skip:focus{{top:10px}}@media(max-width:760px){{main{{padding:28px 20px 44px}}body{{font-size:16px}}.summary{{font-size:17px}}.byline{{font-size:13px}}h2{{font-size:23px}}.ranking thead{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}}.ranking,.ranking tbody,.ranking tr,.ranking td,.ranking th{{display:block;width:100%!important}}.ranking tr{{padding:18px 0;border-top:1px solid var(--ink)}}.ranking tr:first-child{{margin-top:5px}}.ranking td,.ranking th{{border:0;padding:5px 0}}.ranking .rank{{font-size:12px;padding-bottom:2px}}.ranking .rank:before{{content:'Rank ';}}.ranking td:nth-child(4):before{{content:'Other relevant outcomes';display:block;font-size:12px;color:var(--muted);margin:8px 0}}.ranking td:nth-child(5){{border-top:1px solid var(--rule);margin-top:9px;padding-top:10px}}.score .muted{{display:inline}}.facility{{font-size:19px}}.place{{margin:2px 0 5px}}.trial-title{{font-size:13px}}.method table{{font-size:13px}}.method td{{overflow-wrap:anywhere}}}}@media print{{main{{padding:0;max-width:none}}body{{font-size:10pt}}thead{{display:table-header-group}}tr{{break-inside:avoid}}a{{color:inherit}}.download,.skip{{display:none}}}}
</style></head><body><a class="skip" href="#ranked-sites">Skip to the ranked sites</a><main>
<header><h1>39 European trial-site matches for postoperative infection research</h1><p class="byline">Prepared for Healthplus.ai by Rounak Das, 28 November 2026</p></header>
<section aria-label="Findings"><p class="summary">Screening <strong>{st['records_pulled']:,} ClinicalTrials.gov records</strong> identified <strong>{st['site_rows_kept']} site records in {st['countries']} countries, across {st['unique_studies_kept']} studies</strong>, with a registered 30-day infection endpoint and at least one other outcome in Healthplus.ai’s clinical evidence plan.</p>
<ol class="recommendations">{''.join(recs)}</ol>
<p class="finding"><strong>The evidence gap:</strong> {st['study_endpoint_counts']['length_of_stay']} of the {st['unique_studies_kept']} retained studies explicitly name hospital stay and {st['study_endpoint_counts']['readmission']} name readmission. None explicitly names infection-diagnosis timing or ICU admission in its outcome headings. The first conversation should establish whether these extra measures could be collected.</p></section>
<section id="ranked-sites" aria-labelledby="rank-heading"><h2 id="rank-heading">Where to start the conversations</h2>
<p class="reading-note">Ranked by documented outcome fit and recent registry activity, not estimated buying intent. Multiple sites share the same study: the first three recommendations use separate studies and contacts. Equal scores indicate equal evidence under this rule; alphabetical tie-breaks do not imply clinical superiority. Contact names are reproduced as registered.</p>
<table class="ranking"><thead><tr><th scope="col">Rank</th><th scope="col">Registry site / score</th><th scope="col">Infection assessment / source</th><th scope="col">Other relevant outcomes</th><th scope="col">Activity / contact route</th></tr></thead><tbody>{''.join(table)}</tbody></table></section>
<section class="method" aria-labelledby="method-heading"><h2 id="method-heading">Method and limitations</h2>
<p><strong>Question.</strong> Which European sites have recent studies with a 30-day postoperative-infection endpoint and additional outcomes relevant to PERISCOPE’s evidence programme? Healthplus.ai’s <a href="{FUNDING}">3 September funding announcement</a> reports a seed extension bringing the total seed round to €3.3m for European rollout, product expansion and a US trial/FDA pathway. Its <a href="{EVIDENCE}">published evidence plan</a> names infection-diagnosis timing, hospital readmission, hospital stay and ICU admission, and it <a href="https://www.healthplus.ai/partners">invites clinical research partners</a>.</p>
<p><strong>Sources and date.</strong> ClinicalTrials.gov API v2, complete {st['records_pulled']:,}-record search retrieved 28 November 2026; analysis fixed at that date. Search terms: “surgical site infection”, “postoperative infection”, “post-operative infection” or “postsurgical infection”. Company sources supply the stated clinical outcomes and public partner exclusions. This brief does not cover every European trial registry.</p>
<p><strong>Filters.</strong> First posted from 1 January 2023 to 28 November 2026; updated within the previous 365 days; adult patient studies; interventional or explicitly prospective observational design; recruiting, ongoing or completed. Pending, unknown, suspended and terminated studies are excluded, as are stale estimated completion dates, identified infection-treatment populations and dental procedures. A named infection-incidence endpoint must specify a 30-day assessment window (including the registry’s stated tolerances), alongside at least one additional outcome. That does not establish complete follow-up through day 30; the exact window is shown in the table. Sites must be in the EU/EEA, UK or Switzerland.</p>
<p><strong>Matching.</strong> Explicit outcome headings determine the result; mentions in background descriptions earn no points. Missing location names/cities are dropped. Dates and contacts are not filled by guesswork. Case, accents, punctuation and whitespace are normalised for duplicate removal; abbreviations and other institution aliases are retained as registered, so site-name counts are not verified counts of unique hospitals. Public Healthplus partners are screened through disclosed name rules; no retained site matched them, but undisclosed relationships remain unknown.</p>
<p><strong>Score, 0–6.</strong> One point each for a named readmission, hospital-stay, ICU-admission or infection-diagnosis-timing endpoint; one for a record updated within 180 days; one for a site specifically marked recruiting while its study is also recruiting. The 30-day infection endpoint is an entry requirement. Additional endpoint windows can differ and are shown. Each site is ranked by its best-matching study; ties use outcome count, matching-study count, latest update, country, name and trial identifier. Top recommendations use different studies, contacts and sponsors.</p>
<p><strong>Quality checks.</strong> {st['records_pulled']:,} records pulled; {st['duplicate_studies']} duplicate trial IDs; {st['studies_passing_endpoint_screen']} studies passed screening; {st['site_rows_kept']} study–site rows retained after {sum(st['site_drop_reasons'].values())} site exclusions. All retained rows have a named contact or study official; {st['missing_site_status']} do not state a site-specific status. The <a href="{REPO}/blob/main/QUALITY_REPORT.md">quality report includes ten random retained rows</a>, all exclusion counts and the audit method.</p>
<table aria-label="Study exclusions"><thead><tr><th scope="col">First failed study-screening rule</th><th scope="col">Records</th></tr></thead><tbody>{drop_rows}</tbody></table>
<p><strong>What this cannot establish.</strong> Registry records are investigators’ declarations and may lag reality. Listed outcomes are measurement plans, not proof of complete or accessible datasets. Surgical-site infection is only part of PERISCOPE’s broader bacterial-infection remit. This is a starting list for partner discussions: EHR compatibility, consent, data access, available staff, commercial interest and regulatory suitability require confirmation. An absent outcome-heading match does not prove the outcome was never collected. Local contacts are distinguished from central contacts and study officials; their suitability for partnership enquiries must be checked.</p>
</section>
<section class="author" aria-label="Author"><p>I’m Rounak Das, a second-year medical student at Nottingham, a published co-author on NHS cancer datasets and an AI Research Lead Intern at OncoFlow AI. I built this brief to turn public trial records into specific hospital-partner conversations for Healthplus.ai.</p></section>
<a class="download" download="periscope-trials.csv" href="data:text/csv;charset=utf-8;base64,{csv_data}">Download the cleaned CSV ({st['site_rows_kept']} rows)</a>
<footer>Independent work; no affiliation with Healthplus.ai. <a href="{REPO}">Source code and reproducible analysis</a>.</footer>
</main></body></html>'''
    (ROOT/'index.html').write_text(contents)
    (ROOT/'Healthplus_European_Trial_Partner_Brief.html').write_text(contents)
    out = ['# Outreach — Healthplus.ai', '', 'Exact supplied template. Counts include the full URL and all line breaks. No messages or connection requests have been sent.', '', '## Three context options', '']
    messages = []
    for idx,context in enumerate(CONTEXTS,1):
        msg = message('Bart',context); count = len(msg)
        assert count <= 300, (context,count)
        out += [f'### Option {idx} — {count} characters', '', '```text',msg,'```','']
        messages.append({'context':context, 'count':count, 'text':msg})
    out += ['## Five senior contacts', '', 'Roles verified against the company team pages on 28 November 2026.', '']
    for full,first,role,url in PEOPLE:
        msg = message(first,CONTEXTS[0]); count = len(msg)
        assert count <= 300
        out += [f'### [{full}]({url}) — {role}', '', f'{count} characters.', '', '```text',msg,'```','']
    out += ['Sources: https://www.healthplus.ai/about and https://www.healthplus.ai/about/team-members/siri-van-der-meijden', '']
    (ROOT/'OUTREACH.md').write_text('\n'.join(out))
    (ROOT/'data/outreach.json').write_text(json.dumps({'options':messages,'people':[{'name':full,'first_name':first,'role':role,'linkedin':url,'message':message(first,CONTEXTS[0]),'characters':len(message(first,CONTEXTS[0]))} for full,first,role,url in PEOPLE]}, ensure_ascii=False, indent=2)+'\n')
    print('Built static HTML:',len(contents.encode()),'bytes;',len(table),'source-linked table rows')
    print('Message counts:',[(m['context'],m['count']) for m in messages])

if __name__ == '__main__':
    main()
