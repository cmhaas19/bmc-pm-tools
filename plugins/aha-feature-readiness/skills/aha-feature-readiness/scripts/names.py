"""Rule-based checks of feature names against the naming standard in SKILL.md Step 3.

Checks rules 2 (length), 3 (prefix that repeats a field), 4 (& and / and lists), 5 (parameter
names), 6 (filler openers), 7 (status words and parentheticals), 8 (Title Case), and 9 (clean
text). Claude judges rules 1, 5 (other jargon), 8 (terms across the report), and 10.
The word lists are in references/naming-terms.json.

Usage:
  python3 names.py names.json            # a list of {"id", "name", "area", "group"}; judged.json works too
  python3 names.py --name "Attach job output to email alerts" [--area "..."] [--group "..."]
Prints {id: [[rule, reason], ...]} for every feature, or the flags for one name.
"""
import json, os, re, sys, unicodedata

RULES = {1: 'Capability first', 2: 'Short', 3: 'No field prefix', 4: 'One capability',
         5: 'Customer language', 6: 'No filler', 7: 'No status or notes', 8: 'Consistent terms',
         9: 'Clean text', 10: 'Matches the record'}

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'naming-terms.json')) as _fh:
    TERMS = json.load(_fh)

INVISIBLE = re.compile('[­͏؜ᅟᅠ឴឵᠎​-‏‪-‮'
                       '⁠-⁤⁦-⁯ㅤ﻿ﾠ]')
ODD_SPACE = re.compile('[  -   　]')
SEP = re.compile(r'\s+[-–—]\s+|-\s+|\s*[–—]\s*|:\s*')
ODD_HYPHEN = re.compile('[‐‑]')
RATE = re.compile(r'\b\d[\w.]*/\w+')  # 2M/day or 10/sec is a rate, not alternatives
PARAM = re.compile(r'\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b')


def _norm(s):
    return re.sub(r'\s+', ' ', SEP.sub(' - ', s)).strip().lower()

def _mask(text, terms, keep=''):
    """Replace each term (longest first, case-insensitive) with a placeholder word."""
    for t in sorted(terms, key=len, reverse=True):
        text = re.sub(r'(?<![\w/-])' + re.escape(t) + r'(?![\w/-])', 'Ⓟ' + keep, text, flags=re.I)
    return text

def clean(name):
    """The name with invisible characters dropped and whitespace collapsed."""
    return re.sub(r'\s+', ' ', ODD_SPACE.sub(' ', ODD_HYPHEN.sub('-', INVISIBLE.sub('', name or '')))).strip()

def split_prefix(text, area='', group=''):
    """Return (prefix, rest) when the name opens with a prefix that repeats a field, else ('', text)."""
    known = {_norm(p) for p in TERMS['field_prefixes'] + [area or '', group or ''] if p and p.strip()}
    best = None
    for m in SEP.finditer(text):
        head = text[:m.start()].strip()
        if head and _norm(head) in known:
            best = (head, text[m.end():].strip())
    return best or ('', text)

def short_tail(text):
    """True when the only parenthetical ends the name and holds a short term (at most 3 words),
    such as "(immutable backup)". Rule 7 allows that one; any other parenthetical is a note."""
    parts = re.findall(r'\([^)]*\)?', text)
    return (len(parts) == 1 and text.endswith(parts[0]) and len(text) > len(parts[0])
            and 0 < len(re.findall(r'\w+', parts[0])) <= 3)

def _dirt(raw):
    found = []
    kind = lambda c: 'line break' if c in '\r\n' else 'space'
    if raw[:1].isspace(): found.append('a leading ' + kind(raw[0]))
    if raw[-1:].isspace(): found.append('a trailing ' + kind(raw[-1]))
    if re.search(r'\S[\r\n]+\S', raw): found.append('a line break inside the name')
    if re.search(r'\S {2,}\S', raw): found.append('a double space')
    odd = sorted(set(INVISIBLE.findall(raw) + ODD_SPACE.findall(raw)))
    if odd:
        found.append(('invisible characters' if len(odd) > 1 else 'an invisible character') + ' (' +
                     ', '.join(f'{unicodedata.name(c, "unnamed").lower()} U+{ord(c):04X}' for c in odd) + ')')
    if ODD_HYPHEN.search(raw): found.append('a non-standard hyphen (U+2010 or U+2011)')
    if '–' in raw: found.append('an en dash')
    if '—' in raw: found.append('an em dash')
    return found

def _is_acronym(w):
    return w in TERMS['acronyms'] or not re.search('[a-z]', w) or bool(re.fullmatch(r'[A-Z]{2,}s', w))

def check(name, area='', group=''):
    """Return [[rule, reason], ...] for every script rule the name fails, in rule order."""
    raw = name or ''
    text = clean(raw)
    flags = []
    counted = re.sub(r'\s*\([^)]*\)$', '', text) if short_tail(text) else text  # a short term at the end is not counted
    words = [w for w in counted.split() if re.search(r'\w', w)]
    if len(words) > 8:
        flags.append([2, f'The name has {len(words)} words; keep it to 2 to 6, and at most 8.'])
    prefix, rest = split_prefix(text, area, group)
    if prefix:
        flags.append([3, f'Drop the "{prefix}" prefix; the record already carries it.'])
    body = re.sub(r'\([^)]*\)?', ' ', rest)
    masked = RATE.sub('Ⓟ', _mask(_mask(body, TERMS['products']), TERMS['slash_terms']))
    why = []
    if '&' in masked: why.append('"&"')
    if '/' in masked: why.append('a slash')
    commas = masked.count(',')
    items = commas + 1 + (1 if commas and re.search(r'\b(and|or)\b', masked.rsplit(',', 1)[-1]) else 0)
    if items >= 3: why.append(f'a list of {items} items')
    if why:
        flags.append([4, f'The name joins several capabilities with {" and ".join(why)}; name one.'])
    params = PARAM.findall(text)
    if params:
        flags.append([5, f'Replace the parameter name {", ".join(params)} with what it does for the user.'])
    low = rest.lower()
    filler = next((f for f in sorted(TERMS['filler'], key=len, reverse=True)
                   if re.match(re.escape(f.lower()) + r'\b', low)), None)
    first = re.sub(r'\W', '', low.split()[0]) if low.split() else ''
    if filler:
        flags.append([6, f'Drop the "{rest[:len(filler)]}" opener and start with what the user can do.'])
    elif len(first) >= 5 and first.endswith('ing') and first not in TERMS['ing_words']:
        flags.append([6, f'Start with a present-tense verb, not "{rest.split()[0]}".'])
    status = [s for s in TERMS['status'] if re.search(r'(?<!\w)' + re.escape(s) + r'(?!\w)', text, re.I)]
    notes = []
    if status: notes.append('the status word ' + ', '.join(f'"{s}"' for s in status))
    if '(' in text and not short_tail(text): notes.append('a note in parentheses')
    if notes:
        flags.append([7, f'Move {" and ".join(notes)} out of the name and into the description.'])
    caps = [w for w in (re.sub(r'^\W+|\W+$', '', w) for w in _mask(body, TERMS['products']).split()[1:])
            if w and w[0].isupper() and 'Ⓟ' not in w and not _is_acronym(w)]
    if len(caps) >= 3:
        flags.append([8, f'Use sentence case; {", ".join(caps)} should be lowercase.'])
    dirt = _dirt(raw)
    if dirt:
        flags.append([9, f'Clean the text: it has {", ".join(dirt[:-1]) + (", and " if len(dirt) > 2 else " and ") + dirt[-1] if len(dirt) > 1 else dirt[0]}.'])
    return flags


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?')
    ap.add_argument('--name')
    ap.add_argument('--area', default='')
    ap.add_argument('--group', default='')
    a = ap.parse_args()
    if a.name is not None:
        print(json.dumps(check(a.name, a.area, a.group)))
    elif a.file:
        with open(a.file) as fh:
            recs = json.load(fh)
        print(json.dumps({r['id']: check(r['name'], r.get('area', ''), r.get('group', '')) for r in recs}, indent=1))
    else:
        sys.exit('give a names file or --name')
