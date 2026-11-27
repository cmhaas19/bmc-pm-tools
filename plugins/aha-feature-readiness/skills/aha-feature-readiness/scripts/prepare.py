"""Compute every rule-based judged.json field from extract.py's output and the report rows.

Usage:
  python3 prepare.py --extracted extracted --report report.json --area-column COLUMN_KEY \
      --out prepared [--today YYYY-MM-DD] [--fy-start-month 4]

--report is the get_report_data result saved as JSON, or a slim {"columns": [...], "rows": [...]}
file with the same columns and rows. --area-column is the report column
key that holds the product area name. Writes to --out:
  mechanical.json  one record per feature with id, name, pm, status, kind, area, pa, value,
                   ini_id, ini_name, goal_id, goal_name, goal_s, goal_note, mf_s, mf_note,
                   feature_goals (plus mf_id and mf_ini, which build.py uses for mf_target)
  catalog.json     every initiative under an open goal, with its outcome text
  catalog.md       the same catalog, for reading
  notes.json       goals with no status (counted as open), time frames it could not date,
                   and fields no feature carries
Claude then writes only the judgment fields; build.py --prepared merges the two.
"""
import argparse
import calendar
import datetime as dt
import json
import os
import re

CLOSED_STATUS = {'abandoned', 'achieved'}
DONE_CATEGORY = {'done', 'willnotdo', 'wontdo'}
MF_NOTE = ('Remove master feature {m}, which links to initiative {y}, and pick one under initiative {z} '
           'if one exists, or leave it empty.')
MF_NOTE_NO_TARGET = ('Remove master feature {m}, which links to initiative {y}, and pick one under the right '
                     'initiative if one exists, or leave it empty.')
NO_INITIATIVE = 'No initiative, so the feature does not roll up to a goal.'
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
MONTHS.update({m.lower(): i for i, m in enumerate(calendar.month_name) if m})


class PrepareError(Exception):
    pass


def norm(s):
    return re.sub(r'[^a-z]', '', (s or '').lower())


def natural(ref):
    return [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', ref)]


def mf_note(mf, mf_ini, target):
    y = mf_ini or 'none'
    note = MF_NOTE.format(m=mf, y=y, z=target) if target else MF_NOTE_NO_TARGET.format(m=mf, y=y)
    return note.replace('links to initiative none', 'links to no initiative')


# --- time frames ------------------------------------------------------------------------------

def _year(s):
    y = int(s)
    return y + 2000 if y < 100 else y


def _month_end(year, month):
    year += (month - 1) // 12
    month = (month - 1) % 12 + 1
    return dt.date(year, month, calendar.monthrange(year, month)[1])


def period_end(name, fy_start_month):
    """Last day of a dated time frame, or None if the name is not a period this script can date.

    Understands years (2026, CY2026), fiscal years (FY26, FY2026), quarters and halves of
    either (Q1 2026, Q3 FY27, H2 FY26), and months (Mar 2026, March 2026). A fiscal year is
    named by the calendar year it ends in; with fy_start_month 4, FY27 runs April 2026 to
    March 2027.
    """
    s = re.sub(r'\s+', ' ', name.strip()).upper()
    m = re.fullmatch(r'(?:CY ?)?(\d{4})', s)
    if m:
        return dt.date(int(m[1]), 12, 31)
    m = re.fullmatch(r'FY ?(\d{2}|\d{4})', s)
    if m:
        return _fy_part_end(_year(m[1]), fy_start_month, 12, 1)
    m = re.fullmatch(r'([QH])([1-4]) ?(?:(FY) ?(\d{2}|\d{4})|(?:CY ?)?(\d{4}))', s)
    if m:
        size = 3 if m[1] == 'Q' else 6
        part = int(m[2])
        if part * size > 12:
            return None
        if m[3]:
            return _fy_part_end(_year(m[4]), fy_start_month, size, part)
        return _month_end(int(m[5]), size * part)
    m = re.fullmatch(r'([A-Z]+) (\d{4})', s)
    if m and m[1].lower() in MONTHS:
        return _month_end(int(m[2]), MONTHS[m[1].lower()])
    return None


def _fy_part_end(fy, start_month, size, part):
    first_year = fy - 1 if start_month > 1 else fy
    return _month_end(first_year, start_month - 1 + size * part)


def goal_closed_reasons(goal, today, fy_start_month, unrecognized):
    reasons = []
    if goal['status'] and goal['status'].strip().lower() in CLOSED_STATUS:
        reasons.append(f"status {goal['status'].strip()}")
    if goal['progress'] is not None and float(goal['progress']) >= 100:
        reasons.append('progress 100')
    tf = (goal['time_frame'] or '').strip()
    if tf.lower() == 'deprecated':
        reasons.append('time frame Deprecated')
    elif tf:
        end = period_end(tf, fy_start_month)
        if end is not None and end < today:
            reasons.append(f'time frame {tf} has ended')
        elif end is None and re.search(r'\d', tf):
            unrecognized.add((goal['id'], tf))
    return reasons


def join(items):
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + (',' if len(items) > 2 else '') + ' and ' + items[-1]


# --- report -----------------------------------------------------------------------------------

def report_rows(report, area_column):
    doc = report.get('result', report)
    if 'report_configuration' in doc:
        cols, data = doc['report_configuration']['columns'], doc['report_data']['rows']
    elif 'columns' in doc and 'rows' in doc:
        cols, data = doc['columns'], doc['rows']  # a slim {"columns", "rows"} file
    else:
        raise PrepareError('--report is neither a get_report_data result nor a {"columns", "rows"} file')
    if area_column not in cols:
        raise PrepareError(f'--area-column {area_column} is not a report column. Columns: {", ".join(cols)}')
    idx = {c: i for i, c in enumerate(cols)}
    if 'features_reference_num' not in idx:
        raise PrepareError('the report has no features_reference_num column')
    rows = {}
    for r in data:
        get = lambda c: (r[idx[c]] if c in idx else None)
        rows.setdefault(get('features_reference_num'), []).append(
            {'area': get(area_column), 'ini_name': get('initiatives_name'), 'goal_name': get('strategic_imperatives_name')})
    return rows


def first(rows, key):
    for r in rows:
        if r.get(key) not in (None, ''):
            return str(r[key]).strip()
    return ''


# --- prepare ----------------------------------------------------------------------------------

def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def prepare(extracted, report, area_column, today, fy_start_month=4):
    feats = load(os.path.join(extracted, 'features.json'))
    inis = {i['id']: i for i in load(os.path.join(extracted, 'initiatives.json'))}
    mfs = {m['id']: m for m in load(os.path.join(extracted, 'master_features.json'))}
    goals = {g['id']: g for g in load(os.path.join(extracted, 'goals.json'))}
    rows = report_rows(report, area_column)

    missing = sorted(set(rows) - {f['id'] for f in feats}, key=natural)
    if missing:
        raise PrepareError(f'features in the report but not read from Aha!: {", ".join(missing)}')

    # Name every record still to read in one message, so they can be fetched in one round.
    need_ini = {f['initiative'] for f in feats if f['initiative'] and f['initiative'] not in inis}
    need_mf = {f['master_feature'] for f in feats if f['master_feature'] and f['master_feature'] not in mfs}
    need_goal = {g for f in feats if f['initiative'] in inis for g in inis[f['initiative']]['goals'] if g not in goals}
    if need_ini or need_mf or need_goal:
        parts = [f'{label}: {", ".join(sorted(refs, key=natural))}' for label, refs in
                 (('initiatives', need_ini), ('master features', need_mf), ('goals', need_goal)) if refs]
        raise PrepareError('read these from Aha! by ID, then run extract.py and prepare.py again. ' + '; '.join(parts))

    unrecognized = set()
    closed = {gid: goal_closed_reasons(g, today, fy_start_month, unrecognized) for gid, g in goals.items()}
    used_goals = set()
    out = {}
    for f in feats:
        fid = f['id']
        r = rows.get(fid, [])
        m = {'id': fid, 'name': f['name'].strip(), 'pm': f['pm'], 'status': f['status'], 'kind': f['kind'],
             'area': first(r, 'area'), 'pa': bool(f['product_area_ids']),
             'value': str(f['value']).strip() if str(f['value']).strip() in {'1', '2', '3', '4', '5'} else None,
             'feature_goals': bool(f['goals'])}
        ini_id = f['initiative']
        m['ini_id'] = ini_id
        m['ini_name'] = ''
        if not ini_id:
            m.update(goal_id='', goal_name='', goal_s='fail', goal_note=NO_INITIATIVE)
        else:
            if ini_id not in inis:
                raise PrepareError(f'{fid}: initiative {ini_id} was not read from Aha!')
            ini = inis[ini_id]
            m['ini_name'] = first(r, 'ini_name') or ini['name'].strip()
            for gid in ini['goals']:
                if gid not in goals:
                    raise PrepareError(f'{fid}: goal {gid} of initiative {ini_id} was not read from Aha!')
                used_goals.add(gid)
            open_goals = [g for g in ini['goals'] if not closed[g]]
            pick = (open_goals or ini['goals'] or [''])[0]
            m['goal_id'] = pick
            m['goal_name'] = goals[pick]['name'].strip() if pick else ''
            if norm(ini['status_category']) in DONE_CATEGORY:
                m.update(goal_s='fail', goal_note=f"Initiative {ini_id} is {ini['status']}, so it does not count.")
            elif open_goals:
                m.update(goal_s='pass', goal_note='')
            elif not ini['goals']:
                m.update(goal_s='fail', goal_note=f'Initiative {ini_id} links to no goal.')
            else:
                parts = [f"goal {g} ({' and '.join(closed[g])})" for g in ini['goals']]
                m.update(goal_s='fail', goal_note=f'Initiative {ini_id} links only to closed goals: {join(parts)}.')
        mf = f['master_feature']
        m['mf_id'] = mf
        if not mf:
            m.update(mf_s='na', mf_note='', mf_ini='')
        else:
            if mf not in mfs:
                raise PrepareError(f'{fid}: master feature {mf} was not read from Aha!')
            m['mf_ini'] = mfs[mf]['initiative']
            if m['mf_ini'] == ini_id:
                m.update(mf_s='pass', mf_note='')
            else:
                m.update(mf_s='fail', mf_note=mf_note(mf, m['mf_ini'], ini_id))
        out[fid] = m

    catalog = []
    for gid in sorted(goals, key=natural):
        if closed[gid]:
            continue
        g = goals[gid]
        catalog.append({'goal_id': gid, 'goal_name': g['name'].strip(), 'initiatives': [
            {'id': i['id'], 'name': i['name'].strip(), 'outcome': i['description'].strip()}
            for i in g['initiatives'] if norm(i['status_category']) not in DONE_CATEGORY]})
    considered = used_goals | {c['goal_id'] for c in catalog}
    notes = {
        'goals_without_status': sorted((g for g in considered if not goals[g]['status'] and not closed[g]), key=natural),
        'unrecognized_time_frames': [{'goal': g, 'time_frame': t} for g, t in sorted(unrecognized)],
        'no_feature_has_value': not any(f['value'] not in (None, '') for f in feats),
        'no_feature_has_product_area': not any(f['product_area_ids'] for f in feats),
        'not_in_report': sorted((f['id'] for f in feats if f['id'] not in rows), key=natural),
    }
    return out, catalog, notes


def catalog_md(catalog):
    lines = ['# Initiatives under open goals', '']
    for c in catalog:
        lines += [f"## Goal {c['goal_id']} {c['goal_name']}", '']
        for i in c['initiatives']:
            lines += [f"### Initiative {i['id']} {i['name']}", '', i['outcome'] or '(no description)', '']
    return '\n'.join(lines).rstrip() + '\n'


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--extracted', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--area-column', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--today', help='YYYY-MM-DD, for deciding which time frames have ended (default: today)')
    ap.add_argument('--fy-start-month', type=int, default=4, help="first month of the fiscal year (BMC's starts in April)")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    try:
        out, catalog, notes = prepare(a.extracted, load(a.report), a.area_column, today, a.fy_start_month)
    except PrepareError as e:
        raise SystemExit(f'prepare.py: {e}')
    os.makedirs(a.out, exist_ok=True)
    dump(out, os.path.join(a.out, 'mechanical.json'))
    dump(catalog, os.path.join(a.out, 'catalog.json'))
    with open(os.path.join(a.out, 'catalog.md'), 'w', encoding='utf-8') as fh:
        fh.write(catalog_md(catalog))
    dump(notes, os.path.join(a.out, 'notes.json'))
    gs = [m['goal_s'] for m in out.values()]
    print(f"{len(out)} features: {gs.count('pass')} roll up to an open goal, {gs.count('fail')} do not. "
          f"{sum(len(c['initiatives']) for c in catalog)} initiatives under {len(catalog)} open goals. Wrote {a.out}/")
    if notes['goals_without_status']:
        print('Goals with no status, counted as open: ' + ', '.join(notes['goals_without_status']))
    for u in notes['unrecognized_time_frames']:
        print(f"Time frame not understood, goal counted as open: goal {u['goal']} ({u['time_frame']})")
    if notes['no_feature_has_value']:
        print('No feature has a Value. If the workspace has no Value field, set value_na in judged.json.')
    if notes['no_feature_has_product_area']:
        print('No feature has a product area. If the workspace has no product area link, set pa_na in judged.json.')
    if notes['not_in_report']:
        print('Read from Aha! but not in the report: ' + ', '.join(notes['not_in_report']))


if __name__ == '__main__':
    main()
