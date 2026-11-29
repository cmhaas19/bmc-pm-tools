"""Tests for the aha-feature-readiness feature name checks (scripts/names.py). Run from the repo root:

    python3 -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = os.path.join(ROOT, 'plugins', 'aha-feature-readiness', 'skills', 'aha-feature-readiness', 'scripts', 'names.py')
FIX = os.path.join(ROOT, 'tests', 'fixtures', 'names.json')

spec = importlib.util.spec_from_file_location('names', NAMES)
names = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names)

rules = lambda name, area='', group='': [r for r, _ in names.check(name, area, group)]


class ReportNameTests(unittest.TestCase):
    """Names from a real Control-M SaaS report, under DEMO IDs."""

    def test_each_name_fails_the_expected_rules(self):
        with open(FIX) as fh:
            for f in json.load(fh):
                with self.subTest(feature=f['id']):
                    self.assertEqual(rules(f['name'], f['area']), f['rules'])

    def test_product_name_slash_is_not_rule_4(self):
        self.assertEqual(rules('Migrate Control-M/Server data to SaaS'), [])
        self.assertEqual(rules('Migrate Acme/Server data'), [4])

    def test_standards_and_rates_are_not_rule_4(self):
        self.assertEqual(rules('Renew the ISO/IEC 27001 certification'), [])
        self.assertEqual(rules('Run 2M/day jobs on one tenant'), [])

    def test_non_breaking_hyphen_is_rule_9_and_still_a_product(self):
        self.assertEqual(rules('Run 2M jobs on one Control\u2011M tenant'), [9])
        self.assertIn('non-standard hyphen', dict(names.check('Run Control\u2011M jobs'))[9])

    def test_proper_nouns_are_not_title_case(self):
        self.assertEqual(rules('Schedule upgrades in Australia from Unified View'), [])

    def test_zero_width_characters_are_named(self):
        reason = dict(names.check('Migrate​ agent data'))[9]
        self.assertIn('U+200B', reason)


class RuleTests(unittest.TestCase):
    def test_length(self):
        self.assertEqual(rules('Fail over EMEA tenants to a second region now'), [2])  # 9 words
        self.assertEqual(rules('Fail over EMEA tenants to a second region'), [])

    def test_prefix_matches_area_group_and_list(self):
        self.assertEqual(rules('Usage Analytics - SaaS - Show job counts'), [3])
        self.assertEqual(rules('Workflows: show job counts', group='Workflows'), [3])
        self.assertEqual(rules('Billing - show job counts', area='billing'), [3])
        self.assertEqual(rules('Show job counts - by day'), [])

    def test_lists(self):
        self.assertEqual(rules('Export jobs, folders, and calendars'), [4])
        self.assertEqual(rules('Export jobs and folders'), [])

    def test_filler_and_ing_openers(self):
        self.assertEqual(rules('Support for Db2 sources'), [6])
        self.assertEqual(rules('Supported regions list'), [])
        self.assertEqual(rules('Tracking agent upgrades'), [6])
        self.assertEqual(rules('Single sign-on between Control-M SaaS and Beacon'), [])

    def test_short_term_in_parentheses_at_the_end(self):
        self.assertEqual(rules('Lock SaaS backups against change or deletion (immutable backup)'), [])
        self.assertEqual(rules('Fail over tenants (EMEA)'), [])
        self.assertEqual(rules('(Beacon) Sign in once'), [7])
        self.assertEqual(rules('Retry jobs (with alerts) in bulk'), [7])
        self.assertEqual(rules('Retry jobs (one) and more (two)'), [7])
        self.assertEqual(rules('Retry jobs (Major Upgrades and Infra Changes)'), [7])
        self.assertEqual(rules('Retry failed jobs (TBD)'), [7])
        self.assertEqual(rules('Lock SaaS backups against every change or any deletion now (immutable backup)'), [2])

    def test_status_words(self):
        self.assertEqual(rules('[DEPRECATED] Retry failed jobs'), [7])
        self.assertEqual(rules('Retry failed jobs placeholder'), [7])

    def test_title_case(self):
        self.assertEqual(rules('Retry Failed Jobs In Bulk'), [8])
        self.assertEqual(rules('Retry AWS and SAP jobs from Control-M SaaS'), [])

    def test_dashes_and_whitespace(self):
        reason = dict(names.check('Retry—failed  jobs \n'))[9]
        for part in ['em dash', 'double space']:
            self.assertIn(part, reason)
        self.assertNotIn('trailing', reason)

    def test_edge_whitespace_is_not_checked(self):
        self.assertEqual(rules('Show customer migration readiness '), [])
        self.assertEqual(rules(' Show customer migration readiness\n'), [])
        self.assertEqual(rules('Show customer\nmigration readiness'), [9])

    def test_recommended_examples_pass(self):
        for n in ['Attach job output to email alerts', 'Fail over EMEA tenants to a second region']:
            self.assertEqual(rules(n), [], n)


class CliTests(unittest.TestCase):
    def test_file_and_single_name(self):
        r = subprocess.run([sys.executable, NAMES, FIX], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out['DEMO-207'], [])
        self.assertEqual([x[0] for x in out['DEMO-206']], [3])  # the area comes from the file
        r = subprocess.run([sys.executable, NAMES, '--name', 'SaaS - Retry jobs'], capture_output=True, text=True)
        self.assertEqual([x[0] for x in json.loads(r.stdout)], [3])


if __name__ == '__main__':
    unittest.main()
