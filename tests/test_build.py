"""Tests for the aha-feature-readiness build script. Run from the repo root:

    python3 -m unittest discover -s tests -v
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'plugins', 'aha-feature-readiness', 'skills', 'aha-feature-readiness')
BUILD = os.path.join(SKILL, 'scripts', 'build.py')
FIX = os.path.join(ROOT, 'tests', 'fixtures')
HOST = 'https://example.aha.io'

spec = importlib.util.spec_from_file_location('build', BUILD)
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
build.PREFIXES = {'DEMO'}


def read(path):
    with open(path) as fh:
        return fh.read()


def load(name):
    with open(os.path.join(FIX, name)) as fh:
        return json.load(fh)


class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = {f['id']: f for f in load('judged.json')}
        cls.s = {i: build.score(f, HOST) for i, f in cls.raw.items()}

    def test_scores_and_states(self):
        want = {
            'DEMO-101': (100, 'Ready'),      # everything passes
            'DEMO-102': (35, 'Not ready'),   # wrong initiative, closed goal, no Value, name to rename
            'DEMO-103': (80, 'Not ready'),   # name to rename, every other basic met
            'DEMO-104': (92, 'Ready'),       # Internal, no Value field: 60 of 65
            'DEMO-105': (55, 'Not ready'),   # no product area, master feature mismatch
        }
        for i, (score, state) in want.items():
            with self.subTest(feature=i):
                self.assertEqual((self.s[i]['score'], self.s[i]['state']), (score, state))

    def test_internal_prd_counts_problem_and_scope_only(self):
        f = self.s['DEMO-104']
        self.assertEqual((f['prd'], f['prd_avail']), (15, 20))
        self.assertEqual({c['n']: c['v'] for c in f['cats']},
                         {'Problem': 2, 'Persona': None, 'Evidence': None, 'Scope': 1})

    def test_mistyped_internal_is_scored_as_feature(self):
        f = self.s['DEMO-105']
        self.assertEqual(f['prd_avail'], 40)
        self.assertTrue(f['mistyped'])
        self.assertEqual(f['todos'][0][0], 'Type')

    def test_todos(self):
        labels = lambda i: [t[0] for t in self.s[i]['todos']]
        self.assertEqual(labels('DEMO-101'), [])
        self.assertEqual(labels('DEMO-102'), ['Initiative', 'Goal', 'Value', 'Problem', 'Persona', 'Evidence'])
        self.assertEqual(labels('DEMO-103'), ['Evidence', 'Scope'])
        self.assertEqual(labels('DEMO-105'), ['Type', 'Goal', 'Master feature', 'Product area', 'Persona', 'Evidence', 'Scope'])

    def test_engineering_preview_never_changes_score(self):
        f = dict(self.raw['DEMO-101'], d=[0] * 8, intake=[False] * 9)
        self.assertEqual(build.score(f, HOST)['score'], 100)

    def test_engineering_verdicts(self):
        want = {
            'DEMO-101': (99, 'Ready'),
            'DEMO-102': (34, 'Not ready'),
            'DEMO-103': (75, 'Ready with conditions'),
            'DEMO-104': (78, 'Needs revision'),  # two dimensions at 2 or less drops a level
            'DEMO-105': (50, 'Not ready'),
        }
        for i, (trr, verdict) in want.items():
            with self.subTest(feature=i):
                e = self.s[i]['eng']
                self.assertEqual((e['trr'], e['verdict']), (trr, verdict))

    def test_risk_at_one_drops_a_level(self):
        self.assertEqual(build.verdict([4, 4, 4, 4, 4, 4, 4, 4]), (100, 'Ready'))
        self.assertEqual(build.verdict([4, 1, 4, 4, 4, 4, 4, 4]), (88, 'Ready with conditions'))

    def test_missing_basics_list(self):
        self.assertEqual(self.s['DEMO-101']['eng']['missing'], 'none')
        self.assertEqual(self.s['DEMO-103']['eng']['missing'], 'success metrics and dependencies')


class DefaultsTests(unittest.TestCase):
    def test_lean_record_uses_defaults(self):
        # DEMO-101 in the fixture leaves out every field that has a default.
        f = load('judged.json')[0]
        self.assertNotIn('mf_s', f)
        s = build.score(f, HOST)
        self.assertEqual((s['score'], s['state'], s['mf_s'], s['todos']), (100, 'Ready', 'pass', []))

    def test_missing_product_area_defaults_to_not_linked(self):
        f = dict(load('judged.json')[0])
        del f['pa']
        s = build.score(f, HOST)
        self.assertEqual((s['score'], s['state']), (92, 'Not ready'))

    def test_missing_required_field_names_it(self):
        f = dict(load('judged.json')[0])
        del f['ini_s']
        with self.assertRaisesRegex(ValueError, 'DEMO-101 is missing ini_s'):
            build.score(f, HOST)

    def test_blocked_is_refused(self):
        f = dict(load('judged.json')[0], ini_s='blocked')
        with self.assertRaisesRegex(ValueError, "DEMO-101 has ini_s 'blocked'"):
            build.score(f, HOST)

    def test_engineering_fields_required_only_with_preview(self):
        f = {k: v for k, v in load('judged.json')[0].items() if k not in ('intake', 'd')}
        with self.assertRaisesRegex(ValueError, 'missing intake, d'):
            build.score(f, HOST)
        self.assertIsNone(build.score(f, HOST, eng=False)['eng'])


class NameTests(unittest.TestCase):
    def setUp(self):
        self.base = load('judged.json')[0]

    def test_clean_name_passes_by_default(self):
        n = build.score(self.base, HOST)['nm']
        self.assertEqual((n['s'], n['issues'], n['new']), ('pass', [], ''))

    def test_script_flags_are_the_default_issues(self):
        f = dict(self.base, name='SaaS - Support for exports', name_new='Schedule exports to object storage')
        n = build.score(f, HOST)['nm']
        self.assertEqual(n['s'], 'fail')
        self.assertEqual([i[0] for i in n['issues']], [3, 6])
        self.assertEqual(n['issues'][0][1], 'No field prefix')

    def test_claude_can_drop_a_wrong_flag(self):
        f = dict(self.base, name='Export Acme/Server data', name_s='pass')
        s = build.score(f, HOST)
        self.assertEqual((s['nm']['s'], s['nm']['issues'], s['todos']), ('pass', [], []))

    def test_failing_name_costs_10_points_and_blocks_ready(self):
        f = dict(self.base, name='SaaS - Support for exports & imports (WIP)', name_new='Schedule exports to object storage')
        s = build.score(f, HOST)
        self.assertEqual((s['score'], s['state']), (90, 'Not ready'))

    def test_optional_names_do_not_block_ready(self):
        f = load('judged.json')[2]
        self.assertEqual(build.score(f, HOST)['state'], 'Not ready')
        s = build.score(f, HOST, strict_names=False)
        self.assertEqual((s['score'], s['state'], s['nm']['s']), (80, 'Ready', 'fail'))

    def test_optional_names_still_need_the_other_basics(self):
        s = build.score(load('judged.json')[1], HOST, strict_names=False)
        self.assertEqual(s['state'], 'Not ready')

    def test_dropping_every_flag_earns_the_points(self):
        f = dict(self.base, name='Export Acme/Server data', name_s='pass')
        self.assertEqual(build.score(f, HOST)['score'], 100)

    def test_renames_are_not_todos(self):
        s = {i: build.score(f, HOST) for i, f in ((f['id'], f) for f in load('judged.json'))}
        self.assertNotIn('Name', [t[0] for x in s.values() for t in x['todos']])
        self.assertEqual(s['DEMO-105']['nm']['new'], 'Email account owners their monthly usage')
        self.assertNotIn('split', s['DEMO-102']['nm'])
        self.assertIn('monthly usage email', s['DEMO-105']['nm']['mismatch'])

    def test_failing_name_needs_a_recommended_name(self):
        f = dict(self.base, name='Support for exports')
        with self.assertRaisesRegex(ValueError, 'DEMO-101 is missing name_new'):
            build.score(f, HOST)

    def test_recommended_name_must_pass(self):
        f = dict(self.base, name='Support for exports', name_new='Support for scheduled exports')
        with self.assertRaisesRegex(ValueError, 'DEMO-101 has a name_new that fails rule 6'):
            build.score(f, HOST)


class VersionTests(unittest.TestCase):
    def test_version_matches_plugin_json(self):
        with open(os.path.join(SKILL, '..', '..', '.claude-plugin', 'plugin.json')) as fh:
            self.assertEqual(build.VERSION, json.load(fh)['version'])

    def test_version_is_in_the_page_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.build(load('judged.json'), load('meta.json'), HOST, os.path.join(tmp, 'readiness.html'))
            self.assertEqual(json.loads(read(os.path.join(tmp, 'data.json')))['version'], build.VERSION)


class LinkTests(unittest.TestCase):
    def test_adds_record_type_once(self):
        out = build.link('Move this to DEMO-S-3, under initiative DEMO-S-1.', HOST)
        self.assertIn(f'initiative <a href="{HOST}/initiatives/DEMO-S-3"', out)
        self.assertNotIn('initiative initiative', out)
        self.assertEqual(out.count('initiative'), 4)  # 2 words, 2 URLs

    def test_paths_by_type(self):
        out = build.link('DEMO-1 DEMO-E-2 DEMO-G-3 DEMO-1-4', HOST)
        for path in ['/features/DEMO-1"', '/epics/DEMO-E-2"', '/strategic_imperatives/DEMO-G-3"', '/requirements/DEMO-1-4"']:
            self.assertIn(path, out)

    def test_other_prefixes_are_not_links(self):
        self.assertNotIn('<a', build.link('Meets ISO-27001.', HOST))

    def test_adds_record_names_once(self):
        build.RECORDS = {'DEMO-S-3': 'Operator recovery', 'DEMO-102-3': 'Audit & retries'}
        try:
            out = build.link('Move this to DEMO-S-3, then check DEMO-S-3 and requirement DEMO-102-3.', HOST)
            self.assertEqual(out.count('(Operator recovery)'), 1)
            self.assertIn('DEMO-102-3</a> (Audit &amp; retries)', out)
            self.assertEqual(build.link('DEMO-S-3 (Operator recovery) fits.', HOST).count('Operator recovery'), 1)
            self.assertEqual(build.link('Initiative DEMO-S-3 Operator recovery fits.', HOST).count('Operator recovery'), 1)
            self.assertNotIn('Operator recovery', build.link('DEMO-S-3', HOST, typed=False))
        finally:
            build.RECORDS = {}

    def test_text_is_escaped(self):
        self.assertIn('&lt;usage&gt;', build.link('Name the <usage> accounts.', HOST))


class BuildTests(unittest.TestCase):
    def test_cli_writes_page_and_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'readiness.html')
            r = subprocess.run([sys.executable, BUILD, '--features', os.path.join(FIX, 'judged.json'),
                                '--meta', os.path.join(FIX, 'meta.json'), '--host', HOST + '/',
                                '--prefixes', 'DEMO', '--out', out], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(),
                             f'5 features: 2 ready, 3 not ready, average 72, 3 names to fix. Wrote {out}')
            page = read(out)
            for placeholder in ['__TITLE__', '__CSS__', '__JS__', '__DATA__']:
                self.assertNotIn(placeholder, page)
            self.assertIn('<title>Demo team · Sample release feature readiness</title>', page)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertEqual(data['pms'], {'Alex R.': 'Alex Rivera', 'Alex C.': 'Alex Chen', 'Sam': 'Sam Patel'})
            self.assertNotIn('records', data['meta'])
            f102 = next(f for f in data['features'] if f['id'] == 'DEMO-102')
            self.assertIn('DEMO-S-3</a> (Operator recovery workflows)', dict(f102['todos'])['Initiative'])
            self.assertEqual(len(data['features']), 5)

    def run_cli(self, tmp, features, *extra):
        out = os.path.join(tmp, 'readiness.html')
        path = os.path.join(tmp, 'judged.json')
        with open(path, 'w') as fh:
            json.dump(features, fh)
        r = subprocess.run([sys.executable, BUILD, '--features', path, '--meta', os.path.join(FIX, 'meta.json'),
                            '--host', HOST, '--prefixes', 'DEMO', '--out', out, *extra], capture_output=True, text=True)
        return r, out

    def test_cli_without_engineering_preview(self):
        lean = [{k: v for k, v in f.items() if k not in ('intake', 'd', 'blockers')} for f in load('judged.json')]
        with tempfile.TemporaryDirectory() as tmp:
            r, out = self.run_cli(tmp, lean, '--no-eng')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('2 ready, 3 not ready, average 72', r.stdout)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertIs(data['eng'], False)
            self.assertTrue(all(f['eng'] is None for f in data['features']))

    def test_cli_with_optional_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, out = self.run_cli(tmp, load('judged.json'), '--names-optional')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('3 ready, 2 not ready, average 72, 3 names to fix (not required for Ready).', r.stdout)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertIs(data['strict_names'], False)

    def test_cli_reports_missing_field(self):
        f = dict(load('judged.json')[1])
        del f['prd']
        with tempfile.TemporaryDirectory() as tmp:
            r, _ = self.run_cli(tmp, [f])
            self.assertNotEqual(r.returncode, 0)
            self.assertIn('judged.json: feature DEMO-102 is missing prd', r.stderr)

    def test_closing_tags_in_data_cannot_end_the_script(self):
        f = dict(load('judged.json')[0], name='Ends with </script><b>x</b>', name_s='pass')
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'readiness.html')
            build.build([f], load('meta.json'), HOST, out)
            self.assertEqual(read(out).count('</script>'), 2)  # only the page's own 2 tags


if __name__ == '__main__':
    unittest.main()
