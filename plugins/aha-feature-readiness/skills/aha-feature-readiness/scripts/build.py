"""Score judged features and build the readiness page.

Usage:
  python3 build.py --features judged.json --meta meta.json --host https://bmc.aha.io \
      --prefixes CTM,CONTM --out readiness.html [--no-eng] [--prepared prepared/mechanical.json]

judged.json: a list of feature records in the shape score() documents below. Fields in
DEFAULTS may be left out. With --no-eng, intake, d, and blockers are not needed and the
page leaves out the engineering review preview.
With --prepared, judged.json holds only the judgment fields and merge() fills in the rest
from prepare.py's output; a value Claude wrote wins over the prepared one.
meta.json: {"title", "eyebrow", "report_url", "pulled", "source"}.
Writes the page (one self-contained HTML file) and data.json beside it.
"""
import json, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prepare import mf_note

W = [14, 16, 14, 12, 16, 14, 10, 4]
BASICS = ['problem', 'customer value', 'persona', 'success metrics', 'scope',
          'numbered requirements', 'acceptance criteria', 'dependencies', 'risks']
DIMS = ['Scope & completeness', 'Risk', 'Testability', 'Coverage', 'Acceptance criteria',
        'Release readiness', 'Regression & detection', 'Automation readiness']
PATH = {'S': 'initiatives', 'E': 'epics', 'G': 'strategic_imperatives', 'R': 'releases', None: 'features'}
TYPE = {'S': 'initiative', 'E': 'master feature', 'G': 'goal', 'R': 'release', None: 'feature'}
# Set PREFIXES to the reference prefixes of the records you fetched (for example {'CTM', 'CONTM'}),
# so IDs such as ISO-27001 in PRD text are not turned into Aha! links.
PREFIXES = {'CTM', 'CONTM'}  # replaced by --prefixes
REQUIRED = ['id', 'name', 'pm', 'status', 'kind', 'ini_s', 'goal_s', 'prd']
ENG_FIELDS = ['intake', 'd', 'blockers']
# Values used when a field is left out of a judged.json record.
DEFAULTS = {'internal': False, 'mistyped': '', 'area': '', 'ini_id': '', 'ini_name': '', 'ini_note': '',
            'goal_id': '', 'goal_name': '', 'goal_note': '', 'mf_s': 'na', 'mf_note': '', 'value': None,
            'value_na': False, 'pa': False, 'pa_na': False, 'feature_goals': False, 'fb': {}, 'blockers': []}


def fill(f, eng=True):
    """Return the record with defaults filled in, or raise ValueError naming what is missing."""
    need = REQUIRED + (ENG_FIELDS[:2] if eng else [])
    missing = [k for k in need if k not in f]
    if missing:
        raise ValueError(f"feature {f.get('id', '?')} is missing {', '.join(missing)}")
    return {**DEFAULTS, **f}

def ref_re():
    p = '|'.join(sorted(map(re.escape, PREFIXES), key=len, reverse=True))
    return re.compile(rf'\b((?:{p})-(?:([SEGR])-)?\d+)(-\d+)?\b')

def link(text, host, typed=True):
    t = html.escape(str(text))
    def sub(m):
        ref, kind, req = m.group(1), m.group(2), m.group(3)
        if req:
            url, word = f'{host}/requirements/{ref}{req}', 'requirement'
        else:
            url, word = f'{host}/{PATH[kind]}/{ref}', TYPE[kind]
        a = f'<a href="{url}" target="_blank" rel="noopener">{ref}{req or ""}</a>'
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

def score(f, host, eng=True):
    # f: id, name, pm (full name), status, kind, internal (bool), mistyped (reason or ''),
    # area, ini_id, ini_name, ini_s ('pass'|'fail'|'blocked'), ini_note, goal_id, goal_name,
    # goal_s ('pass'|'fail'|'blocked'), goal_note, mf_s ('pass'|'fail'|'na'), mf_note,
    # value (str or None), value_na (bool), pa (bool), pa_na (bool), feature_goals (bool),
    # prd: {Problem, Persona, Evidence, Scope: 0|1|2}, fb: {category: action text},
    # intake: [9 bools], d: [8 ints 0-4], blockers: [[dim index 0-7, text]]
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
        avail += 10; earned += 10 if f['value'] else 0
    if not f['pa_na']:
        avail += 10; earned += 10 if f['pa'] else 0
    ini_ok = f['ini_s'] == 'pass' and f['goal_s'] == 'pass'
    if f['ini_s'] != 'blocked':
        avail += 25; earned += 25 if ini_ok else 0
    if f['mf_s'] != 'blocked':
        avail += 15; earned += 15 if f['mf_s'] in ('pass', 'na') else 0
    s = round(100 * earned / avail) if avail else 0
    basics = f['prd']['Problem'] >= 1 and (f['value'] or f['value_na']) and (f['pa'] or f['pa_na'])
    state = 'Ready' if ini_ok and basics else 'Waiting' if f['ini_s'] == 'blocked' and basics else 'Not ready'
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
        'ini': ini_html, 'ini_s': 'blocked' if f['ini_s'] == 'blocked' else ('pass' if f['ini_s'] == 'pass' else 'fail'),
        'goal': goal_html, 'goal_s': f['goal_s'],
        'mf_s': 'pass' if f['mf_s'] == 'na' else f['mf_s'],
        'val': f['value'], 'pa': bool(f['pa']), 'prd': prd, 'prd_avail': prd_av,
        'mistyped': bool(f['mistyped']), 'cats': cats, 'todos': todos,
        'waits': [link(f['ini_note'], host)] if f['ini_s'] == 'blocked' else [],
        'eng': eng_out,
    }


def merge(prepared, judged):
    """Combine prepare.py's records with Claude's judgment records, in judged.json order.

    Claude's values win. mf_target (the initiative a mismatched master feature should move
    under) rewrites the default mf_note, and a blocked initiative blocks the goal check
    unless Claude set goal_s itself.
    """
    ids = [j.get('id') for j in judged]
    missing = [i for i in prepared if i not in ids]
    extra = [i for i in ids if i not in prepared]
    if missing or extra:
        raise ValueError('judged.json and the prepared records do not match: '
                         + '; '.join(p for p in [missing and 'not judged: ' + ', '.join(missing),
                                                 extra and 'not prepared: ' + ', '.join(map(str, extra))] if p))
    out = []
    for j in judged:
        m = dict(prepared[j['id']])
        if j.get('mf_target') and m['mf_s'] == 'fail':
            m['mf_note'] = mf_note(m['mf_id'], m['mf_ini'], j['mf_target'])
        if j.get('ini_s') == 'blocked' and 'goal_s' not in j:
            m['goal_s'] = 'blocked'
        m.update({k: v for k, v in j.items() if k != 'mf_target'})
        for k in ('mf_id', 'mf_ini'):
            m.pop(k, None)
        out.append(m)
    return out


def build(features, meta, host, out, eng=True):
    import os
    scored = [score(f, host, eng) for f in features]
    firsts = {}
    for f in features:
        firsts.setdefault(f['pm'].split()[0], set()).add(f['pm'])
    pms, fix = {}, {}
    for first, names in firsts.items():
        if len(names) == 1:
            pms[first] = next(iter(names))
        else:
            for n in names:
                key = n.split()[0] + ' ' + n.split()[-1][0] + '.'
                pms[key] = n; fix[n] = key
    for f, s in zip(features, scored):
        if f['pm'] in fix:
            s['pm'] = fix[f['pm']]
    data = {'meta': meta, 'pms': pms, 'eng': eng, 'features': scored}
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
    def read(name):
        with open(os.path.join(here, name), encoding='utf-8') as fh:
            return fh.read()
    page, css, js = read('page.html'), read('app.css'), read('app.js')
    blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    page = (page.replace('__TITLE__', html.escape(meta.get('title', 'Feature readiness')))
                .replace('__CSS__', css).replace('__JS__', js).replace('__DATA__', blob))
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(page)
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), 'data.json'), 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=1)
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
    ap.add_argument('--prepared', help="prepare.py's mechanical.json, merged under judged.json")
    a = ap.parse_args()
    PREFIXES = set(p.strip() for p in a.prefixes.split(',') if p.strip())
    try:
        feats = json.load(open(a.features, encoding='utf-8'))
        if a.prepared:
            feats = merge(json.load(open(a.prepared, encoding='utf-8')), feats)
        d = build(feats, json.load(open(a.meta, encoding='utf-8')), a.host.rstrip('/'), a.out, eng=not a.no_eng)
    except ValueError as e:
        raise SystemExit(f'judged.json: {e}')
    from collections import Counter
    c = Counter(f['state'] for f in d['features'])
    avg = round(sum(f['score'] for f in d['features']) / len(d['features'])) if d['features'] else 0
    print(f"{len(d['features'])} features: {c['Ready']} ready, {c['Not ready']} not ready, {c['Waiting']} waiting, average {avg}. Wrote {a.out}")
