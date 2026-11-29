"""Score judged features and build the readiness page.

Usage:
  python3 build.py --features judged.json --meta meta.json --host https://bmc.aha.io \
      --prefixes CTM,CONTM --out readiness.html [--no-eng]

judged.json: a list of feature records in the shape score() documents below. Fields in
DEFAULTS may be left out. With --no-eng, intake, d, and blockers are not needed and the
page leaves out the engineering review preview.
meta.json: {"title", "eyebrow", "report_url", "pulled", "source", "records"}, where "records" maps
each fetched reference (feature, requirement, initiative, master feature, goal) to its name.
Feature names are checked with names.py (beside this script) and scored all or nothing.
Writes the page (one self-contained HTML file) and data.json beside it.
"""
import json, html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names  # noqa: E402

# The skill's version, shown on the page. Keep it equal to version in the plugin's plugin.json
# (the Claude app zip holds only the skill folder, so the page cannot read plugin.json).
VERSION = '1.1.7'
W = [14, 16, 14, 12, 16, 14, 10, 4]
# Points per check. The PRD's 40 are 10 per category (Problem, Persona, Evidence, Scope).
POINTS = {'prd': 40, 'ini': 20, 'value': 15, 'name': 10, 'pa': 8, 'mf': 7}
BASICS = ['problem', 'customer value', 'persona', 'success metrics', 'scope',
          'numbered requirements', 'acceptance criteria', 'dependencies', 'risks']
DIMS = ['Scope & completeness', 'Risk', 'Testability', 'Coverage', 'Acceptance criteria',
        'Release readiness', 'Regression & detection', 'Automation readiness']
PATH = {'S': 'initiatives', 'E': 'epics', 'G': 'strategic_imperatives', 'R': 'releases', None: 'features'}
TYPE = {'S': 'initiative', 'E': 'master feature', 'G': 'goal', 'R': 'release', None: 'feature'}
# Set PREFIXES to the reference prefixes of the records you fetched (for example {'CTM', 'CONTM'}),
# so IDs such as ISO-27001 in PRD text are not turned into Aha! links.
PREFIXES = {'CTM', 'CONTM'}  # replaced by --prefixes
# Names of the records the text refers to, {reference: name}, from meta.json "records". link() adds
# each name after its reference so a reader knows the record without opening it.
RECORDS = {}
REQUIRED = ['id', 'name', 'pm', 'status', 'kind', 'ini_s', 'goal_s', 'prd']
ENG_FIELDS = ['intake', 'd', 'blockers']
# Values used when a field is left out of a judged.json record.
DEFAULTS = {'internal': False, 'mistyped': '', 'area': '', 'ini_id': '', 'ini_name': '', 'ini_note': '',
            'goal_id': '', 'goal_name': '', 'goal_note': '', 'mf_s': 'na', 'mf_note': '', 'value': None,
            'value_na': False, 'pa': False, 'pa_na': False, 'feature_goals': False, 'fb': {}, 'blockers': [],
            'group': '', 'name_new': '', 'name_mismatch': ''}
# name_s and name_issues default to the script's flags from names.check(): "pass" with no issues
# when it finds nothing, otherwise "fail" with its flags.


def fill(f, eng=True):
    """Return the record with defaults filled in, or raise ValueError naming what is missing."""
    need = REQUIRED + (ENG_FIELDS[:2] if eng else [])
    missing = [k for k in need if k not in f]
    if missing:
        raise ValueError(f"feature {f.get('id', '?')} is missing {', '.join(missing)}")
    f = {**DEFAULTS, **f}
    for k, ok in (('ini_s', ('pass', 'fail')), ('goal_s', ('pass', 'fail')), ('mf_s', ('pass', 'fail', 'na'))):
        if f[k] not in ok:
            raise ValueError(f"feature {f['id']} has {k} {f[k]!r}; use {' or '.join(map(repr, ok))}")
    flags = names.check(f['name'], f['area'], f['group'])
    f.setdefault('name_s', 'fail' if flags else 'pass')
    f.setdefault('name_issues', flags if f['name_s'] == 'fail' else [])
    if f['name_s'] == 'fail':
        if not f['name_new']:
            raise ValueError(f"feature {f['id']} is missing name_new (its name fails rule "
                             f"{', '.join(str(r) for r, _ in f['name_issues']) or '?'})")
        bad = names.check(f['name_new'], f['area'], f['group'])
        if bad:
            raise ValueError(f"feature {f['id']} has a name_new that fails rule {bad[0][0]}: {bad[0][1]}")
    return f

def ref_re():
    p = '|'.join(sorted(map(re.escape, PREFIXES), key=len, reverse=True))
    return re.compile(rf'\b((?:{p})-(?:([SEGR])-)?\d+)(-\d+)?\b')

def link(text, host, typed=True, named=None):
    """Escape text and turn Aha! references into links, adding the record type before each one
    and, from RECORDS, the record's name after its first mention unless the text already gives it."""
    t = html.escape(str(text))
    named = typed if named is None else named
    seen = set()
    def sub(m):
        ref, kind, req = m.group(1), m.group(2), m.group(3)
        if req:
            url, word = f'{host}/requirements/{ref}{req}', 'requirement'
        else:
            url, word = f'{host}/{PATH[kind]}/{ref}', TYPE[kind]
        a = f'<a href="{url}" target="_blank" rel="noopener">{ref}{req or ""}</a>'
        name = RECORDS.get(ref + (req or '')) if named else None
        if name and ref + (req or '') not in seen:
            seen.add(ref + (req or ''))
            after = html.unescape(t[m.end():m.end() + len(name) + 8]).lower()
            if name.lower() not in after:
                a += f' ({html.escape(name)})'
        before = re.sub(r'<[^>]+>', '', t[:m.start()]).rstrip().lower()
        return a if (not typed or before.endswith(word)) else f'{word} {a}'
    return ref_re().sub(sub, t)

def verdict(d):
    trr = round(sum(w * (x or 0) / 4 for w, x in zip(W, d)))
    bands = ['Not ready', 'Needs revision', 'Ready with conditions', 'Ready']
    lvl = 3 if trr >= 85 else 2 if trr >= 70 else 1 if trr >= 55 else 0
    if (d[1] or 0) <= 1 or (d[4] or 0) <= 1 or sum(1 for x in d if (x or 0) <= 2) >= 2:
        lvl = max(0, lvl - 1)
    return trr, bands[lvl]

def score(f, host, eng=True, strict_names=True):
    # f: id, name, pm (full name), status, kind, internal (bool), mistyped (reason or ''),
    # area, ini_id, ini_name, ini_s ('pass'|'fail'), ini_note, goal_id, goal_name,
    # goal_s ('pass'|'fail'), goal_note, mf_s ('pass'|'fail'|'na'), mf_note,
    # value (str or None), value_na (bool), pa (bool), pa_na (bool), feature_goals (bool),
    # prd: {Problem, Persona, Evidence, Scope: 0|1|2}, fb: {category: action text},
    # intake: [9 bools], d: [8 ints 0-4], blockers: [[dim index 0-7, text]],
    # group (workspace or product group name), name_s ('pass'|'fail'), name_issues: [[rule 1-10, text]],
    # name_new (required when name_s is 'fail'), name_mismatch (text or '')
    f = fill(f, eng)
    cats, earned, avail, prd, prd_av = [], 0, 0, 0, 0
    for n in ['Problem', 'Persona', 'Evidence', 'Scope']:
        scored = not (f['internal'] and n in ('Persona', 'Evidence'))
        v = f['prd'][n]
        cats.append({'n': n, 'v': v if scored else None})
        if scored:
            prd += {2: 10, 1: 5, 0: 0}[v]; prd_av += 10
    earned += prd; avail += prd_av
    if not f['value_na']:
        avail += POINTS['value']; earned += POINTS['value'] if f['value'] else 0
    if not f['pa_na']:
        avail += POINTS['pa']; earned += POINTS['pa'] if f['pa'] else 0
    avail += POINTS['name']; earned += POINTS['name'] if f['name_s'] == 'pass' else 0
    ini_ok = f['ini_s'] == 'pass' and f['goal_s'] == 'pass'
    avail += POINTS['ini']; earned += POINTS['ini'] if ini_ok else 0
    avail += POINTS['mf']; earned += POINTS['mf'] if f['mf_s'] in ('pass', 'na') else 0
    s = round(100 * earned / avail) if avail else 0
    basics = (f['prd']['Problem'] >= 1 and (f['value'] or f['value_na']) and (f['pa'] or f['pa_na'])
              and (f['name_s'] == 'pass' or not strict_names))
    # With strict_names off, a failing name still costs its points but does not block Ready.
    state = 'Ready' if ini_ok and basics else 'Not ready'
    todos = []
    if f['mistyped']: todos.append(['Type', link('Change the type to Feature. ' + f['mistyped'], host)])
    if f['ini_s'] == 'fail': todos.append(['Initiative', link(f['ini_note'], host)])
    if f['goal_s'] == 'fail': todos.append(['Goal', link(f['goal_note'], host)])
    if f['feature_goals']: todos.append(['Goal', 'Clear the goal on the feature. Features link to initiatives, never to goals.'])
    if f['mf_s'] == 'fail': todos.append(['Master feature', link(f['mf_note'], host)])
    if not f['value'] and not f['value_na']: todos.append(['Value', 'Enter a Value from 1 to 5.'])
    if not f['pa'] and not f['pa_na']: todos.append(['Product area', 'Select a product area on the feature.'])
    for c in cats:
        if c['v'] is not None and c['v'] < 2 and f['fb'].get(c['n']):
            todos.append([c['n'], link(f['fb'][c['n']], host)])
    name_out = {'s': f['name_s'], 'new': f['name_new'],
                'issues': [[r, names.RULES.get(r, f'Rule {r}'), link(t, host)] for r, t in f['name_issues']],
                'mismatch': link(f['name_mismatch'], host) if f['name_mismatch'] else ''}
    eng_out = None
    if eng:
        trr, verd = verdict(f['d'])
        missing = [b for b, ok in zip(BASICS, f['intake']) if not ok]
        ml = ', '.join(missing[:-1]) + (', and ' if len(missing) > 2 else ' and ') + missing[-1] if len(missing) > 1 else (missing[0] if missing else 'none')
        eng_out = {'trr': trr, 'verdict': verd, 'intake_n': sum(f['intake']), 'missing': ml,
                   'd': f['d'], 'gaps': [[i, link(t, host)] for i, t in f['blockers']]}
    ini_html = (link(f['ini_id'], host, typed=False) + ' ' + html.escape(f['ini_name'])) if f['ini_id'] else 'No initiative'
    goal_html = (link(f['goal_id'], host, typed=False) + ' ' + html.escape(f['goal_name'])) if f['goal_id'] else link(f['goal_note'] or 'No goal', host)
    return {
        'id': f['id'], 'name': f['name'], 'pm': f['pm'].split()[0], 'state': state, 'score': s,
        'status': f['status'], 'kind': f['kind'], 'area': f['area'] or 'No product area',
        'ini': ini_html, 'ini_s': f['ini_s'],
        'goal': goal_html, 'goal_s': f['goal_s'],
        'mf_s': 'pass' if f['mf_s'] == 'na' else f['mf_s'],
        'val': f['value'], 'pa': bool(f['pa']), 'prd': prd, 'prd_avail': prd_av,
        'mistyped': bool(f['mistyped']), 'cats': cats, 'todos': todos,
        'eng': eng_out, 'nm': name_out,
    }


def build(features, meta, host, out, eng=True, strict_names=True):
    global RECORDS
    RECORDS = {k: names.clean(v) for k, v in (meta.get('records') or {}).items() if v and names.clean(v)}
    meta = {k: v for k, v in meta.items() if k != 'records'}
    scored = [score(f, host, eng, strict_names) for f in features]
    firsts = {}
    for f in features:
        firsts.setdefault(f['pm'].split()[0], set()).add(f['pm'])
    pms, fix = {}, {}
    for first, full in firsts.items():
        if len(full) == 1:
            pms[first] = next(iter(full))
        else:
            for n in full:
                key = n.split()[0] + ' ' + n.split()[-1][0] + '.'
                pms[key] = n; fix[n] = key
    for f, s in zip(features, scored):
        if f['pm'] in fix:
            s['pm'] = fix[f['pm']]
    data = {'meta': meta, 'version': VERSION, 'pms': pms, 'eng': eng, 'strict_names': strict_names,
            'features': scored}
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
    page = open(os.path.join(here, 'page.html')).read()
    css = open(os.path.join(here, 'app.css')).read()
    js = open(os.path.join(here, 'app.js')).read()
    blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    page = (page.replace('__TITLE__', html.escape(meta.get('title', 'Feature readiness')))
                .replace('__CSS__', css).replace('__JS__', js).replace('__DATA__', blob))
    open(out, 'w').write(page)
    json.dump(data, open(os.path.join(os.path.dirname(os.path.abspath(out)), 'data.json'), 'w'), indent=1)
    return data


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--features', required=True)
    ap.add_argument('--meta', required=True)
    ap.add_argument('--host', default='https://bmc.aha.io')
    ap.add_argument('--prefixes', required=True)
    ap.add_argument('--out', default='readiness.html')
    ap.add_argument('--no-eng', action='store_true', help='leave out the engineering review preview')
    ap.add_argument('--names-optional', action='store_true',
                    help='a failing name still costs its 10 points but does not block Ready')
    a = ap.parse_args()
    PREFIXES = set(p.strip() for p in a.prefixes.split(',') if p.strip())
    try:
        d = build(json.load(open(a.features)), json.load(open(a.meta)), a.host.rstrip('/'), a.out, eng=not a.no_eng,
                  strict_names=not a.names_optional)
    except ValueError as e:
        raise SystemExit(f'judged.json: {e}')
    from collections import Counter
    c = Counter(f['state'] for f in d['features'])
    avg = round(sum(f['score'] for f in d['features']) / len(d['features'])) if d['features'] else 0
    bad = sum(f['nm']['s'] == 'fail' for f in d['features'])
    print(f"{len(d['features'])} features: {c['Ready']} ready, {c['Not ready']} not ready, average {avg}, {bad} names to fix{' (not required for Ready)' if a.names_optional else ''}. Wrote {a.out}")
