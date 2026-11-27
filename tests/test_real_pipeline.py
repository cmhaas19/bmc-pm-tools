"""Regression tests against a fixture saved from one real run (tests/fixtures/real/).

The fixture holds real Aha! records, so it is git-ignored and these tests skip when it is not
there. See tests/README.md for how to save one. Run from the repo root:

    python3 -m unittest discover -s tests -v
"""
import copy
import filecmp
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'plugins', 'aha-feature-readiness', 'skills', 'aha-feature-readiness', 'scripts')
REAL = os.path.join(ROOT, 'tests', 'fixtures', 'real')
RAW = os.path.join(REAL, 'raw')
# The report column that holds the product area name in the fixture's report.
AREA_COLUMN = 'tbl_7710025311407865934_custom_field_7712280502499423612'
TODAY = '2026-11-27'
HOST = 'https://bmc.aha.io'
META = {'title': 'Regression feature readiness', 'eyebrow': 'Regression', 'report_url': '',
        'pulled': 'Pulled from Aha! for the regression fixture.', 'source': 'Source: regression fixture.'}
MECHANICAL_FIELDS = ['area', 'pa', 'value', 'ini_id', 'ini_name', 'goal_id', 'goal_name', 'goal_s', 'goal_note',
                     'mf_s', 'mf_note', 'feature_goals']
HAVE_FIXTURE = os.path.isdir(RAW) and os.path.isfile(os.path.join(REAL, 'expected_mechanical.json'))


def module(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, SCRIPTS)
    spec.loader.exec_module(m)
    return m


extract, prepare, condense, build = (module(n) for n in ('extract', 'prepare', 'condense', 'build'))


def raw_files():
    return sorted(glob.glob(os.path.join(RAW, 'features-*.json'))) + [
        os.path.join(RAW, n) for n in ('initiatives.json', 'master_features.json')] + sorted(
        glob.glob(os.path.join(RAW, 'goals-*.json')))


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True)
    if r.returncode:
        raise AssertionError(f'{script} failed: {r.stderr}')
    return r.stdout


def pipeline(out, judged):
    """Run extract, prepare, condense, and build into out/ and return out."""
    run('extract.py', '--out', os.path.join(out, 'extracted'), *raw_files())
    run('prepare.py', '--extracted', os.path.join(out, 'extracted'), '--report', os.path.join(RAW, 'report.json'),
        '--area-column', AREA_COLUMN, '--out', os.path.join(out, 'prepared'), '--today', TODAY)
    run('condense.py', '--extracted', os.path.join(out, 'extracted'), '--out', os.path.join(out, 'condensed'))
    with open(os.path.join(out, 'judged.json'), 'w', encoding='utf-8') as fh:
        json.dump(judged, fh)
    with open(os.path.join(out, 'meta.json'), 'w', encoding='utf-8') as fh:
        json.dump(META, fh)
    os.makedirs(os.path.join(out, 'page'), exist_ok=True)
    run('build.py', '--features', os.path.join(out, 'judged.json'), '--meta', os.path.join(out, 'meta.json'),
        '--host', HOST, '--prefixes', 'CTM,CONTM,BEACON,DQ', '--out', os.path.join(out, 'page', 'readiness.html'),
        '--prepared', os.path.join(out, 'prepared', 'mechanical.json'))
    return out


def judgments(ids):
    """Deterministic made-up judgment fields covering every judged.json judgment path."""
    out = []
    for n, fid in enumerate(ids):
        j = {'id': fid, 'ini_s': ['pass', 'fail', 'pass', 'blocked', 'fail'][n % 5],
             'prd': {'Problem': n % 3, 'Persona': (n + 1) % 3, 'Evidence': (n + 2) % 3, 'Scope': (n // 3) % 3},
             'intake': [(n + k) % 2 == 0 for k in range(9)], 'd': [(n + k) % 5 for k in range(8)],
             'blockers': [[n % 8, f'Blocker for feature {fid}.']] if n % 2 else []}
        if j['ini_s'] == 'fail':
            j['ini_note'] = f'Move feature {fid} to initiative CTM-S-25 under goal CONTM-G-11.'
        if j['ini_s'] == 'blocked':
            j['ini_note'] = 'Waiting on the initiative decision.'
        if n % 4 == 1:
            j['mf_target'] = 'CTM-S-25'
        if n % 7 == 3:
            j['goal_note'] = f'Custom goal note for feature {fid}.'
        if n % 6 == 2:
            j['internal'] = True
        if n % 9 == 4:
            j['mistyped'] = 'Customers ask for it.'
        j['fb'] = {c: f'{c} action for {fid}.' for c, v in j['prd'].items() if v < 2}
        out.append(j)
    return out


@unittest.skipUnless(HAVE_FIXTURE, 'the real-run fixture is not saved locally (see tests/README.md)')
class RealPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.expected = load(os.path.join(REAL, 'expected_mechanical.json'))
        cls.ids = list(cls.expected)
        cls.out = pipeline(os.path.join(cls.tmp, 'a'), judgments(cls.ids))
        cls.prepared = load(os.path.join(cls.out, 'prepared', 'mechanical.json'))
        cls.features = load(os.path.join(cls.out, 'extracted', 'features.json'))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    # a. Mechanical parity ------------------------------------------------------------------
    def test_a_mechanical_fields_match_hand_checked_file(self):
        self.assertEqual(sorted(self.prepared), sorted(self.expected))
        for fid, exp in self.expected.items():
            for k in MECHANICAL_FIELDS:
                with self.subTest(feature=fid, field=k):
                    self.assertEqual(self.prepared[fid][k], exp[k])

    def test_a_copied_fields_match_report_rows(self):
        doc = load(os.path.join(RAW, 'report.json'))['result']
        cols = doc['report_configuration']['columns']
        c = {k: cols.index(k) for k in ('features_reference_num', 'features_name', 'features_status',
                                         'features_workflow_kind_id', 'features_assigned_to_user_id')}
        for row in doc['report_data']['rows']:
            p = self.prepared[row[c['features_reference_num']]]
            with self.subTest(feature=p['id']):
                self.assertEqual(p['name'], row[c['features_name']].strip())
                self.assertEqual(p['status'], row[c['features_status']])
                self.assertEqual(p['kind'], row[c['features_workflow_kind_id']])
                self.assertEqual(p['pm'], row[c['features_assigned_to_user_id']])

    # b. Score parity -----------------------------------------------------------------------
    def test_b_old_and_merged_paths_give_identical_data(self):
        full = []
        for j in judgments(self.ids):
            exp = self.expected[j['id']]
            f = next(x for x in self.features if x['id'] == j['id'])
            rec = {'id': j['id'], 'name': f['name'].strip(), 'pm': f['pm'], 'status': f['status'], 'kind': f['kind']}
            rec.update({k: exp[k] for k in MECHANICAL_FIELDS})
            if j.get('mf_target') and exp['mf_s'] == 'fail':
                mf, y = re.match(r'Remove master feature (\S+), which links to (?:initiative (\S+)|no initiative),',
                                 exp['mf_note']).groups()
                rec['mf_note'] = (f'Remove master feature {mf}, which links to '
                                  f"{'initiative ' + y if y else 'no initiative'}, and pick one under initiative "
                                  f"{j['mf_target']} if one exists, or leave it empty.")
            if j['ini_s'] == 'blocked':
                rec['goal_s'] = 'blocked'
            rec.update({k: v for k, v in j.items() if k != 'mf_target'})
            full.append(rec)
        old = os.path.join(self.tmp, 'old')
        os.makedirs(old)
        build.PREFIXES = {'CTM', 'CONTM', 'BEACON', 'DQ'}
        build.build(full, META, HOST, os.path.join(old, 'readiness.html'))
        new_data = load(os.path.join(self.out, 'page', 'data.json'))
        old_data = load(os.path.join(old, 'data.json'))
        self.assertEqual(len(new_data['features']), 46)
        for o, n in zip(old_data['features'], new_data['features']):
            with self.subTest(feature=o['id']):
                self.assertEqual(o, n)
        self.assertEqual(old_data, new_data)

    # c. Condenser completeness ---------------------------------------------------------------
    def test_c_condenser_keeps_every_line(self):
        assert_complete(self, self.features, load(os.path.join(self.out, 'condensed', 'condensed.json')),
                        load(os.path.join(self.out, 'condensed', 'boilerplate.json')))

    def test_c_unique_single_cell_row_is_kept(self):
        feats = copy.deepcopy(self.features)
        line = '|   Only this feature says this in a single cell   |'
        feats[0]['description'] += '\n' + line
        per = condense.condense(feats, {})[1]
        self.assertIn('| Only this feature says this in a single cell |', per[feats[0]['id']])

    # d. Template change ----------------------------------------------------------------------
    def test_d_renamed_template_is_still_stripped_and_complete(self):
        renames = [('Acceptance criteria', 'Done when'), ('Audit Trail', 'Audit log'),
                   ('Supportability', 'Support readiness'), ('Documentation', 'Docs plan'),
                   ('Accessibility', 'A11y'), ('Capacity and Performance', 'Scale and speed'),
                   ('Version Compatibility', 'Version support'), ('Cost and Pricing', 'Commercials'),
                   ('Usage Data Reporting', 'Telemetry'), ('Information Security', 'Security review'),
                   ('**Feature name:**', '**Name of feature:**')]

        def rename(text):
            for a, b in renames:
                text = re.sub(re.escape(a), b, text, flags=re.I)
            return text
        feats = copy.deepcopy(self.features)
        for f in feats:
            f['description'] = rename(f['description'])
            for r in f['requirements']:
                r['description'] = rename(r['description'])
                r['name'] = rename(r['name'])
        _, per, _, bp, _, _ = condense.condense(feats, {})
        lines = {b['line'] for b in bp}
        for row in ['| audit log |', '| support readiness |', '| docs plan |', '| a11y |', '| scale and speed |',
                    '| version support |', '| commercials |', '| telemetry |', '| security review | na |',
                    '| **name of feature:** |']:
            self.assertIn(row, lines)
        self.assertFalse(any('audit trail' in l for l in lines))
        original = load(os.path.join(self.out, 'condensed', 'boilerplate.json'))
        self.assertEqual(len(bp), len(original))
        assert_complete(self, feats, per, bp)

    # e. Determinism --------------------------------------------------------------------------
    def test_e_two_runs_are_byte_identical(self):
        second = pipeline(os.path.join(self.tmp, 'b'), judgments(self.ids))
        cmp = filecmp.dircmp(self.out, second)
        diffs = []

        def walk(c, path=''):
            diffs.extend(os.path.join(path, f) for f in c.diff_files + c.left_only + c.right_only)
            for name, sub in c.subdirs.items():
                walk(sub, os.path.join(path, name))
        walk(cmp)
        self.assertEqual(diffs, [])
        for sub in ['extracted', 'prepared', 'condensed', 'page']:
            for name in os.listdir(os.path.join(self.out, sub)):
                a, b = os.path.join(self.out, sub, name), os.path.join(second, sub, name)
                with self.subTest(file=f'{sub}/{name}'):
                    self.assertTrue(filecmp.cmp(a, b, shallow=False))


def tokens(s):
    # The spec replaces each image with [image], so an image counts as the word "image".
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' [image] ', s)
    s = re.sub(r'<img\b[^>]*>', ' [image] ', s, flags=re.I)
    return tuple(re.findall(r'\w+', s))


def assert_complete(test, features, per, boilerplate):
    """Every raw line with content is in the condensed text or is boilerplate by the rule."""
    n = len(features)
    stripped = {b['line'] for b in boilerplate}
    # Check the rule itself: each stripped line is in more than half the features, and at least 3.
    for b in boilerplate:
        have = sum(1 for f in features if any(
            condense.clean_line(l) is not None and condense.key(condense.clean_line(l)) == b['line']
            for t in [f['description']] + [r['description'] for r in f['requirements']] for l in t.split('\n')))
        test.assertGreater(have, n / 2, b['line'])
        test.assertGreaterEqual(have, 3, b['line'])
    for f in features:
        kept = {tokens(l) for l in per[f['id']].split('\n')}
        text = per[f['id']]
        for t in [f['description']] + [r['description'] for r in f['requirements']]:
            for raw in t.split('\n'):
                tk = tokens(raw)
                if not tk or tk in kept:
                    continue
                cleaned = condense.clean_line(raw)
                with test.subTest(feature=f['id'], line=raw[:80]):
                    test.assertTrue(cleaned is not None and condense.key(cleaned) in stripped,
                                    f'{f["id"]}: line missing from condensed text: {raw[:120]!r}')
        for r in f['requirements']:
            test.assertIn(' '.join(r['name'].split()), text)


if __name__ == '__main__':
    unittest.main()
