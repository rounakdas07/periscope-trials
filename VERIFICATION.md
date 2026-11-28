# Verification

28 November 2026.

- Retrieved all 2,684 records reported by the ClinicalTrials.gov query, across three pages; pagination counts reconcile and original responses have SHA-256 hashes.
- Eight targeted screening tests pass, including generic-complication false positives, narrative-only infection mentions, 30-versus-90-day windows, ICU-stay/admission distinctions and partial-date handling.
- Every retained site, contact scope, outcome heading and time window matches its source record; all scores were recalculated from those fields.
- 39 retained study–site records across 10 studies; no duplicate normalised study/site/city/country keys. Top-three recommendations use three separate studies and contacts.
- Ten retained rows are sampled without replacement using seed 20261128 and printed in QUALITY_REPORT.md.
- Reprocessing the original dated download reproduced the analysis, exclusions, quality report, CSV, HTML and outreach byte-for-byte. The optional raw-data snapshot is excluded from the public release; the source collection script and hashes remain included.
- All 39 ranked rows are baked into the HTML. No JavaScript or external font, stylesheet or data request is required to display the brief. The embedded CSV is byte-identical to the cleaned file.
- All 15 combinations of the five recipients and three context lines preserve the supplied outreach template and fit within 300 characters, counting the URL and newlines.
- Public analytical outputs omit email addresses and phone-number fields; contact routes point to the original public registry.

Live deployment and browser rendering are checked separately after publication.
