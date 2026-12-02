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
            'DEMO-104': (93, 'Ready'),       # Internal, no Value field: 67.5 of 72.5 with its size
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
        self.assertEqual(labels('DEMO-102'), ['Initiative', 'Goal', 'Value', 'Engineering size', 'Problem', 'Persona', 'Evidence'])
        self.assertEqual(labels('DEMO-103'), ['Value', 'Evidence', 'Scope'])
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


class ValueCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = {f['id']: f for f in load('judged.json')}
        cls.base = cls.raw['DEMO-101']  # Value 4, value_calc 4, under an open goal

    def test_matching_value_passes_with_no_todo(self):
        s = build.score(self.base, HOST)
        self.assertEqual((s['val_s'], s['val_calc'], s['todos']), ('pass', 4, []))

    def test_different_value_warns_and_adds_a_todo(self):
        s = build.score(self.raw['DEMO-103'], HOST)
        self.assertEqual((s['val'], s['val_calc'], s['val_s']), ('5', 3, 'warn'))
        self.assertEqual(s['todos'][0], ['Value', 'Value is 5. The matrix supports 3: The PRD cites demand but names '
                                                  'no accounts, tickets, or usage data. This does not change the score or Ready.'])

    def test_a_difference_never_changes_score_or_ready(self):
        s = build.score(dict(self.base, value_calc=2, value_note='It helps the goal through onboarding.'), HOST)
        self.assertEqual((s['score'], s['state'], s['val_s']), (100, 'Ready', 'warn'))

    def test_empty_value_gets_the_suggestion_and_no_warning(self):
        s = build.score(dict(self.base, value=None, value_calc='3', value_note='The evidence is indirect.'), HOST)
        self.assertEqual((s['val_s'], s['val_calc']), ('', 3))
        self.assertEqual(s['todos'], [['Value', 'Enter a Value from 1 to 5. The matrix supports 3: The evidence is indirect.']])

    def test_no_value_calc_skips_the_check(self):
        f = {k: v for k, v in self.base.items() if k != 'value_calc'}
        s = build.score(f, HOST)
        self.assertEqual((s['val_s'], s['val_calc'], s['val_note']), ('', None, ''))

    def test_skipped_without_an_open_goal_or_a_value_field(self):
        s = build.score(self.raw['DEMO-102'], HOST)  # closed goal, with a value_calc in the fixture
        self.assertEqual((s['val_s'], s['val_calc']), ('', None))
        self.assertEqual([t for t in s['todos'] if t[0] == 'Value'], [['Value', 'Enter a Value from 1 to 5.']])
        s = build.score(dict(self.base, value=None, value_na=True, value_calc=2), HOST)
        self.assertEqual((s['val_s'], s['val_calc'], s['todos']), ('', None, []))

    def test_value_raise_adds_a_todo_and_never_changes_the_score(self):
        raise_ = 'Attach the migration ACV from INIDEAS-I-7 to reach 5.'
        plain, s = build.score(self.base, HOST), build.score(dict(self.base, value_raise=raise_), HOST)
        self.assertEqual(s['todos'], [['Value', 'Attach the migration ACV from INIDEAS-I-7 to reach 5. '
                                                 'This does not change the score or Ready.']])
        self.assertEqual((s['score'], s['state'], s['val_s']), (plain['score'], plain['state'], 'pass'))
        s = build.score(dict(self.raw['DEMO-103'], value_raise='Name the <blocked> accounts to reach 4.'), HOST)
        self.assertEqual([t[1] for t in s['todos'] if t[0] == 'Value'][1], 'Name the &lt;blocked&gt; accounts to reach 4. This does not change the score or Ready.')

    def test_value_raise_is_dropped_when_the_check_is_skipped(self):
        f = {k: v for k, v in self.base.items() if k != 'value_calc'}
        self.assertEqual(build.score(dict(f, value_raise='Attach the ACV to reach 5.'), HOST)['todos'], [])

    def test_blocker_ids_default_to_empty_and_pass_through(self):
        self.assertEqual(build.score(self.base, HOST)['val_blockers'], [])
        plain, s = build.score(self.base, HOST), build.score(dict(self.base, blocker_ids=['INIDEAS-I-7']), HOST)
        self.assertEqual(s['val_blockers'], ['INIDEAS-I-7'])
        self.assertEqual((s['score'], s['state'], s['todos']), (plain['score'], plain['state'], plain['todos']))
        with self.assertRaisesRegex(ValueError, 'DEMO-101 has blocker_ids'):
            build.score(dict(self.base, blocker_ids='INIDEAS-I-7'), HOST)

    def test_value_calc_must_be_1_to_5(self):
        with self.assertRaisesRegex(ValueError, 'DEMO-101 has value_calc 6'):
            build.score(dict(self.base, value_calc=6), HOST)

    def test_a_difference_needs_a_note(self):
        with self.assertRaisesRegex(ValueError, 'DEMO-101 is missing value_note'):
            build.score(dict(self.base, value_calc=2), HOST)
        with self.assertRaisesRegex(ValueError, 'DEMO-101 is missing value_note'):
            build.score(dict(self.base, value=None, value_calc=2), HOST)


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
        self.assertEqual((s['score'], s['state'], s['nm']['s']), (89, 'Ready', 'fail'))  # 80 of 90: the name is not scored

    def test_optional_names_are_left_out_of_the_score(self):
        f = dict(self.base, name='SaaS - Support for exports & imports (WIP)', name_new='Schedule exports to object storage')
        s = build.score(f, HOST, strict_names=False)
        self.assertEqual((s['score'], s['state'], s['nm']['s']), (100, 'Ready', 'fail'))
        self.assertEqual(build.score(self.base, HOST, strict_names=False)['score'], 100)

    def test_strict_size_splits_value_points(self):
        f = {k: v for k, v in load('judged.json')[0].items() if k not in ('size', 'value_calc')}
        s = build.score(f, HOST)
        self.assertEqual((s['score'], s['state'], s['size']), (92, 'Not ready', ''))  # 92.5 of 100
        self.assertEqual([t[0] for t in s['todos']], ['Engineering size'])
        self.assertEqual(build.score(dict(f, size='M', value=None), HOST)['score'], 92)  # a missing Value also costs 7.5

    def test_optional_size_does_not_block_ready(self):
        f = {k: v for k, v in load('judged.json')[0].items() if k not in ('size', 'value_calc')}
        s = build.score(f, HOST, strict_size=False)
        self.assertEqual((s['score'], s['state']), (100, 'Ready'))
        self.assertEqual(s['todos'], [['Engineering size', 'Ask engineering for a size and enter it in Engineering size. Engineering '
                                       'size is optional in this report. This does not change the score or Ready.']])
        strict = build.score(f, HOST)['todos']
        self.assertEqual(strict, [['Engineering size', 'Ask engineering for a size and enter it in Engineering size.']])
        self.assertEqual(build.score(dict(f, value=None), HOST, strict_size=False)['score'], 85)  # Value keeps 15

    def test_no_size_field_is_not_applicable(self):
        f = {k: v for k, v in load('judged.json')[0].items() if k != 'size'}
        s = build.score(dict(f, size_na=True), HOST)
        self.assertEqual((s['state'], s['todos'], s['size_na']), ('Ready', [], True))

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
        self.assertEqual(build.link('Link DEMO-I-5 to it.', HOST),
                         f'Link idea <a href="{HOST}/ideas/ideas/DEMO-I-5" target="_blank" rel="noopener">DEMO-I-5</a> to it.')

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
                             f'5 features: 2 ready, 3 not ready, average 73, 3 names to fix, 1 without an Engineering size, '
                             f'1 with a Value that differs from the matrix. Wrote {out}\n'
                             f'Calculated Value: 0 at 5, 1 at 4, 1 at 3, 0 at 2, 0 at 1. '
                             f'At 4 or 5 with no logged blocker: DEMO-101.')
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
            self.assertIn('2 ready, 3 not ready, average 73', r.stdout)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertIs(data['eng'], False)
            self.assertTrue(all(f['eng'] is None for f in data['features']))

    def test_cli_with_optional_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, out = self.run_cli(tmp, load('judged.json'), '--names-optional')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('3 ready, 2 not ready, average 76, 3 names to fix (not scored or required for Ready), 1 without', r.stdout)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertIs(data['strict_names'], False)

    def test_cli_with_optional_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, out = self.run_cli(tmp, load('judged.json'), '--size-optional')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('1 without an Engineering size (not scored or required for Ready), ', r.stdout)
            data = json.loads(read(os.path.join(tmp, 'data.json')))
            self.assertIs(data['strict_size'], False)
            self.assertIn('sizerule', read(out))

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



class GoalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.RECORDS = {}
        cls.gi = build.build_goals(load('goals.json'), load('judged.json'), HOST)
        cls.g = {g['id']: g for g in cls.gi['goals']}
        cls.i = {i['id']: i for i in cls.gi['inis'] + cls.gi['outside']}

    @classmethod
    def tearDownClass(cls):
        build.RECORDS = {}

    def test_closed_goals_are_left_out(self):
        self.assertEqual(sorted(self.g), ['DEMO-G-1', 'DEMO-G-2', 'DEMO-G-3'])

    def test_goal_scores_and_states(self):
        want = {'DEMO-G-1': (100, 'Ready'),       # every check passes
                'DEMO-G-2': (43, 'Not ready'),    # no prefix, no description, metric 2 of 5, features on the goal
                'DEMO-G-3': (51, 'Not ready')}    # Title Case, an output metric, no initiatives
        for gid, (score, state) in want.items():
            with self.subTest(goal=gid):
                self.assertEqual((self.g[gid]['score'], self.g[gid]['state']), (score, state))

    def test_initiative_scores_and_states(self):
        want = {'DEMO-S-1': (100, 'Ready'),
                'DEMO-S-3': (87, 'Not ready'),    # no owner; the missing Outcome line is only recommended
                'DEMO-S-4': (67, 'Not ready'),    # two goals, outcome-first name
                'DEMO-S-5': (67, 'Not ready'),    # done, prefix of another team
                'DEMO-S-2': (53, 'Not ready')}    # under a closed goal
        for iid, (score, state) in want.items():
            with self.subTest(initiative=iid):
                self.assertEqual((self.i[iid]['score'], self.i[iid]['state']), (score, state))

    def test_in_report_comes_from_feature_initiatives(self):
        self.assertEqual(self.i['DEMO-S-1']['feats'], ['DEMO-101', 'DEMO-103', 'DEMO-105'])
        self.assertEqual((self.g['DEMO-G-1']['in_report'], self.g['DEMO-G-1']['feats']), (True, 3))
        self.assertFalse(self.g['DEMO-G-3']['in_report'])

    def test_initiatives_under_closed_goals_with_report_features_are_outside(self):
        self.assertEqual([i['id'] for i in self.gi['outside']], ['DEMO-S-2'])
        self.assertNotIn('DEMO-S-2', [i['id'] for i in self.gi['inis']])
        todo = dict(self.i['DEMO-S-2']['todos'])['Structure']
        self.assertIn('its only goal, is closed. Move its 1 report feature', todo)
        self.assertIn('DEMO-G-9</a> (FY25 platform goals)', todo)

    def test_features_with_no_initiative_are_counted(self):
        feats = [dict(f) for f in load('judged.json')]
        feats[0]['ini_id'] = ''
        self.assertEqual(build.build_goals(load('goals.json'), feats, HOST)['no_initiative'], 1)
        self.assertEqual(self.gi['no_initiative'], 0)

    def test_teams_come_from_the_goal_prefix(self):
        self.assertEqual(self.g['DEMO-G-1']['team'], 'SaaS')
        self.assertEqual(self.g['DEMO-G-2']['team'], 'No team prefix')
        self.assertEqual(self.i['DEMO-S-3']['team'], 'SaaS')

    def test_goal_todos(self):
        todos = self.g['DEMO-G-2']['todos']
        self.assertEqual([t[0] for t in todos], ['Fields', 'Metric', 'Structure', 'Name'])
        self.assertIn('Clear the 2 features linked straight to this goal', todos[2][1])
        self.assertIn('merge it into that goal or close it', dict(self.g['DEMO-G-3']['todos'])['Structure'])

    def test_output_metric_fails_outcome_check(self):
        g = self.g['DEMO-G-3']
        self.assertFalse(g['ch']['outcome'])
        self.assertIn('counts features shipped', dict(g['todos'])['Metric'])
        self.assertTrue(self.g['DEMO-G-1']['ch']['outcome'])

    def test_time_frame_is_never_output(self):
        self.assertTrue(all('tf' not in g and 'time_frame' not in g for g in self.gi['goals']))

    def test_outcome_and_measure_lines_are_recommendations(self):
        i = self.i['DEMO-S-3']
        self.assertNotIn('outcome', i['ch'])
        self.assertEqual((i['rc']['outcome'], i['rc']['measure']), (False, False))
        self.assertEqual([t[0] for t in i['todos']], ['Fields'])
        self.assertIn('Outcome line', i['recs'][0][1])
        data = load('goals.json')
        data['initiatives'][2]['owner'] = 'Sam Patel'
        s3 = {x['id']: x for x in build.build_goals(data, load('judged.json'), HOST)['inis']}['DEMO-S-3']
        self.assertEqual((s3['score'], s3['state']), (100, 'Ready'))  # recommendations never block Ready

    def test_no_linked_features_warning_after_45_days(self):
        self.assertTrue(self.i['DEMO-S-3']['warn'])         # no features, created 46 days before as_of
        self.assertFalse(self.i['DEMO-S-1']['warn'])        # has features
        self.assertIn('No features link to this initiative', self.i['DEMO-S-3']['recs'][1][1])
        data = load('goals.json')
        data['as_of'] = '2027-01-04'                         # 45 days: not yet
        s3 = {x['id']: x for x in build.build_goals(data, load('judged.json'), HOST)['inis']}['DEMO-S-3']
        self.assertFalse(s3['warn'])
        self.assertEqual(build.NO_FEATURES_DAYS, 45)

    def test_initiative_prefix_must_match_the_goal_team(self):
        self.assertEqual([x[0] for x in self.i['DEMO-S-5']['nm']['issues']], ['Team prefix'])
        self.assertEqual(self.i['DEMO-S-3']['nm']['s'], 'pass')

    def test_description_fields_are_stacked(self):
        self.assertEqual([r[0] for r in self.i['DEMO-S-1']['desc']], ['Owner', 'Outcome', 'How we know it worked'])
        self.assertEqual([r[0] for r in self.i['DEMO-S-4']['desc']], ['Outcome', 'How we know it worked'])
        self.assertEqual(self.i['DEMO-S-3']['desc'], [[None, 'Operators recover failed workflows without support.']])

    def test_missing_field_names_it(self):
        data = load('goals.json')
        del data['goals'][1]['m']
        with self.assertRaisesRegex(build.GoalsError, 'goal DEMO-G-2 is missing m'):
            build.build_goals(data, load('judged.json'), HOST)
        data = load('goals.json')
        del data['initiatives'][0]['outcome']
        with self.assertRaisesRegex(build.GoalsError, 'initiative DEMO-S-1 is missing outcome'):
            build.build_goals(data, load('judged.json'), HOST)

    def test_metric_note_required_when_a_metric_check_fails(self):
        data = load('goals.json')
        del data['goals'][1]['metric_note']
        with self.assertRaisesRegex(build.GoalsError, 'goal DEMO-G-2 is missing metric_note'):
            build.build_goals(data, load('judged.json'), HOST)

    def test_unknown_references_are_refused(self):
        data = load('goals.json')
        data['initiatives'][0]['goals'] = ['DEMO-G-7']
        with self.assertRaisesRegex(build.GoalsError, 'links to goal DEMO-G-7, which is not in goals'):
            build.build_goals(data, load('judged.json'), HOST)

    def test_recommended_name_must_pass(self):
        data = load('goals.json')
        data['goals'][2]['name_new'] = 'Validate files faster'
        with self.assertRaisesRegex(build.GoalsError, 'goal DEMO-G-3 has a name_new that fails Team prefix'):
            build.build_goals(data, load('judged.json'), HOST)

    def test_cli_with_goals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'readiness.html')
            r = subprocess.run([sys.executable, BUILD, '--features', os.path.join(FIX, 'judged.json'),
                                '--meta', os.path.join(FIX, 'meta.json'), '--host', HOST, '--prefixes', 'DEMO',
                                '--goals', os.path.join(FIX, 'goals.json'), '--out', out], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('1 of 3 open goals ready, 1 of 4 initiatives ready, 2 goals in the report, '
                          '1 initiative outside open goals, 0 report features with no initiative.', r.stdout)
            self.assertIn('gi', json.loads(read(os.path.join(tmp, 'data.json'))))

    def test_cli_reports_goals_errors(self):
        data = load('goals.json')
        del data['goals'][0]['open']
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'goals.json')
            with open(path, 'w') as fh:
                json.dump(data, fh)
            r = subprocess.run([sys.executable, BUILD, '--features', os.path.join(FIX, 'judged.json'),
                                '--meta', os.path.join(FIX, 'meta.json'), '--prefixes', 'DEMO', '--goals', path,
                                '--out', os.path.join(tmp, 'r.html')], capture_output=True, text=True)
            self.assertIn('goals.json: goal DEMO-G-1 is missing open', r.stderr)

    def test_page_without_goals_has_no_gi(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.build(load('judged.json'), load('meta.json'), HOST, os.path.join(tmp, 'r.html'))
            self.assertNotIn('gi', json.loads(read(os.path.join(tmp, 'data.json'))))


if __name__ == '__main__':
    unittest.main()
