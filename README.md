# European trial-site matches for postoperative infection research

**[Read the live brief](https://rounakdas07.github.io/periscope-trials/)**

Prepared for Healthplus.ai by Rounak Das, 28 November 2026. Independent research; no affiliation with Healthplus.ai.

The complete public query returned **2,684 ClinicalTrials.gov records**. Deterministic screening retained **10 studies and 39 European study–site records in 10 countries** with an explicitly named 30-day infection endpoint plus at least one outcome in Healthplus.ai's published evidence plan. The first three separate study teams to assess are University Hospital of Split, East Lancashire Hospitals NHS Trust and ASL TO5 in Chieri. These are registered site names, not a verified count of unique institutions: some aliases remain.

The answer goes beyond a list: nine retained studies explicitly name hospital stay, four name readmission, and none explicitly names infection-diagnosis timing or ICU admission in its outcome headings. This identifies a concrete discussion for potential research partners: could the missing measures be collected? It does not imply that unlisted measures were never collected.

The page is a single static HTML file. All findings, source links and table rows are present without JavaScript. The cleaned CSV is embedded in its download link, so even a downloaded copy works without a server. GitHub Pages should serve `main` from `/ (root)`; `.nojekyll` disables Jekyll. The descriptive HTML filename is identical to `index.html`.

## The approved research question

Which additional European hospital teams have recent studies measuring the outcomes PERISCOPE's planned clinical trials need?

Healthplus.ai sells PERISCOPE, EHR-integrated postoperative bacterial-infection risk prediction, to hospitals. Its [3 September 2026 announcement](https://www.healthplus.ai/resources/news/healthplus.ai-welcomes-bvp-and-noso-capital-as-new-investor) reports a seed extension bringing the total seed round to €3.3m. The money supports European deployment, more complication models and a US multicentre trial/FDA pathway. €3.3m is the whole seed round, not the size of the extension.

The company [invites clinical research partners](https://www.healthplus.ai/partners). Its [published clinical evidence plan](https://www.healthplus.ai/resources/insights/validated-ai-decision-support-to-clinical-evidence) names infection-diagnosis timing, hospital readmissions, hospital stay and ICU admissions. This brief maps those explicit requirements to recent registered studies and their named sites, outcomes and contact routes.

## Steps 1–4 before implementation

| Question considered | Would the founder already know? | Decision |
|---|---|---|
| How much can a hospital save by reducing postoperative infections? | The company already has an ROI calculator. | Drop; duplicates an existing tool. |
| Which European hospitals conduct surgical-infection research? | The major centres are likely familiar; general site-finding products already cover this. | Drop the generic directory. |
| Which additional teams' recent studies match the published PERISCOPE outcome requirements? | Individual teams may be familiar; the team's private research and pipeline are unknown. | Build a bounded, source-linked comparison of the published requirements. |

Existence check on 28 November 2026: [Healthplus's own calculator](https://www.healthplus.ai/roicalculator) answers the savings question, and [Citeline Sitetrove](https://citeline.com/products-services/sitetrove/) supports general investigator/site selection. Searches did not identify an existing completed Healthplus-specific comparison of the named outcome headings, follow-up periods, recent study status and public partner exclusions. This is bespoke public-data analysis, not a claim that no commercial service or internal team could produce it.

Plain-English explanation approved before coding: a ranked brief of European hospital teams whose recent surgical studies specify outcomes Healthplus needs, with supporting trials and published contact routes; it supports clinical-partner conversations linked to the funded expansion. Its work is matching, cleaning and checking scattered registry records against that specific evidence plan. It establishes documented research fit, not willingness to collaborate or IT readiness.

## Reproduce the dated analysis

Python 3.10 or later; standard library only. The public repository contains the cleaned data, endpoint evidence, complete exclusion audit and collection scripts. Original registry downloads are cached locally and are not published.

```sh
python scripts/fetch.py
python scripts/screen.py
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/verify.py
```

To retrieve the public query again:

```sh
python scripts/fetch.py --refresh
```

A refreshed registry is not a historical snapshot. Update the explicit analysis date, review changed output and update any count-bearing copy before publishing another edition. `fetch.py` caches original responses locally and records pagination URLs, timestamps and SHA-256 hashes in `data/retrieval.json`. The dated analysis is auditable against its source links and retrieval hashes; a later download may produce different results as the registry changes.

## Rules and scope

- First posted 1 January 2023–28 November 2026; updated in the preceding 365 days.
- Adults only, without healthy-volunteer enrolment; interventional or explicitly prospective observational studies.
- Recruiting, enrolling by invitation, active not recruiting, or completed; pending, unknown and stopped studies excluded. Past estimated study-completion dates are excluded using the latest possible day for month/year-only dates.
- An infection-incidence heading with a stated 30-day window, including declared tolerances. A generic complication heading, an incidental infection mention or a diagnostic-accuracy endpoint cannot substitute for it.
- At least one additional explicitly named readmission, hospital-stay, ICU-admission or infection-diagnosis-timing endpoint. Additional windows may differ; verbatim headings and windows are retained.
- EU/EEA, UK and Switzerland locations, with facility and city named. A clearly personal name in the facility field is excluded; unresolved abbreviations remain as registered.
- Public Healthplus partner names are screened using the disclosed deterministic rules in `data/partner-exclusions.json`. No retained row matched those rules; undisclosed partnerships and unmatched aliases remain unknown.
- Duplicate NCT IDs and exact normalised study/site/city/country rows are removed; no candidate rows are manually labelled or chosen.

Score out of six: one point per additional endpoint (maximum four), one for an update within 180 days, one for a recruiting site consistent with overall recruiting status. Site rankings use the best matching trial. Ties use endpoint count, matching-study count, latest update, country, name and NCT ID. Top-three recommendations use separate studies, named contacts and lead sponsors. An alphabetical tie-break is not a clinical preference.

## Audit and limitations

- [Full quality report, including ten random retained rows](QUALITY_REPORT.md)
- [Cleaned CSV](periscope-trials.csv)
- [All exclusions](data/exclusions.json)
- [Ranked data and exact endpoint evidence](data/analysis.json)
- [Retrieval manifest](data/retrieval.json)
- [Exact-template outreach and five senior contacts](OUTREACH.md)

ClinicalTrials.gov is incomplete for Europe and its records can be stale or incomplete. These are registered plans, not measured recruitment performance or proof of accessible datasets. No patient numbers, saved costs, clinical benefits, EHR compatibility, commercial interest, staffing capacity, regulatory suitability or remote-job eligibility are inferred. Surgical-site infections are a subset of PERISCOPE's broader postoperative bacterial-infection remit. Some endpoint windows end at discharge or include a tolerance around day 30; their exact registered text is displayed. Multicentre sites share protocols, and institution aliases can remain. Site-specific contacts are distinguished from central study contacts and study officials. The company is based in the Netherlands; a UK-based remote part-time role is not confirmed.

No messages or connection requests have been sent.
