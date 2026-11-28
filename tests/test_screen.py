import copy
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('screen', Path(__file__).resolve().parents[1] / 'scripts/screen.py')
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)

def record(outcomes):
    return {'identificationModule': {'briefTitle':'Colorectal surgery trial'}, 'outcomesModule': {'primaryOutcomes':outcomes}}

def outcome(measure, timeframe='30 days'):
    return {'measure':measure, 'timeFrame':timeframe}

class ClinicalScreenTests(unittest.TestCase):
    def test_generic_complications_are_not_infections(self):
        p = record([outcome('Major postoperative complications')])
        self.assertFalse(s.outcome_matches(p)['infection_30d'])

    def test_infection_only_in_description_does_not_qualify(self):
        o = outcome('Any complication'); o['description'] = 'Including surgical site infection'
        self.assertFalse(s.outcome_matches(record([o]))['infection_30d'])

    def test_diagnostic_accuracy_and_readmission_do_not_substitute_for_incidence(self):
        for title in ['Diagnostic accuracy for surgical site infection', 'Readmission related to surgical site infection']:
            self.assertFalse(s.outcome_matches(record([outcome(title)]))['infection_30d'])

    def test_thirty_days_is_not_ninety_days_or_thirty_months(self):
        for tf in ['90 days','130 days','30 months']:
            self.assertFalse(s.outcome_matches(record([outcome('Surgical site infection',tf)]))['infection_30d'])
        for tf in ['Postoperative day 30','30 days post-operative','14 and 30 days','until 30 days + 5 days after surgery']:
            self.assertTrue(s.outcome_matches(record([outcome('Surgical site infection',tf)]))['infection_30d'])

    def test_icu_stay_is_not_hospital_stay_or_icu_admission(self):
        m = s.outcome_matches(record([outcome('ICU length of stay')]))
        self.assertFalse(m['length_of_stay']); self.assertFalse(m['icu_admission'])
        self.assertTrue(s.outcome_matches(record([outcome('Unplanned ICU admission')]))['icu_admission'])

    def test_diagnosis_time_must_be_infection_specific(self):
        self.assertFalse(s.outcome_matches(record([outcome('Time to diagnosis of cancer')]))['diagnosis_timing'])
        self.assertTrue(s.outcome_matches(record([outcome('Time to diagnosis of postoperative infection')]))['diagnosis_timing'])

    def test_public_partner_exclusions_require_correct_country(self):
        self.assertEqual(s.partner_match('Radboud University Medical Center','Nijmegen','Netherlands'),'Radboud UMC')
        self.assertIsNone(s.partner_match('Radboud University Medical Center','Nijmegen','Germany'))
        self.assertIsNone(s.partner_match('Copenhagen University Hospital - Herlev & Gentofte','Herlev','Denmark'))

    def test_partial_dates_are_bounds_not_invented_exact_dates(self):
        self.assertIsNone(s.date('2026-02'))
        self.assertEqual(str(s.date_upper('2026-02')),'2026-02-28')
        self.assertEqual(str(s.date_upper('2024-02')),'2024-02-29')
        self.assertIsNone(s.date_upper('2026-15'))

if __name__ == '__main__':
    unittest.main()
