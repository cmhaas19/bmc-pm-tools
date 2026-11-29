"""Rule-based checks of feature names against the naming standard in SKILL.md Step 3.

Checks rules 2 (more than 10 words), 3 (prefix that repeats a field), 4 (& and / and lists), 5 (parameter
names), 6 (filler openers), 7 (status words and parentheticals), and 8 (Title Case). Claude
judges rules 1, 5 (other jargon), 8 (terms across the report), and 9. Invisible characters and
extra spaces are dropped before checking, and never reported.
check_goal() applies the mechanical rules for goal and initiative names (team prefix, sentence
case, length, and a slash or dash joining two ideas); Claude judges outcome first.
The word lists are in references/naming-terms.json.

Usage:
  python3 names.py names.json            # a list of {"id", "name", "area", "group"}; judged.json works too
  python3 names.py --name "Attach job output to email alerts" [--area "..."] [--group "..."]
  python3 names.py --kind goal --name "SaaS: Land new logos"
  python3 names.py --kind initiative --team "Self-Hosted" --name "SH: Upgrade without downtime"
Prints {id: [[rule, reason], ...]} for every feature, or the flags for one name.
"""
import json, os, re, sys

RULES = {1: 'Capability first', 2: 'Short', 3: 'No field prefix', 4: 'One capability',
         5: 'Customer language', 6: 'No filler', 7: 'No status or notes', 8: 'Consistent terms',
         9: 'Matches the record'}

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

def _is_acronym(w):
    return w in TERMS['acronyms'] or not re.search('[a-z]', w) or bool(re.fullmatch(r'[A-Z]{2,}s', w))

def check(name, area='', group=''):
    """Return [[rule, reason], ...] for every script rule the name fails, in rule order."""
    raw = name or ''
    text = clean(raw)
    flags = []
    counted = re.sub(r'\s*\([^)]*\)$', '', text) if short_tail(text) else text  # a short term at the end is not counted
    words = [w for w in counted.split() if re.search(r'\w', w)]
    if len(words) > 10:
        flags.append([2, f'The name has {len(words)} words; aim for 2 to 6, and keep it to at most 10.'])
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
    return flags


GOAL_RULES = ['Team prefix', 'Outcome first', 'Sentence case', 'Short', 'One outcome']
TEAM_RE = re.compile(r'([A-Za-z][\w-]*)\s*:\s*')


def team_of(name):
    """Return (prefix, team, rest) when the name opens with a known team prefix such as "SaaS:",
    else ('', '', name). The team names come from team_prefixes in naming-terms.json."""
    text = clean(name)
    m = TEAM_RE.match(text)
    if m and m.group(1) in TERMS['team_prefixes']:
        return m.group(1), TERMS['team_prefixes'][m.group(1)], text[m.end():]
    return '', '', text

def check_goal(name, kind='goal', team=''):
    """Return [[label, reason], ...] for every mechanical name rule a goal or initiative name fails:
    the team prefix, sentence case, length, and a slash or dash joining two ideas. Claude judges
    outcome first. kind is "goal" or "initiative"; team is an initiative's goal team, which a prefix
    on the initiative must match."""
    prefix, pteam, body = team_of(name)
    flags = []
    allowed = ', '.join(p + ':' for p in TERMS['goal_prefixes'][:-1]) + ', or ' + TERMS['goal_prefixes'][-1] + ':'
    if kind == 'goal' and prefix not in TERMS['goal_prefixes']:
        flags.append(['Team prefix', f'Start with a team prefix ({allowed}), because goals are shared across the workspace line.'])
    elif kind != 'goal' and prefix and team and pteam != team:
        flags.append(['Team prefix', f'The "{prefix}:" prefix does not match the goal\'s team ({team}); drop it or use that team\'s prefix.'])
    masked = _mask(body, TERMS['products'] + TERMS['goal_terms'])
    caps = []
    for w in masked.split()[1:]:
        w = re.sub(r'^\W+|\W+$', '', w)
        if not w or not w[0].isupper() or 'Ⓟ' in w or _is_acronym(w):
            continue
        if '-' in w and any(_is_acronym(x) for x in w.split('-')):
            continue
        caps.append(w)
    if caps:
        flags.append(['Sentence case', f'Use sentence case; {", ".join(caps)} should be lowercase.'])
    words = [w for w in body.split() if re.search(r'\w', w)]
    if len(words) > 10:
        flags.append(['Short', f'The name has {len(words)} words after any prefix; keep it to 10 or fewer.'])
    joined = RATE.sub('Ⓟ', _mask(_mask(body, TERMS['products']), TERMS['slash_terms']))
    if '/' in joined or re.search(r'\s[-–—]\s|\s[-–—]$|[–—]', joined):
        flags.append(['One outcome', 'The name joins two ideas with a slash or dash; name one outcome.'])
    return flags


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?')
    ap.add_argument('--name')
    ap.add_argument('--area', default='')
    ap.add_argument('--group', default='')
    ap.add_argument('--kind', choices=['feature', 'goal', 'initiative'], default='feature',
                    help='goal and initiative names use the goal rules; --team is an initiative\'s goal team')
    ap.add_argument('--team', default='')
    a = ap.parse_args()
    if a.name is not None:
        print(json.dumps(check(a.name, a.area, a.group) if a.kind == 'feature' else check_goal(a.name, a.kind, a.team)))
    elif a.file:
        with open(a.file) as fh:
            recs = json.load(fh)
        print(json.dumps({r['id']: check(r['name'], r.get('area', ''), r.get('group', '')) for r in recs}, indent=1))
    else:
        sys.exit('give a names file or --name')
