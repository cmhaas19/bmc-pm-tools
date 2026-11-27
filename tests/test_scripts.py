"""Unit tests for extract.py, prepare.py, and the build.py merge, on small made-up records.

These cover rules the real-run fixture does not exercise. All IDs use the DEMO prefix.
Run from the repo root:  python3 -m unittest discover -s tests -v
"""
import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'plugins', 'aha-feature-readiness', 'skills', 'aha-feature-readiness', 'scripts')


def module(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, SCRIPTS)
    spec.loader.exec_module(m)
    return m


extract, prepare, build = module('extract'), module('prepare'), module('build')
TODAY = dt.date(2026, 11, 27)


def ws(name, cat):
    return {'name': name, 'workflow_status_category': {'name': cat} if cat else None}


def goal(ref, status=None, progress=0, tf=None):
    return {'id': ref, 'name': f'Goal {ref}', 'status': status, 'progress': progress, 'time_frame': tf, 'initiatives': []}


def write(d, name, obj):
    with open(os.path.join(d, name), 'w', encoding='utf-8') as fh:
        json.dump(obj, fh)


class PeriodTests(unittest.TestCase):
    def test_periods(self):
        pe = prepare.period_end
        self.assertEqual(pe('FY27', 4), dt.date(2027, 3, 31))
        self.assertEqual(pe('FY2027', 1), dt.date(2027, 12, 31))
        self.assertEqual(pe('Q1 FY27', 4), dt.date(2026, 6, 30))
        self.assertEqual(pe('H2 FY26', 4), dt.date(2026, 3, 31))
        self.assertEqual(pe('Q2 2026', 4), dt.date(2026, 6, 30))
        self.assertEqual(pe('Mar 2026', 4), dt.date(2026, 3, 31))
        self.assertEqual(pe('2026', 4), dt.date(2026, 12, 31))
        self.assertIsNone(pe('Ongoing', 4))
        self.assertIsNone(pe('Sprint 12b', 4))


class PrepareRuleTests(unittest.TestCase):
    """Each initiative links to goals that exercise one closed-goal rule."""

    @classmethod
    def setUpClass(cls):
        goals = [goal('DEMO-G-1', 'Abandoned'), goal('DEMO-G-2', 'Achieved'), goal('DEMO-G-3', None, 100),
                 goal('DEMO-G-4', None, 0, 'FY26'), goal('DEMO-G-5', None, 0, 'FY27'), goal('DEMO-G-6', None, 0, 'Q2 2026'),
                 goal('DEMO-G-7', None, 0, 'Sprint 12b'), goal('DEMO-G-8', 'On track', 0, 'Ongoing'), goal('DEMO-G-9')]
        goals[7]['initiatives'] = [{'id': 'DEMO-S-2', 'name': 'Two', 'description': 'Outcome two.', 'status': 'On track', 'status_category': 'In progress'},
                                   {'id': 'DEMO-S-3', 'name': 'Three', 'description': 'Outcome three.', 'status': 'Shipped', 'status_category': 'Done'}]
        inis = [('DEMO-S-1', ['DEMO-G-1', 'DEMO-G-2'], 'Not started'), ('DEMO-S-2', ['DEMO-G-3', 'DEMO-G-8'], 'In progress'),
                ('DEMO-S-3', ['DEMO-G-8'], 'Done'), ('DEMO-S-4', ['DEMO-G-4'], 'Not started'),
                ('DEMO-S-5', ['DEMO-G-5'], 'Not started'), ('DEMO-S-6', ['DEMO-G-6'], 'Not started'),
                ('DEMO-S-7', ['DEMO-G-7'], 'Not started'), ('DEMO-S-8', ['DEMO-G-9'], 'Not started'),
                ('DEMO-S-9', ['DEMO-G-8'], 'Will not do')]
        inis = [{'id': i, 'name': f'Initiative {i}', 'description': '', 'status': 'Shipped' if c == 'Done' else c,
                 'status_category': c, 'goals': g} for i, g, c in inis]
        mfs = [{'id': 'DEMO-E-1', 'name': 'Epic', 'initiative': 'DEMO-S-2'}, {'id': 'DEMO-E-2', 'name': 'Loose', 'initiative': ''}]

        def feat(n, ini, **kw):
            f = {'id': f'DEMO-{n}', 'name': f'Feature {n}', 'kind': 'Feature', 'status': 'New', 'status_category': 'Not started',
                 'pm': 'Pat Doe', 'updated_at': '', 'initiative': ini, 'master_feature': '', 'goals': [], 'value': '3',
                 'product_area_ids': ['1'], 'customers': [], 'jira_key': '', 'jira_url': '', 'description': '', 'requirements': []}
            f.update(kw)
            return f
        feats = [feat(i + 1, f'DEMO-S-{i + 1}') for i in range(9)]
        feats += [feat(10, 'DEMO-S-2', goals=['DEMO-G-8'], value='7', product_area_ids=[], master_feature='DEMO-E-2'),
                  feat(11, 'DEMO-S-2', master_feature='DEMO-E-1', value=None)]
        cls.tmp = tempfile.TemporaryDirectory()
        d = cls.tmp.name
        for name, obj in [('features.json', feats), ('initiatives.json', inis), ('master_features.json', mfs), ('goals.json', goals)]:
            write(d, name, obj)
        report = {'result': {'report_configuration': {'columns': ['features_reference_num', 'initiatives_name', 'area']},
                             'report_data': {'rows': [[f['id'], None, 'Area X'] for f in feats]}}}
        cls.m, cls.catalog, cls.notes = prepare.prepare(d, report, 'area', TODAY, 4)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def g(self, n):
        m = self.m[f'DEMO-{n}']
        return m['goal_s'], m['goal_id'], m['goal_note']

    def test_closed_by_status(self):
        self.assertEqual(self.g(1), ('fail', 'DEMO-G-1', 'Initiative DEMO-S-1 links only to closed goals: '
                                     'goal DEMO-G-1 (status Abandoned) and goal DEMO-G-2 (status Achieved).'))

    def test_open_goal_wins_over_closed_one(self):
        self.assertEqual(self.g(2), ('pass', 'DEMO-G-8', ''))

    def test_done_or_will_not_do_initiative_does_not_count(self):
        self.assertEqual(self.g(3), ('fail', 'DEMO-G-8', 'Initiative DEMO-S-3 is Shipped, so it does not count.'))
        self.assertEqual(self.g(9)[0], 'fail')

    def test_ended_and_current_time_frames(self):
        self.assertEqual(self.g(4)[2], 'Initiative DEMO-S-4 links only to closed goals: goal DEMO-G-4 (time frame FY26 has ended).')
        self.assertEqual(self.g(5)[0], 'pass')
        self.assertEqual(self.g(6)[2], 'Initiative DEMO-S-6 links only to closed goals: goal DEMO-G-6 (time frame Q2 2026 has ended).')

    def test_unrecognized_time_frame_is_open_and_listed(self):
        self.assertEqual(self.g(7)[0], 'pass')
        self.assertEqual(self.notes['unrecognized_time_frames'], [{'goal': 'DEMO-G-7', 'time_frame': 'Sprint 12b'}])

    def test_goals_without_status_are_open_and_listed(self):
        self.assertEqual(self.g(8)[0], 'pass')
        self.assertIn('DEMO-G-9', self.notes['goals_without_status'])
        self.assertNotIn('DEMO-G-8', self.notes['goals_without_status'])  # it has a status
        self.assertNotIn('DEMO-G-1', self.notes['goals_without_status'])  # closed

    def test_progress_100_closes(self):
        self.assertNotIn('DEMO-G-3', [c['goal_id'] for c in self.catalog])

    def test_catalog_lists_open_goals_and_skips_done_initiatives(self):
        g8 = next(c for c in self.catalog if c['goal_id'] == 'DEMO-G-8')
        self.assertEqual([i['id'] for i in g8['initiatives']], ['DEMO-S-2'])
        self.assertEqual(g8['initiatives'][0]['outcome'], 'Outcome two.')

    def test_feature_fields(self):
        m = self.m['DEMO-10']
        self.assertEqual((m['feature_goals'], m['value'], m['pa'], m['area']), (True, None, False, 'Area X'))
        self.assertEqual(m['mf_note'], 'Remove master feature DEMO-E-2, which links to no initiative, and pick one '
                                       'under initiative DEMO-S-2 if one exists, or leave it empty.')
        self.assertEqual((self.m['DEMO-11']['mf_s'], self.m['DEMO-11']['value']), ('pass', None))
        self.assertEqual(self.m['DEMO-1']['mf_s'], 'na')


class SlimReportTests(unittest.TestCase):
    def test_slim_report_matches_full_result(self):
        cols = ['features_reference_num', 'initiatives_name', 'area']
        rows = [['DEMO-1', ' Ini ', 'Area']]
        full = {'result': {'report_configuration': {'columns': cols}, 'report_data': {'rows': rows}}}
        self.assertEqual(prepare.report_rows(full, 'area'), prepare.report_rows({'columns': cols, 'rows': rows}, 'area'))
        with self.assertRaisesRegex(prepare.PrepareError, 'is not a report column'):
            prepare.report_rows(full, 'nope')


class MergeTests(unittest.TestCase):
    prepared = {'DEMO-1': {'id': 'DEMO-1', 'goal_s': 'pass', 'goal_note': '', 'mf_s': 'fail', 'mf_id': 'DEMO-E-1',
                           'mf_ini': 'DEMO-S-9', 'mf_note': 'default', 'area': 'A'}}

    def test_judgment_wins_and_mf_target_rewrites_note(self):
        out = build.merge(self.prepared, [{'id': 'DEMO-1', 'mf_target': 'DEMO-S-2', 'area': 'B'}])[0]
        self.assertEqual(out['mf_note'], 'Remove master feature DEMO-E-1, which links to initiative DEMO-S-9, and pick '
                                         'one under initiative DEMO-S-2 if one exists, or leave it empty.')
        self.assertEqual(out['area'], 'B')
        self.assertNotIn('mf_target', out)
        self.assertNotIn('mf_id', out)

    def test_blocked_initiative_blocks_goal(self):
        self.assertEqual(build.merge(self.prepared, [{'id': 'DEMO-1', 'ini_s': 'blocked'}])[0]['goal_s'], 'blocked')
        self.assertEqual(build.merge(self.prepared, [{'id': 'DEMO-1', 'ini_s': 'blocked', 'goal_s': 'pass'}])[0]['goal_s'], 'pass')

    def test_ids_must_match(self):
        with self.assertRaisesRegex(ValueError, 'not judged: DEMO-1; not prepared: DEMO-2'):
            build.merge(self.prepared, [{'id': 'DEMO-2'}])


class ExtractTests(unittest.TestCase):
    def feature(self, **drop):
        f = {'id': 'DEMO-1', 'name': 'F', 'record_type': 'feature', 'workflow_kind': {'name': 'Feature'},
             'workflow_status': ws('New', 'Not started'), 'assigned_to_user': None, 'updated_at': 'x',
             'initiative_reference_num': None, 'epic_reference_num': None, 'goals': [], 'custom_fields': [],
             'custom_object_links': [], 'integration_fields': [], 'description': '',
             'requirements': {'records': [], 'total_count': 0, 'retrieved_count': 0}}
        for k in drop:
            f.pop(k)
        return f

    def run_extract(self, records):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'in.json')
            write(d, 'in.json', {'success': True, 'result': {'results': records}})
            r = subprocess.run([sys.executable, os.path.join(SCRIPTS, 'extract.py'), '--out', os.path.join(d, 'out'), path],
                               capture_output=True, text=True)
            skipped = None
            if r.returncode == 0:
                with open(os.path.join(d, 'out', 'skipped.json'), encoding='utf-8') as fh:
                    skipped = json.load(fh)
            return r, skipped

    def test_missing_field_names_the_record(self):
        r, _ = self.run_extract([self.feature(workflow_kind=1)])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("DEMO-1: missing field 'workflow_kind'", r.stderr)

    def test_partial_requirements_fail(self):
        f = self.feature()
        f['requirements'] = {'records': [], 'total_count': 3, 'retrieved_count': 0}
        r, _ = self.run_extract([f])
        self.assertIn('DEMO-1: requirements has 3 records but only 0 were returned', r.stderr)

    def test_hand_written_master_feature_list(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, 'mf.json', [{'record_type': 'epic', 'id': 'DEMO-E-1', 'initiative_reference_num': 'DEMO-S-1'},
                                 {'record_type': 'epic', 'id': 'DEMO-E-2', 'initiative_reference_num': None}])
            data, _ = extract.extract([os.path.join(d, 'mf.json')])
            self.assertEqual(data['master_features'], [{'id': 'DEMO-E-1', 'initiative': 'DEMO-S-1'},
                                                       {'id': 'DEMO-E-2', 'initiative': ''}])
            write(d, 'bad.json', [{'record_type': 'epic', 'id': 'DEMO-E-3'}])
            with self.assertRaisesRegex(extract.ExtractError, "DEMO-E-3: missing field 'initiative'"):
                extract.extract([os.path.join(d, 'bad.json')])

    def test_not_found_and_unknown_types_are_listed(self):
        r, skipped = self.run_extract([self.feature(), 'Record with ID DEMO-9 not found', {'id': '5', 'record_type': 'idea'}])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([s['reason'] for s in skipped], ['Record with ID DEMO-9 not found', "record type 'idea' is not used"])
        self.assertIn('Skipped in in.json', r.stderr)


if __name__ == '__main__':
    unittest.main()
