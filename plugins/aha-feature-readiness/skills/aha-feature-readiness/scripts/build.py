"""Score judged features and build the readiness page.

Usage:
  python3 build.py --features judged.json --meta meta.json --host https://bmc.aha.io \
      --prefixes CTM,CONTM --out readiness.html [--no-eng] [--names-optional] [--size-optional]
      [--goals goals.json]

judged.json: a list of feature records in the shape score() documents below. Fields in
DEFAULTS may be left out. With --no-eng, intake, d, and blockers are not needed and the
page leaves out the engineering review preview. With --names-optional, a failing name is left out of
the score and does not block Ready. With --size-optional, a missing Engineering size is a
to-do but does not block Ready. value_raise (the one action that would raise the calculated Value a
level) becomes a Value to-do, and blocker_ids (the logged blockers linked to the feature) feed the
printed summary. Neither changes the score or Ready.
meta.json: {"title", "eyebrow", "report_url", "pulled", "source", "records"}, where "records" maps
each fetched reference (feature, requirement, initiative, master feature, goal) to its name.
Feature names are checked with names.py (beside this script) and scored all or nothing.
goals.json (optional): {"goals": [...], "initiatives": [...]}, judged goals and initiatives in the
shape fill_goal() and fill_ini() check. With it, the page gets a Goals and initiatives tab.
Writes the page (one self-contained HTML file) and data.json beside it.
"""
import datetime, json, html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names  # noqa: E402

# The skill's version, shown on the page. Keep it equal to version in the plugin's plugin.json
# (the Claude app zip holds only the skill folder, so the page cannot read plugin.json).
VERSION = '1.5.1'
W = [14, 16, 14, 12, 16, 14, 10, 4]
# Points per check. The PRD's 40 are 10 per category (Problem, Persona, Evidence, Scope).
POINTS = {'prd': 40, 'ini': 20, 'value': 15, 'name': 10, 'pa': 8, 'mf': 7}
# With strict Engineering size, Value's 15 points are split evenly between Value and Engineering size.
STRICT_SIZE_POINTS = {'value': 7.5, 'size': 7.5}
BASICS = ['problem', 'customer value', 'persona', 'success metrics', 'scope',
          'numbered requirements', 'acceptance criteria', 'dependencies', 'risks']
DIMS = ['Scope & completeness', 'Risk', 'Testability', 'Coverage', 'Acceptance criteria',
        'Release readiness', 'Regression & detection', 'Automation readiness']
PATH = {'S': 'initiatives', 'E': 'epics', 'G': 'strategic_imperatives', 'R': 'releases', 'I': 'ideas/ideas', None: 'features'}
TYPE = {'S': 'initiative', 'E': 'master feature', 'G': 'goal', 'R': 'release', 'I': 'idea', None: 'feature'}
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
            'value_na': False, 'size': None, 'size_na': False, 'pa': False, 'pa_na': False, 'feature_goals': False, 'fb': {}, 'blockers': [],
            'group': '', 'name_new': '', 'name_mismatch': '', 'value_calc': None, 'value_note': '',
            'value_raise': '', 'blocker_ids': []}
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
    if not isinstance(f['blocker_ids'], list):
        raise ValueError(f"feature {f['id']} has blocker_ids {f['blocker_ids']!r}; use a list of references")
    # The Value check rates the feature against its open goal's metric, so it is skipped without one.
    if f['goal_s'] == 'fail' or f['value_na']:
        f['value_calc'] = None
    if f['value_calc'] is not None:
        if str(f['value_calc']).strip() not in ('1', '2', '3', '4', '5'):
            raise ValueError(f"feature {f['id']} has value_calc {f['value_calc']!r}; use 1 to 5")
        f['value_calc'] = int(str(f['value_calc']).strip())
        if str(f['value'] or '').strip() != str(f['value_calc']) and not f['value_note']:
            raise ValueError(f"feature {f['id']} is missing value_note (its value_calc is {f['value_calc']} "
                             f"and its Value is {f['value'] or 'empty'})")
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
    return re.compile(rf'\b((?:{p})-(?:([SEGRI])-)?\d+)(-\d+)?\b')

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

def score(f, host, eng=True, strict_names=True, strict_size=True):
    # f: id, name, pm (full name), status, kind, internal (bool), mistyped (reason or ''),
    # area, ini_id, ini_name, ini_s ('pass'|'fail'), ini_note, goal_id, goal_name,
    # goal_s ('pass'|'fail'), goal_note, mf_s ('pass'|'fail'|'na'), mf_note,
    # value (str or None), value_na (bool), value_calc (1-5 from the Value matrix, or None to skip the check),
    # value_note (the reason, required when value_calc differs from value),
    # value_raise (the one action that would raise value_calc a level, or ''; a Value to-do, never scored),
    # blocker_ids (references of the logged blockers linked to the feature, or []),
    # size (Engineering size as text, or None), size_na (bool),
    # pa (bool), pa_na (bool), feature_goals (bool),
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
    pts = STRICT_SIZE_POINTS if strict_size else {'value': POINTS['value'], 'size': 0}
    if not f['value_na']:
        avail += pts['value']; earned += pts['value'] if f['value'] else 0
    if not f['size_na']:
        avail += pts['size']; earned += pts['size'] if f['size'] else 0
    if not f['pa_na']:
        avail += POINTS['pa']; earned += POINTS['pa'] if f['pa'] else 0
    if strict_names:
        avail += POINTS['name']; earned += POINTS['name'] if f['name_s'] == 'pass' else 0
    ini_ok = f['ini_s'] == 'pass' and f['goal_s'] == 'pass'
    avail += POINTS['ini']; earned += POINTS['ini'] if ini_ok else 0
    avail += POINTS['mf']; earned += POINTS['mf'] if f['mf_s'] in ('pass', 'na') else 0
    s = round(100 * earned / avail) if avail else 0
    size_ok = bool(f['size']) or f['size_na']
    basics = (f['prd']['Problem'] >= 1 and (f['value'] or f['value_na']) and (f['pa'] or f['pa_na'])
              and (f['name_s'] == 'pass' or not strict_names) and (size_ok or not strict_size))
    # With strict_names off, the name is left out of the score and does not block Ready. With strict_size on,
    # Value and Engineering size earn 7.5 points each and a missing size blocks Ready; with it off, Value earns 15,
    # size earns nothing, and a missing size is only a to-do. To-dos that change neither the score nor Ready say so.
    no_effect = ' This does not change the score or Ready.'
    state = 'Ready' if ini_ok and basics else 'Not ready'
    todos = []
    if f['mistyped']: todos.append(['Type', link('Change the type to Feature. ' + f['mistyped'], host)])
    if f['ini_s'] == 'fail': todos.append(['Initiative', link(f['ini_note'], host)])
    if f['goal_s'] == 'fail': todos.append(['Goal', link(f['goal_note'], host)])
    if f['feature_goals']: todos.append(['Goal', 'Clear the goal on the feature. Features link to initiatives, never to goals.'])
    if f['mf_s'] == 'fail': todos.append(['Master feature', link(f['mf_note'], host)])
    # The Value check compares the Value entered with value_calc. A difference is a warning and a to-do,
    # and never changes the score or Ready.
    calc = f['value_calc']
    val_s = '' if calc is None or not f['value'] else 'pass' if str(f['value']).strip() == str(calc) else 'warn'
    supports = f' The matrix supports {calc}: ' + link(f['value_note'], host) if calc is not None else ''
    if not f['value'] and not f['value_na']: todos.append(['Value', 'Enter a Value from 1 to 5.' + supports])
    if val_s == 'warn': todos.append(['Value', f"Value is {html.escape(str(f['value']).strip())}." + supports + no_effect])
    # value_raise is the one action that would raise the calculated Value a level. It is a to-do only.
    if f['value_raise'] and calc is not None: todos.append(['Value', link(f['value_raise'], host) + no_effect])
    if not f['pa'] and not f['pa_na']: todos.append(['Product area', 'Select a product area on the feature.'])
    if not size_ok: todos.append(['Engineering size', 'Ask engineering for a size and enter it in Engineering size.'
                                  + ('' if strict_size else ' Engineering size is optional in this report.' + no_effect)])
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
        'val': f['value'], 'val_calc': calc, 'val_s': val_s,
        'val_note': link(f['value_note'], host) if calc is not None and f['value_note'] else '',
        'val_blockers': [str(b) for b in f['blocker_ids']], 'size': f['size'] or '', 'size_na': bool(f['size_na']), 'pa': bool(f['pa']), 'prd': prd, 'prd_avail': prd_av,
        'mistyped': bool(f['mistyped']), 'cats': cats, 'todos': todos,
        'eng': eng_out, 'nm': name_out,
    }


# Goals and initiatives (the second tab). goals.json: {"as_of": "YYYY-MM-DD", "goals": [...], "initiatives": [...]},
# with the fields in fill_goal() and fill_ini(). Fields in G_DEFAULTS and I_DEFAULTS may be left out. Only standard
# Aha! fields are checked. time_frame is read to tell a closed goal, but never scored or shown.
G_REQUIRED = ['id', 'name', 'open']
G_OPEN_REQUIRED = ['m']
G_DEFAULTS = {'desc': '', 'metric': '', 'metric_status': '', 'time_frame': '', 'created_at': '', 'inis': [],
              'direct_features': 0, 'metric_note': '', 'merge_note': '', 'notes': [], 'name_new': ''}
I_REQUIRED = ['id', 'name', 'goals', 'outcome', 'measure']
I_DEFAULTS = {'owner': '', 'status': '', 'active': True, 'desc': '', 'created_by': '', 'created_at': '',
              'total': 0, 'notes': [], 'name_new': ''}
METRIC = [('one', 'One measure'), ('target', 'Target'), ('base', 'Baseline or plan'), ('period', 'Period'),
          ('outcome', 'Measures an outcome')]
# An initiative with no linked features in any release, created more than this many days before the pull,
# gets a "No linked features" warning. Never scored.
NO_FEATURES_DAYS = 45
TEAMS = ['SaaS', 'Self-Hosted', 'Product experience', 'Jett (AI)', 'No team prefix']


class GoalsError(ValueError):
    """A goals.json record is missing a field or refers to a record that is not in the file."""


def _name(r, kind, team=''):
    """Fill name_s and name_issues from the script rules, as fill() does for features."""
    flags = names.check_goal(r['name'], kind, team)
    r.setdefault('name_s', 'fail' if flags else 'pass')
    r.setdefault('name_issues', flags if r['name_s'] == 'fail' else [])
    if r['name_s'] == 'fail' and r['name_new']:
        bad = names.check_goal(r['name_new'], kind, team)
        if bad:
            raise GoalsError(f"{kind} {r['id']} has a name_new that fails {bad[0][0]}: {bad[0][1]}")

def fill_goal(g):
    missing = [k for k in G_REQUIRED + (G_OPEN_REQUIRED if g.get('open') else []) if k not in g]
    if missing:
        raise GoalsError(f"goal {g.get('id', '?')} is missing {', '.join(missing)}")
    g = {**G_DEFAULTS, **g}
    if g['open']:
        bad = [k for k, _ in METRIC if k not in g['m']]
        if bad:
            raise GoalsError(f"goal {g['id']} is missing m.{', m.'.join(bad)}")
        _name(g, 'goal')
    return g

def fill_ini(i):
    missing = [k for k in I_REQUIRED if k not in i]
    if missing:
        raise GoalsError(f"initiative {i.get('id', '?')} is missing {', '.join(missing)}")
    return {**I_DEFAULTS, **i}

LBL = re.compile(r"^\s*(?:\*\*)?([A-Z][A-Za-z ,'/-]{1,40}?)(?::\*\*|\*\*:|:)\s*(.*)$")

def desc_rows(text, host, max_plain=600):
    """Split a description into [[label, html], ...]: "**Label:** value" paragraphs and plain
    "Label: value" lines become labeled rows, other lines join the row above. A description with
    no labels is one unlabeled row, cut at max_plain characters."""
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', (text or '').replace('\r', ''))
    t = re.sub(r'^#+\s*', '', t, flags=re.M).replace('\\-', '-')
    rows, cur = [], None
    for line in t.split('\n'):
        m = LBL.match(line)
        if m and len(m.group(1).split()) <= 6:
            cur = [m.group(1).strip(), m.group(2)]; rows.append(cur)
        elif line.strip():
            if cur is not None:
                cur[1] += (' ' if cur[1] else '') + line.strip()
            else:
                cur = [None, line.strip()]; rows.append(cur)
        elif cur is not None and cur[0] is None:
            cur = None
    clean = lambda v: link(v.replace('**', '').strip(), host, typed=False, named=False)
    if not any(r[0] for r in rows):
        flat = ' '.join(r[1] for r in rows).replace('**', '').strip()
        return [[None, clean(flat[:max_plain] + ('…' if len(flat) > max_plain else ''))]] if flat else []
    return [[k, clean(v)] for k, v in rows]

def _sec(checks):
    v = list(checks.values())
    return 'pass' if all(v) else 'fail' if not any(v) else 'part'

def _nm(r, host):
    return {'s': r['name_s'], 'new': r['name_new'], 'issues': [[l, link(t, host)] for l, t in r['name_issues']]}

def _ids(refs):
    return ' and '.join(refs) if len(refs) < 3 else ', '.join(refs[:-1]) + ', and ' + refs[-1]

def build_goals(data, features, host):
    as_of = datetime.date.fromisoformat(data.get('as_of') or datetime.date.today().isoformat())
    """Score goals and initiatives, mark what the report reaches, and group initiatives that hold
    report features but sit under no open goal. Returns the page's "gi" section."""
    goals = {g['id']: g for g in map(fill_goal, data.get('goals', []))}
    inis = {i['id']: i for i in map(fill_ini, data.get('initiatives', []))}
    for g in goals.values():
        RECORDS.setdefault(g['id'], names.clean(g['name']))
        for iid in g['inis'] if g['open'] else []:
            if iid not in inis:
                raise GoalsError(f"goal {g['id']} lists initiative {iid}, which is not in initiatives")
    for i in inis.values():
        RECORDS.setdefault(i['id'], names.clean(i['name']))
        for gid in i['goals']:
            if gid not in goals:
                raise GoalsError(f"initiative {i['id']} links to goal {gid}, which is not in goals")
    feats = {}
    for f in features:
        if f.get('ini_id'):
            feats.setdefault(f['ini_id'], []).append(f['id'])
    no_ini = sum(1 for f in features if not f.get('ini_id'))
    team = lambda g: team_of_goal(g['name'])

    def ini_out(i):
        gs = [goals[x] for x in i['goals']]
        opens = [g for g in gs if g['open']]
        t = team(opens[0]) if opens else (team(gs[0]) if gs else 'No team prefix')
        _name(i, 'initiative', t if t != 'No team prefix' else '')
        mine = feats.get(i['id'], [])
        ch = {'name': i['name_s'] == 'pass', 'owner': bool(i['owner']), 'desc': bool(i['desc'].strip()),
              'status': bool(i['status']), 'onegoal': len(gs) == 1, 'goalopen': bool(opens), 'active': bool(i['active'])}
        made = datetime.date.fromisoformat(i['created_at'][:10]) if i['created_at'] else as_of
        rc = {'outcome': bool(i['outcome']), 'measure': bool(i['measure']),
              'linked': i['total'] > 0 or (as_of - made).days <= NO_FEATURES_DAYS}
        fields = {k: ch[k] for k in ('owner', 'desc', 'status')}
        struct = {k: ch[k] for k in ('onegoal', 'goalopen', 'active')}
        score = round(40 * sum(fields.values()) / 3 + 40 * sum(struct.values()) / 3 + (20 if ch['name'] else 0))
        todos, recs = [], []
        if not ch['owner']: todos.append(['Fields', 'Assign an owner; the initiative has none.'])
        if not ch['desc']: todos.append(['Fields', 'Write a description; it is empty.'])
        if not ch['status']: todos.append(['Fields', 'Set a status.'])
        if not (rc['outcome'] and rc['measure']):
            miss = [x for x, ok in (('an Outcome line', rc['outcome']), ('a "How we know it worked" line', rc['measure'])) if not ok]
            recs.append(['Fields', f"Add {' and '.join(miss)} to the description."])
        if not rc['linked']:
            recs.append(['Features', f"No features link to this initiative in any release, and it was created more than {NO_FEATURES_DAYS} days ago. Link the features that deliver it, or close it."])
        if not gs:
            todos.append(['Structure', 'Link the initiative to one open goal.'])
        elif not opens:
            what = f"Move its {len(mine)} report feature{'s' if len(mine) != 1 else ''} to an initiative under an open goal." if mine else 'Link it to an open goal or close it.'
            lead = f"Goal {gs[0]['id']}, its only goal, is closed." if len(gs) == 1 else f"All its goals are closed: {_ids(['goal ' + g['id'] for g in gs])}."
            todos.append(['Structure', f"{lead} {what}"])
        elif len(gs) > 1:
            todos.append(['Structure', f"Link the initiative to one goal; it links to {_ids(['goal ' + g['id'] for g in gs])}."])
        if not ch['active']: todos.append(['Structure', f"The initiative is {i['status'] or 'closed'} but still sits under an open goal; reopen it or move it off the goal."])
        todos += i['notes']
        return {'id': i['id'], 'name': i['name'], 'team': t, 'goals': [[g['id'], g['name'], g['open']] for g in gs],
                'owner': i['owner'], 'status': i['status'], 'desc': desc_rows(i['desc'], host),
                'by': i['created_by'], 'at': i['created_at'][:10], 'total': i['total'], 'feats': mine,
                'score': score, 'state': 'Ready' if all(ch.values()) else 'Not ready', 'ch': ch, 'rc': rc,
                'warn': not rc['linked'],
                'sec': {'Name': 'pass' if ch['name'] else 'fail', 'Fields': _sec(fields), 'Structure': _sec(struct)},
                'todos': [[l, link(t, host)] for l, t in todos], 'recs': [[l, link(t, host)] for l, t in recs],
                'nm': _nm(i, host)}

    out_i = {iid: ini_out(i) for iid, i in inis.items()}
    open_goals = [g for g in goals.values() if g['open']]
    under = {iid for g in open_goals for iid in g['inis']}
    g_out = []
    for g in open_goals:
        kids = [out_i[x] for x in g['inis']]
        ch = {'name': g['name_s'] == 'pass', 'desc': bool(g['desc'].strip()), 'metric': bool(g['metric'].strip()),
              'mstatus': bool(g['metric_status']), **{k: bool(g['m'][k]) for k, _ in METRIC},
              'inis': any(inis[x]['active'] for x in g['inis']), 'nofeat': not g['direct_features']}
        metric = {k: ch[k] for k, _ in METRIC}
        fields = {k: ch[k] for k in ('desc', 'metric', 'mstatus')}
        struct = {k: ch[k] for k in ('inis', 'nofeat')}
        score = round(8 * sum(metric.values()) + 25 * sum(fields.values()) / 3 + 10 * sum(struct.values())
                      + (15 if ch['name'] else 0))
        todos = []
        if not ch['desc']: todos.append(['Fields', 'Write a description of the outcome; it is empty.'])
        if not ch['metric']: todos.append(['Fields', 'Add a success metric.'])
        if not ch['mstatus']: todos.append(['Fields', 'Set the success metric status.'])
        if not all(metric.values()):
            if not g['metric_note']:
                raise GoalsError(f"goal {g['id']} is missing metric_note (its metric misses a check)")
            todos.append(['Metric', g['metric_note']])
        if not ch['inis']:
            todos.append(['Structure', g['merge_note'] or 'Add an initiative under this goal, or close it; nothing can roll up to it.'])
        if not ch['nofeat']:
            n = g['direct_features']
            todos.append(['Structure', f"Clear the {n} feature{'s' if n != 1 else ''} linked straight to this goal. Features link to initiatives, never to goals."])
        todos += g['notes']
        rep = sum(len(k['feats']) for k in kids)
        g_out.append({'id': g['id'], 'name': g['name'], 'team': team(g), 'metric': g['metric'],
                      'metric_status': g['metric_status'], 'at': g['created_at'][:10],
                      'desc': desc_rows(g['desc'], host), 'inis': g['inis'], 'in_report': rep > 0, 'feats': rep,
                      'direct': g['direct_features'], 'score': score,
                      'state': 'Ready' if all(ch.values()) else 'Not ready', 'ch': ch,
                      'sec': {'Name': 'pass' if ch['name'] else 'fail', 'Fields': _sec(fields),
                              'Metric': _sec(metric), 'Structure': _sec(struct)},
                      'todos': [[l, link(t, host)] for l, t in todos], 'nm': _nm(g, host)})
    main = [out_i[x] for x in out_i if x in under]
    outside = [out_i[x] for x in out_i if x not in under and out_i[x]['feats']]
    return {'teams': TEAMS, 'goals': g_out, 'inis': main, 'outside': outside, 'no_initiative': no_ini,
            'total_feats': len(features)}

def team_of_goal(name):
    return names.team_of(name)[1] or 'No team prefix'


def build(features, meta, host, out, eng=True, strict_names=True, goals=None, strict_size=True):
    global RECORDS
    RECORDS = {k: names.clean(v) for k, v in (meta.get('records') or {}).items() if v and names.clean(v)}
    meta = {k: v for k, v in meta.items() if k != 'records'}
    scored = [score(f, host, eng, strict_names, strict_size) for f in features]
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
    data = {'meta': meta, 'version': VERSION, 'host': host, 'pms': pms, 'eng': eng, 'strict_names': strict_names,
            'strict_size': strict_size, 'features': scored}
    if goals is not None:
        data['gi'] = build_goals(goals, features, host)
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
                    help='a failing name is left out of the score and does not block Ready')
    ap.add_argument('--size-optional', action='store_true',
                    help='a missing Engineering size is a to-do but does not block Ready')
    ap.add_argument('--goals', help='goals.json: judged goals and initiatives for the Goals and initiatives tab')
    a = ap.parse_args()
    PREFIXES = set(p.strip() for p in a.prefixes.split(',') if p.strip())
    try:
        d = build(json.load(open(a.features)), json.load(open(a.meta)), a.host.rstrip('/'), a.out, eng=not a.no_eng,
                  strict_names=not a.names_optional, goals=json.load(open(a.goals)) if a.goals else None,
                  strict_size=not a.size_optional)
    except GoalsError as e:
        raise SystemExit(f'goals.json: {e}')
    except ValueError as e:
        raise SystemExit(f'judged.json: {e}')
    from collections import Counter
    c = Counter(f['state'] for f in d['features'])
    avg = round(sum(f['score'] for f in d['features']) / len(d['features'])) if d['features'] else 0
    bad = sum(f['nm']['s'] == 'fail' for f in d['features'])
    nosize = sum(not f['size'] and not f['size_na'] for f in d['features'])
    valdiff = sum(f['val_s'] == 'warn' for f in d['features'])
    print(f"{len(d['features'])} features: {c['Ready']} ready, {c['Not ready']} not ready, average {avg}, {bad} names to fix{' (not scored or required for Ready)' if a.names_optional else ''}, "
          f"{nosize} without an Engineering size{' (not scored or required for Ready)' if a.size_optional else ''}, "
          f"{valdiff} with a Value that differs from the matrix. Wrote {a.out}")
    calcs = [f for f in d['features'] if f['val_calc']]
    if calcs:
        levels = ', '.join(f"{sum(f['val_calc'] == n for f in calcs)} at {n}" for n in (5, 4, 3, 2, 1))
        bare = [f['id'] for f in calcs if f['val_calc'] >= 4 and not f['val_blockers']]
        print(f"Calculated Value: {levels}. At 4 or 5 with no logged blocker: {', '.join(bare) or 'none'}.")
    if 'gi' in d:
        gi = d['gi']
        print(f"{sum(g['state'] == 'Ready' for g in gi['goals'])} of {len(gi['goals'])} open goals ready, "
              f"{sum(i['state'] == 'Ready' for i in gi['inis'])} of {len(gi['inis'])} initiatives ready, "
              f"{sum(g['in_report'] for g in gi['goals'])} goals in the report, {len(gi['outside'])} "
              f"initiative{'s' if len(gi['outside']) != 1 else ''} outside open goals, {gi['no_initiative']} "
              f"report feature{'s' if gi['no_initiative'] != 1 else ''} with no initiative.")
