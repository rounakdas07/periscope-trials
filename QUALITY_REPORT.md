# Data quality report

As of 2026-11-28. Retrieved 2026-11-28T18:24:46.473863+00:00.

2,684 registry records pulled; 10 studies pass the endpoint screen; 39 study–site rows retained, representing 39 distinct facility/city/country names across 10 studies. These are registry site names, not a verified count of unique institutions: aliases can remain.

## Study exclusions (first failing rule only)

| Reason | Rows |
|---|---:|
| No explicitly named infection endpoint with a 30-day window | 226 |
| Not recruiting, ongoing or completed: pending/unknown/stopped excluded | 168 |
| Adult patient population not established or healthy volunteers allowed | 64 |
| No additional named Healthplus outcome: stay/readmission/ICU/diagnosis time | 23 |
| No location in EU/EEA, UK or Switzerland | 16 |
| Completed study has missing, old or future completion date | 3 |
| Ongoing label but estimated study completion has passed | 34 |
| Dental procedure outside inpatient surgical focus | 4 |
| Not an interventional trial or explicitly prospective observational study | 26 |
| Treating an established implant/bone/endocardial infection or peritonitis | 7 |
| Record update older than one year, missing or future-dated | 434 |
| First posted outside 2023–28 Nov 2026 or date missing | 1669 |

Duplicate NCT identifiers: 0.

## Site exclusions (after study screening)

| Reason | Rows |
|---|---:|
| Outside EU/EEA, UK or Switzerland | 6 |
| Facility field contains an individual with qualifications | 1 |
| Duplicate study–facility–city–country row | 1 |

## Missing fields and identity handling

0 retained study–site rows have no named registry contact; 13 do not report a site-specific status. No contacts, dates or locations are invented. Missing city/facility rows are dropped. Whitespace, accents, case and punctuation are normalised only for deduplication; original display names are retained. Different names are not merged through speculative fuzzy matching.

A contact is either explicitly attached to that site or clearly labelled as central/study-level. The published brief links back to the registry for contact details. No email addresses or telephone numbers are republished.

## Ten reproducibly sampled retained rows

Seed 20261128; sampled after deduplication, without replacement. Check the endpoint heading and its time window in each linked registry record.

| Site | Trial | Infection endpoint / window | Other endpoints | Score |
|---|---|---|---|---:|
| Chu Toulouse (France) | [NCT06011187](https://clinicaltrials.gov/study/NCT06011187) | Incidence of a composite of postoperative infection rate within 30-day of surgery. / Postoperative day 30 | Readmission, Hospital stay | 2/6 |
| Hospital Clínico San Carlos (Spain) | [NCT05966961](https://clinicaltrials.gov/study/NCT05966961) | Frequency of surgical site infection (superficial (A1) and deep (A2) / until 30 days + 5 days after surgery. | Hospital stay | 3/6 |
| Policlinico di Bari (Italy) | [NCT05966961](https://clinicaltrials.gov/study/NCT05966961) | Frequency of surgical site infection (superficial (A1) and deep (A2) / until 30 days + 5 days after surgery. | Hospital stay | 3/6 |
| University Hospital of Split, Department of Surgery (Croatia) | [NCT07823530](https://clinicaltrials.gov/study/NCT07823530) | Surgical-Site Infection / Through postoperative day 30 | Readmission, Hospital stay | 4/6 |
| Centre hospitalier universitaire de NANCY (France) | [NCT06011187](https://clinicaltrials.gov/study/NCT06011187) | Incidence of a composite of postoperative infection rate within 30-day of surgery. / Postoperative day 30 | Readmission, Hospital stay | 2/6 |
| Centre chirurgical Marie Lannelongue (France) | [NCT06011187](https://clinicaltrials.gov/study/NCT06011187) | Incidence of a composite of postoperative infection rate within 30-day of surgery. / Postoperative day 30 | Readmission, Hospital stay | 2/6 |
| BICETRE (France) | [NCT06011187](https://clinicaltrials.gov/study/NCT06011187) | Incidence of a composite of postoperative infection rate within 30-day of surgery. / Postoperative day 30 | Readmission, Hospital stay | 2/6 |
| Fondazione Ospedale Evangelico Betania (Italy) | [NCT05966961](https://clinicaltrials.gov/study/NCT05966961) | Frequency of surgical site infection (superficial (A1) and deep (A2) / until 30 days + 5 days after surgery. | Hospital stay | 3/6 |
| Zealand University Hospital - Køge (Denmark) | [NCT07549880](https://clinicaltrials.gov/study/NCT07549880) | Incidence of surgical site infection (SSI) within 30 days stratified by presence of POCUS-detected subcutaneous fluid / 30 days post-operative | Readmission | 2/6 |
| La Pitie Salpetriere (France) | [NCT06011187](https://clinicaltrials.gov/study/NCT06011187) | Incidence of a composite of postoperative infection rate within 30-day of surgery. / Postoperative day 30 | Readmission, Hospital stay | 2/6 |

## Reproducibility

The complete search query and pagination URLs, retrieval timestamps and original-response SHA-256 hashes are in data/retrieval.json. Every exclusion is in data/exclusions.json. scripts/fetch.py downloads all pages; scripts/screen.py applies all rules and produces this report, the cleaned CSV and the ranked data. Raw downloads are cached locally and are not published. A later refresh can change registry contents; it must create a new dated analysis.

## Interpretation

The 30-day infection endpoint is mandatory. The six-point score awards one point each for explicitly named readmission, hospital stay, ICU admission and infection-diagnosis timing outcomes, one for an update within 180 days, and one for site-specific recruiting status consistent with overall recruiting status. Outcome points come from endpoint headings, not incidental narrative mentions. All additional outcome windows are displayed; they need not be 30 days. Composite endpoints may contain infections alongside other complications: the quoted heading is retained, not re-labelled as a separate infection measure.

These are registered measurement plans, not evidence that data have already been collected, recruitment is successful or datasets are available. No patient numbers, clinical effectiveness, EHR compatibility, hospital willingness, staff availability or UK hiring eligibility are inferred. Public partner exclusions are incomplete if partnerships are undisclosed or names differ. Sites in the same multicentre protocol share a measurement plan; they are not independent studies. Top-three recommendations use distinct study identifiers, named contacts and lead sponsors to avoid three approaches into one network.
