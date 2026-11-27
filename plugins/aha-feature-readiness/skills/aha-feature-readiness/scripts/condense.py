"""Condense each feature's PRD text (description and requirements) without losing content.

Usage:
  python3 condense.py --extracted extracted --out condensed [--hints references/condense-hints.json]

Rules:
- Generic cleanup that does not depend on the template: collapse whitespace, drop markdown
  table separator rows, replace images with [image], and drop empty table cells.
- Boilerplate removal is data-driven: a cleaned line is stripped only when its exact text
  (ignoring case) appears in more than half the features in the run and in at least 3.
  No template label is hard-coded.
- Nothing is truncated. Every other line is kept in full.

Writes to --out:
  condensed.md     every feature's condensed text, for Claude to read in full
  condensed.json   the same text per feature
  stats.json       characters before and after per feature, and whether it is flagged
                   (lost more than 60% of its text, or ends under 300 characters)
  boilerplate.json the lines stripped, with how many features had each
  copies.json      requirements copied across features (same name, or same long opening)
  hints.json       phrase counts from the hints file; hints only, never a score
"Before" counts the raw text with runs of whitespace collapsed, so table padding is not
counted as text that was lost.
"""
import argparse
import json
import os
import re

HINTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'condense-hints.json')
SEPARATOR_CELL = re.compile(r':?-{2,}:?')
PREFIX = 150          # characters of a requirement's opening compared for copies
FLAG_LOSS = 0.6       # flag a feature that loses more than this share of its text
FLAG_SHORT = 300      # or ends under this many characters


def natural(ref):
    return [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', ref)]


def collapse(s):
    return re.sub(r'\s+', ' ', s).strip()


def clean_line(raw):
    """Template-independent cleanup of one line. Returns None when nothing is left."""
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '[image]', raw)
    s = re.sub(r'<img\b[^>]*>', '[image]', s, flags=re.I)
    s = collapse(s)
    if not s:
        return None
    if s.startswith('|'):
        inner = s[1:-1] if s.endswith('|') and len(s) > 1 else s[1:]
        cells = [c for c in (c.strip() for c in re.split(r'(?<!\\)\|', inner)) if c]
        if not cells or all(SEPARATOR_CELL.fullmatch(c) for c in cells):
            return None  # an empty row or a separator row such as | --- | :---: |
        return '| ' + ' | '.join(cells) + ' |'
    return s


def key(line):
    return line.casefold()


def blocks(f):
    """(label, raw text) for the description and each requirement."""
    yield None, f['description']
    for r in f['requirements']:
        yield r, r['description']


def cleaned_lines(text):
    return [c for c in (clean_line(l) for l in (text or '').split('\n')) if c is not None]


def boilerplate(features):
    counts = {}
    for f in features:
        seen = set()
        for _, text in blocks(f):
            seen.update(key(l) for l in cleaned_lines(text))
        for k in seen:
            counts[k] = counts.get(k, 0) + 1
    n = len(features)
    return {k: c for k, c in counts.items() if c > n / 2 and c >= 3}


def condense_feature(f, strip):
    out, before, after = [], 0, 0
    req_text = {}
    for req, text in blocks(f):
        before += sum(len(collapse(l)) for l in (text or '').split('\n') if collapse(l))
        kept = [l for l in cleaned_lines(text) if key(l) not in strip]
        after += sum(len(l) for l in kept)
        if req is None:
            out += ['### Description', ''] + (kept or ['(empty)']) + ['']
        else:
            out += [f"### Requirement {req['id']}: {collapse(req['name'])}", ''] + (kept or ['(empty)']) + ['']
            req_text[req['id']] = ' '.join(kept)
    loss = 1 - after / before if before else 0
    stats = {'before': before, 'after': after, 'flagged': bool(loss > FLAG_LOSS or after < FLAG_SHORT)}
    return out, stats, req_text


def header(f):
    lines = [f"## Feature {f['id']}: {collapse(f['name'])}", '',
             f"Type {f['kind']}. Status {f['status']}. PM {f['pm'] or 'none'}.",
             f"Initiative {f['initiative'] or 'none'}. Master feature {f['master_feature'] or 'none'}."]
    if f['customers']:
        lines.append('Customers field: ' + ', '.join(f['customers']) + '.')
    return lines + ['']


def copies(features, req_texts):
    n = len(features)
    name_feats = {}
    for f in features:
        for r in f['requirements']:
            name_feats.setdefault(key(collapse(r['name'])), set()).add(f['id'])
    template_names = {k for k, s in name_feats.items() if len(s) > n / 2 and len(s) >= 3}
    reqs = [(f['id'], r) for f in features for r in f['requirements']]
    found = []
    for i, (fa, ra) in enumerate(reqs):
        for fb, rb in reqs[i + 1:]:
            if fa == fb:
                continue
            na, nb = key(collapse(ra['name'])), key(collapse(rb['name']))
            ta, tb = key(req_texts[ra['id']]), key(req_texts[rb['id']])
            reasons = []
            if na == nb and na not in template_names:
                reasons.append('same name')
            if len(ta) >= PREFIX and len(tb) >= PREFIX and ta[:PREFIX] == tb[:PREFIX]:
                reasons.append('same opening text')
            if reasons:
                found.append({'a': ra['id'], 'b': rb['id'], 'reason': ' and '.join(reasons)})
    return sorted(found, key=lambda c: (natural(c['a']), natural(c['b'])))


def hints(text, phrases):
    t = text.casefold()
    return {cat: sum(t.count(p.casefold()) for p in ps) for cat, ps in sorted(phrases.items()) if not cat.startswith('_')}


def condense(features, phrases):
    features = sorted(features, key=lambda f: natural(f['id']))
    strip = boilerplate(features)
    md, per, stats, req_texts, hint = ['# Condensed PRDs', ''], {}, {}, {}, {}
    for f in features:
        body, st, rt = condense_feature(f, strip)
        text = '\n'.join(header(f) + body).rstrip() + '\n'
        per[f['id']], stats[f['id']] = text, st
        req_texts.update(rt)
        hint[f['id']] = hints('\n'.join(body), phrases)
        md += [text]
    bp = [{'line': k, 'features': c} for k, c in sorted(strip.items(), key=lambda x: (-x[1], x[0]))]
    return '\n'.join(md), per, stats, bp, copies(features, req_texts), hint


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--extracted', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--hints', default=HINTS)
    a = ap.parse_args(argv)
    with open(os.path.join(a.extracted, 'features.json'), encoding='utf-8') as fh:
        features = json.load(fh)
    with open(a.hints, encoding='utf-8') as fh:
        phrases = json.load(fh)
    md, per, stats, bp, cp, hint = condense(features, phrases)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'condensed.md'), 'w', encoding='utf-8') as fh:
        fh.write(md)
    dump(per, os.path.join(a.out, 'condensed.json'))
    dump(stats, os.path.join(a.out, 'stats.json'))
    dump(bp, os.path.join(a.out, 'boilerplate.json'))
    dump(cp, os.path.join(a.out, 'copies.json'))
    dump(hint, os.path.join(a.out, 'hints.json'))
    for fid in sorted(stats, key=natural):
        s = stats[fid]
        print(f"{fid}: {s['before']} -> {s['after']} characters" + ('  FLAGGED: check against the raw text' if s['flagged'] else ''))
    tb, ta = sum(s['before'] for s in stats.values()), sum(s['after'] for s in stats.values())
    print(f'{len(stats)} features: {tb} -> {ta} characters. {len(bp)} boilerplate lines stripped. '
          f"{sum(s['flagged'] for s in stats.values())} flagged. {len(cp)} copied requirement pairs. Wrote {a.out}/")
    for c in cp:
        print(f"Copied requirement: {c['a']} and {c['b']} ({c['reason']})")


if __name__ == '__main__':
    main()
