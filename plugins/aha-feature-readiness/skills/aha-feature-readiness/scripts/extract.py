"""Pull the fields the readiness check needs out of Aha! read_records results.

Usage:
  python3 extract.py --out extracted FILE [FILE ...]

Each FILE is one read_records result: a file Aha! saved because the result was too large,
or a normal JSON result written to disk. Features, initiatives, master features (epics),
and goals can be mixed in any order; each record is sorted by its type.

Writes features.json, initiatives.json, master_features.json, and goals.json to --out,
one compact list per type, sorted by reference number. Stops with the record ID if an
expected field is missing. Records it does not handle, and IDs Aha! reported as not
found, are listed on stderr and in skipped.json, never dropped silently.
"""
import argparse
import json
import os
import re
import sys

TYPES = {'feature': 'features', 'initiative': 'initiatives', 'epic': 'master_features',
         'master_feature': 'master_features', 'strategic_imperative': 'goals', 'goal': 'goals'}


class ExtractError(Exception):
    pass


def need(rec, key, rid):
    """Return rec[key]; the key must exist (its value may be null)."""
    if not isinstance(rec, dict) or key not in rec:
        raise ExtractError(f'{rid}: missing field {key!r}')
    return rec[key]


def ref_from(obj, rid, what):
    """Reference number (ABC-G-1) of an associated record, from its id or url."""
    if obj is None:
        return ''
    rid2 = obj.get('id') or ''
    if re.match(r'^[A-Z][A-Z0-9]*-', str(rid2)):
        return rid2
    url = obj.get('url') or ''
    if url:
        return url.rstrip('/').rsplit('/', 1)[1]
    raise ExtractError(f'{rid}: {what} has no reference number')


def assoc_records(value, rid, what):
    """Records of an association that may be a list or {records, total_count, retrieved_count}."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    recs = need(value, 'records', rid)
    total, got = value.get('total_count'), value.get('retrieved_count')
    if total is not None and got is not None and total != got:
        raise ExtractError(f'{rid}: {what} has {total} records but only {got} were returned')
    return recs


def status_category(rec, rid):
    ws = need(rec, 'workflow_status', rid)
    if ws is None:
        raise ExtractError(f'{rid}: workflow_status is empty')
    cat = need(ws, 'workflow_status_category', rid)
    # Some statuses (for example "At risk") come back with a null category.
    return need(ws, 'name', rid), (need(cat, 'name', rid) if cat is not None else '')


def custom_field(rec, name):
    for c in rec.get('custom_fields') or []:
        if c.get('name') == name:
            return c.get('value')
    return None


def feature(rec):
    rid = need(rec, 'id', '?')
    status, cat = status_category(rec, rid)
    kind = need(rec, 'workflow_kind', rid)
    user = need(rec, 'assigned_to_user', rid)
    jira = {i['name']: i['value'] for i in need(rec, 'integration_fields', rid) or []
            if i.get('name') in ('key', 'url')}
    pa_ids = []
    for link in need(rec, 'custom_object_links', rid) or []:
        if link.get('name') == 'Product area':
            pa_ids += link.get('record_ids') or []
    reqs = []
    for r in assoc_records(need(rec, 'requirements', rid), rid, 'requirements'):
        qid = need(r, 'id', rid)
        reqs.append({'id': qid, 'name': need(r, 'name', qid), 'description': need(r, 'description', qid) or ''})
    customers = custom_field(rec, 'Customers') or []
    return {
        'id': rid,
        'name': need(rec, 'name', rid),
        'kind': need(kind, 'name', rid),
        'status': status,
        'status_category': cat,
        'pm': (user or {}).get('name', ''),
        'updated_at': need(rec, 'updated_at', rid),
        # Aha! leaves the initiative and epic objects out when unset; the *_reference_num keys are always there.
        'initiative': need(rec, 'initiative_reference_num', rid) or '',
        'master_feature': need(rec, 'epic_reference_num', rid) or '',
        'goals': sorted(ref_from(g, rid, 'goal') for g in need(rec, 'goals', rid) or []),
        'value': custom_field(rec, 'Value'),
        'product_area_ids': sorted(pa_ids),
        'customers': [c.strip() for c in customers] if isinstance(customers, list) else [str(customers)],
        'jira_key': jira.get('key', ''),
        'jira_url': jira.get('url', ''),
        'description': need(rec, 'description', rid) or '',
        'requirements': reqs,
    }


def initiative(rec):
    rid = need(rec, 'id', '?')
    status, cat = status_category(rec, rid)
    return {'id': rid, 'name': need(rec, 'name', rid), 'description': need(rec, 'description', rid) or '',
            'status': status, 'status_category': cat,
            'goals': sorted(ref_from(g, rid, 'goal') for g in need(rec, 'goals', rid) or [])}


def master_feature(rec):
    """Only the initiative is needed. A detailed read has initiative_reference_num; a standard
    read has an initiative object; a hand-written {record_type, id, initiative_reference_num}
    list works too."""
    rid = need(rec, 'id', '?')
    if 'initiative_reference_num' in rec:
        ini = rec['initiative_reference_num'] or ''
    else:
        ini = ref_from(need(rec, 'initiative', rid), rid, 'initiative')
    return {'id': rid, 'initiative': ini}


def goal(rec):
    rid = ref_from(rec, '?', 'goal')
    ws = rec.get('workflow_status')
    inis = []
    for i in assoc_records(need(rec, 'initiatives', rid), rid, 'initiatives'):
        iid = need(i, 'id', rid)
        status, cat = status_category(i, iid)
        inis.append({'id': iid, 'name': need(i, 'name', iid), 'description': need(i, 'description', iid) or '',
                     'status': status, 'status_category': cat})
    tf = rec.get('time_frame')
    return {'id': rid, 'name': need(rec, 'name', rid),
            'status': ws.get('name') if isinstance(ws, dict) else None,
            'progress': need(rec, 'progress', rid),
            'time_frame': tf.get('name') if isinstance(tf, dict) else None,
            'initiatives': sorted(inis, key=lambda x: natural(x['id']))}


HANDLERS = {'features': feature, 'initiatives': initiative, 'master_features': master_feature, 'goals': goal}


def natural(ref):
    return [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', ref)]


def records_in(doc, path):
    """The list of records in one read_records result."""
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict) and 'result' in doc:
        if doc.get('success') is False:
            raise ExtractError(f'{path}: the Aha! call did not succeed')
        doc = doc['result']
    if isinstance(doc, dict) and 'results' in doc:
        doc = doc['results']
    if isinstance(doc, dict) and 'records' in doc:
        return assoc_records(doc, path, 'listing')
    if isinstance(doc, list):
        return doc
    raise ExtractError(f'{path}: not a read_records result')


def extract(paths):
    out = {k: {} for k in HANDLERS}
    skipped = []
    for path in paths:
        with open(path, encoding='utf-8') as fh:
            doc = json.load(fh)
        for rec in records_in(doc, path):
            if isinstance(rec, str):
                skipped.append({'file': os.path.basename(path), 'reason': rec})
                continue
            kind = TYPES.get(rec.get('record_type'))
            if not kind:
                skipped.append({'file': os.path.basename(path), 'id': str(rec.get('id')),
                                'reason': f"record type {rec.get('record_type')!r} is not used"})
                continue
            row = HANDLERS[kind](rec)
            prev = out[kind].get(row['id'])
            if prev is not None and prev != row:
                # The same record read twice: keep the richer copy, deterministically.
                row = max(prev, row, key=lambda r: (len(json.dumps(r, sort_keys=True)), json.dumps(r, sort_keys=True)))
            out[kind][row['id']] = row
    return {k: [v[i] for i in sorted(v, key=natural)] for k, v in out.items()}, skipped


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', required=True)
    ap.add_argument('files', nargs='+')
    a = ap.parse_args(argv)
    try:
        data, skipped = extract(a.files)
    except ExtractError as e:
        raise SystemExit(f'extract.py: {e}')
    os.makedirs(a.out, exist_ok=True)
    for kind, rows in data.items():
        dump(rows, os.path.join(a.out, kind + '.json'))
    dump(skipped, os.path.join(a.out, 'skipped.json'))
    print(', '.join(f'{len(rows)} {kind.replace("_", " ")}' for kind, rows in data.items()) + f'. Wrote {a.out}/')
    for s in skipped:
        print(f"Skipped in {s['file']}: {s.get('id', '')} {s['reason']}".replace('  ', ' '), file=sys.stderr)


if __name__ == '__main__':
    main()
