#!/usr/bin/env python3
"""Build a BMC release review deck from release.json.

    python3 build_review.py --data release.json --out-dir OUT [--render]

The deck ladders Vision > Goals > Initiatives > Features:

    cover, strategy, how Value and Engineering size are scored, initiative
    ranking, every sized feature on one 2x2, one page per ranked initiative
    (3 feature cards a page, and by default a compact row for each feature
    below Value 4), the ranking again, the Aha! fix list (only when something
    is missing), one slide per feature, and how the 2x2 works.

Initiatives rank by goal priority, then by the average Value of their features.
Slide names link to each other: ranking > initiative > feature and back.

Writes OUT/<name>_vN.pptx, never overwriting: N is one past the highest
version already in OUT. Writes OUT/<name>_vN_gaps.md, the list of everything
the deck shows as missing. --render also writes the PDF and a contact sheet
(needs LibreOffice and poppler).

Needs python-pptx and the bmc-deck skill's scripts folder (bmc.py). The
script looks for bmc-deck beside this skill, in this repo and in the Claude
Code plugin cache. Pass --bmc-deck /path/to/bmc-deck/scripts if it is
elsewhere.

The data fields are documented in references/release-json.md. plan() checks
and orders the data without python-pptx, so it is tested on its own.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = ["XS", "S", "M", "L", "XL"]
SMALL = ("XS", "S", "M")
MAX_GOALS = 6
CARDS_PER_INIT_SLIDE = 3
ROWS_PER_RANK_SLIDE = 12
ROWS_PER_FIX_COLUMN = 17
NOT_IN_AHA = "Not in Aha!"
NOT_IN_PRD = "Not in the PRD yet."
NO_PM = "No PM owner"
QUADRANTS = ["Quick wins", "Big bets", "Fill-ins", "Reconsider"]
HIGH_VALUE = 4                 # Value at or above this is high on the 2x2, and gets a full card
DISPLAYS = ("rows", "cards")   # low_value_display: the first is the default
ROW_H = 0.27                   # a compact row on an initiative page
ROWS_TOP = 2.28                # where the cards start, and the rows when a page has no cards
ROWS_BOTTOM = 6.74             # the rows stay above the links in the footer
ROW_GAP = 0.08                 # from the last card to the first row
CARD_BOX = (1.40, 1.30)            # card pitch and height
TIGHT_CARD_BOX = (1.27, 1.24)      # the same when 3 cards share a page with rows

# The scales slide. Highest first: Value 5 to 1, and size XL to XS. release.json
# can replace either with "value_key" or "size_key".
VALUE_KEY = [
    "Directly moves the goal metric and is required to reach it. Backed by named customers or revenue.",
    "Large contribution to the goal metric. Backed by a specific source: named customers, customer feedback, "
    "support tickets, or usage data.",
    "Real contribution to the goal, but the evidence is indirect or the impact on the metric is not traceable.",
    "Enabling or adjacent work that helps the goal through something else.",
    "Marginal effect on the goal metric.",
]
SIZE_KEY = [
    "More than 10 person weeks",
    "6 to 10 person weeks",
    "3 to 5 person weeks",
    "1 to 2 person weeks",
    "1 person week",
]


# ---------------------------------------------------------------- text fitting
def _em(ch):
    """Rough advance width of one character in ems, as bmc.py measures titles."""
    if ch == " ": return 0.25
    if ch in "il.,:;'|!()[]": return 0.28
    if ch in "mwMW%@": return 0.85
    if ch.isupper(): return 0.66
    if ch.isdigit(): return 0.56
    return 0.52

def text_width(s, size, bold=True):
    return sum(_em(c) for c in s) * size / 72.0 * (1.09 if bold else 1.0)

def lines_needed(s, w, size, bold=False):
    n = 0
    for para in str(s).split("\n"):
        cur, n = 0.0, n + 1
        for word in para.split():
            ww = text_width(word + " ", size, bold)
            if cur and cur + ww > w + text_width(" ", size, bold):
                n, cur = n + 1, ww
            else:
                cur += ww
    return n

def fits(s, w, h, size, bold=False, max_lines=None):
    n = lines_needed(s, w, size, bold)
    if max_lines and n > max_lines:
        return False
    return n * size * 1.2 / 72.0 <= h + 0.02

WARN = []

def warn(msg):
    if msg not in WARN:
        WARN.append(msg)

def fit(s, w, h, sizes, bold=False, max_lines=None, where=""):
    """The largest size in sizes at which s fits the box. Falls back to the
    smallest and records a warning when nothing fits."""
    for sz in sizes:
        if fits(s, w, h, sz, bold, max_lines):
            return sz
    warn("%s may overflow its box at %gpt: \"%s\"" % (where, sizes[-1], s))
    return sizes[-1]

def shorten(s, w, size, bold=True):
    """Cut s at a word boundary so it fits on one line of width w."""
    return cut(s, w, size, 1, bold)

def cut(s, w, size, lines=1, bold=False):
    """Cut s at a word boundary, with an ellipsis, so it fits in this many
    lines of width w."""
    if lines == 1 and text_width(s, size, bold) <= w:
        return s
    if lines > 1 and lines_needed(s, w, size, bold) <= lines:
        return s
    out = ""
    for word in s.split():
        nxt = (out + " " + word).strip()
        over = (text_width(nxt + "…", size, bold) > w) if lines == 1 else (lines_needed(nxt + "…", w, size, bold) > lines)
        if over:
            break
        out = nxt
    return (out.rstrip(" ,;:-–") or s[:20]) + "…"

def clean(s):
    """Collapse whitespace; treat empty as missing."""
    if s is None:
        return None
    s = re.sub(r"\s+", " ", str(s)).strip()
    return s or None


# ---------------------------------------------------------------- plan
def quadrant(v, size):
    if v is None or size is None:
        return None
    return (0 if v >= HIGH_VALUE else 2) + (0 if size in SMALL else 1)

def _value(x):
    try:
        v = int(str(x).strip())
    except (TypeError, ValueError):
        return None
    return v if 1 <= v <= 5 else None

def _size(x):
    s = (clean(x) or "").upper()
    return s if s in SIZES else None

def rank_features(feats):
    """Order features as the 2x2 ranks them: quick wins, big bets, fill-ins,
    reconsider; within a quadrant higher Value first, then smaller size, then
    the order they came in. Features that are not on the 2x2 go last, higher
    Value first and those with no Value at the end."""
    placed = [f for f in feats if f["quadrant"] is not None]
    rest = [f for f in feats if f["quadrant"] is None]
    placed.sort(key=lambda f: (f["quadrant"], -f["value"], SIZES.index(f["size"]), f["order"]))
    rest.sort(key=lambda f: (-(f["value"] or 0), f["order"]))
    return placed + rest

def needs(f):
    """What a feature lacks for the 2x2: "Value", "size" or both, else None."""
    if f["value"] is None and f["size"] is None:
        return "Value and size"
    if f["value"] is None:
        return "Value"
    if f["size"] is None:
        return "Size"
    return None

def any_of(xs):
    """"4 or 5", "L or XL", "3, 4 or 5"."""
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else "%s or %s" % (", ".join(xs[:-1]), xs[-1])

def threshold_line():
    """What counts as high on the 2x2, from the thresholds quadrant() uses."""
    return "On the 2x2, Value %s counts as high value and %s as high effort." % (
        any_of(range(HIGH_VALUE, 6)), any_of(z for z in SIZES if z not in SMALL))

def row_room(ncards, tight=False):
    """How many compact rows fit under this many cards on an initiative page."""
    pitch, h = TIGHT_CARD_BOX if tight else CARD_BOX
    top = ROWS_TOP + (ncards - 1) * pitch + h + ROW_GAP if ncards else ROWS_TOP
    return int((ROWS_BOTTOM - top + 1e-6) / ROW_H)

def init_pages(feats, mode="rows"):
    """An initiative's pages, as [(cards, rows, tight)]. With "cards" every
    feature gets a card, 3 a page. With "rows" only the features of high Value
    get cards, and the rest get compact rows under the cards of the last card
    page, running on to pages of rows alone. tight: 3 cards share the page
    with rows, so the cards sit closer."""
    n = CARDS_PER_INIT_SLIDE
    if mode == "cards":
        return [(feats[i:i + n], [], False) for i in range(0, len(feats), n)]
    cards = [f for f in feats if (f["value"] or 0) >= HIGH_VALUE]
    rows = [f for f in feats if (f["value"] or 0) < HIGH_VALUE]
    pages = [[cards[i:i + n], [], False] for i in range(0, len(cards), n)] or [[[], [], False]]
    while rows:
        page = pages[-1]
        if page[1]:                                   # the last page has its rows: start a page of rows alone
            page = [[], [], False]
            pages.append(page)
        page[2] = len(page[0]) == n
        room = row_room(len(page[0]), page[2])
        page[1], rows = rows[:room], rows[room:]
    return [tuple(p) for p in pages]

def _key(data, field, default, what):
    key = data.get(field)
    if key is None:
        return list(default)
    if not isinstance(key, list) or len(key) != len(default) or not all(clean(x) for x in key):
        raise SystemExit("\"%s\" in release.json must be a list of %d texts, %s. Leave it out to use the "
                         "standard definitions." % (field, len(default), what))
    return [clean(x) for x in key]

def plan(data):
    """Check and order release.json. Returns the plan the slides are drawn
    from, with every gap listed. Raises SystemExit on data the deck cannot
    show."""
    display = data.get("low_value_display") or DISPLAYS[0]
    if display not in DISPLAYS:
        raise SystemExit("\"low_value_display\" in release.json is \"%s\". Use \"rows\" or \"cards\"." % display)
    value_key = _key(data, "value_key", VALUE_KEY, "from Value 5 down to 1")
    size_key = _key(data, "size_key", SIZE_KEY, "from XL down to XS")
    gaps = []
    goals = []
    for i, g in enumerate(data.get("goals") or []):
        goals.append({"id": g.get("id"), "name": clean(g.get("name")) or NOT_IN_AHA,
                      "outcome": clean(g.get("outcome")), "measure": clean(g.get("measure")),
                      "url": g.get("url"), "n": i + 1})
        if not clean(g.get("outcome")):
            gaps.append("Goal \"%s\": no outcome (goal description) in Aha!" % goals[-1]["name"])
        if not clean(g.get("measure")):
            gaps.append("Goal \"%s\": no measure (success metric) in Aha!" % goals[-1]["name"])
    if not goals:
        raise SystemExit("No goals in release.json. The deck ladders every initiative to a goal: "
                         "link the report's initiatives to goals in Aha!, then run again.")
    if len(goals) > MAX_GOALS:
        raise SystemExit("%d goals, and the deck has colors for %d. Ask the PM which goals to keep, "
                         "or to merge goals in Aha!: %s" % (len(goals), MAX_GOALS, ", ".join(g["name"] for g in goals)))
    byid = {g["id"]: g for g in goals}
    nogoal = {"id": None, "name": "No current goal", "n": None, "outcome": None, "measure": None, "url": None}

    inits, order = [], 0
    for i, it in enumerate(data.get("initiatives") or []):
        name = clean(it.get("name"))
        g = byid.get(it.get("goal"))
        if g is None:
            g = nogoal
            if name:
                gaps.append("Initiative \"%s\": not linked to a current goal in Aha!, so it is not ranked" % name)
        feats = []
        for f in it.get("features") or []:
            order += 1
            v, sz = _value(f.get("value")), _size(f.get("size"))
            fname = clean(f.get("name")) or NOT_IN_AHA
            ft = {"id": f.get("id"), "name": fname, "title": clean(f.get("title")),
                  "product": clean(f.get("product")), "persona": clean(f.get("persona")),
                  "pm": clean(f.get("pm")), "value": v, "size": sz,
                  "problem": clean(f.get("problem")), "solution": clean(f.get("solution")),
                  "evidence": clean(f.get("evidence")), "url": f.get("url"),
                  "order": order, "quadrant": quadrant(v, sz)}
            ref = "%s %s" % (ft["id"] or "", fname)
            missing = [lab for key, lab in (("product", "product"), ("persona", "persona"), ("pm", "PM owner"),
                                            ("problem", "problem"), ("solution", "solution"),
                                            ("evidence", "evidence"), ("url", "link")) if not ft[key]]
            if v is None:
                missing.append("Value" + (" (\"%s\" is not 1 to 5)" % f.get("value") if f.get("value") not in (None, "") else ""))
            if sz is None:
                missing.append("Engineering size" + (" (\"%s\" is not XS to XL)" % f.get("size") if f.get("size") not in (None, "") else ""))
            if missing:
                gaps.append("Feature %s: no %s" % (ref.strip(), ", ".join(missing)))
            feats.append(ft)
        if not feats:
            continue
        ordered = rank_features(feats)
        for k, f in enumerate(ordered, 1):
            f["k"] = k
        ini = {"id": it.get("id"), "name": name or "Features with no initiative", "real": bool(name),
               "title": clean(it.get("title")), "goal": g, "outcome": clean(it.get("outcome")),
               "goal_name": clean(it.get("goal_name")), "url": it.get("url"), "feats": ordered, "order": i,
               "total": sum(f["value"] or 0 for f in feats),
               "scored": sum(1 for f in feats if f["value"] is not None), "rank": None}
        # The average is over the features that have a Value. None when no feature has one.
        ini["avg"] = ini["total"] / ini["scored"] if ini["scored"] else None
        if not name:
            gaps.append("%d feature%s with no initiative in Aha!: %s" % (len(feats), "" if len(feats) == 1 else "s", ", ".join(f["id"] or f["name"] for f in feats)))
        elif not ini["outcome"]:
            gaps.append("Initiative \"%s\": no outcome in Aha!" % name)
        inits.append(ini)
    if not inits:
        raise SystemExit("No features in release.json.")

    # Rank: goal priority, then the average Value of the scored features, then
    # the order the report lists them. An initiative with no scored feature
    # goes last in its goal. An initiative with no current goal has no goal priority, so
    # it is not ranked: it goes on the fix list, with its features last.
    ranked = sorted((it for it in inits if it["goal"]["n"] is not None),
                    key=lambda it: (it["goal"]["n"], -(it["avg"] or 0), it["order"]))
    unranked = sorted((it for it in inits if it["goal"]["n"] is None), key=lambda it: (not it["real"], it["order"]))
    for r, it in enumerate(ranked, 1):
        it["rank"] = r
    inits = ranked + unranked

    vision = data.get("vision") or {}
    if not vision_text(vision):
        gaps.insert(0, "Vision: the strategy slide keeps a placeholder for the PM to write the vision sentence")
    for g in goals:
        if not any(it["goal"] is g for it in inits):
            gaps.append("Goal \"%s\": no initiatives in this report" % g["name"])

    # The fix list: features that are not on the 2x2, and the count per PM.
    unplotted = [(it, f) for it in inits for f in it["feats"] if f["quadrant"] is None]
    pms = {}
    for it in inits:
        for f in it["feats"]:
            p = pms.setdefault(f["pm"] or NO_PM, {"name": f["pm"] or NO_PM, "n": 0, "no_value": 0, "no_size": 0, "first": f["order"]})
            p["n"] += 1
            p["no_value"] += f["value"] is None
            p["no_size"] += f["size"] is None
    pms = sorted(pms.values(), key=lambda p: (-p["n"], p["first"]))
    return {"goals": goals, "nogoal": nogoal, "inits": inits, "ranked": ranked, "unranked": unranked,
            "unplotted": unplotted, "pms": pms, "gaps": gaps, "nf": sum(len(it["feats"]) for it in inits),
            "low_value_display": display, "value_key": value_key, "size_key": size_key,
            "own_keys": [f for f in ("value_key", "size_key") if data.get(f) is not None]}

def vision_text(vision):
    """The vision sentence: `sentence`, or the older line1 and line2."""
    vision = vision or {}
    return clean(vision.get("sentence")) or clean(" ".join(x for x in (clean(vision.get("line1")), clean(vision.get("line2"))) if x))


# ---------------------------------------------------------------- bmc-deck
def find_bmc(explicit=None):
    skill = os.path.dirname(HERE)
    cands = [explicit, os.environ.get("BMC_DECK_SCRIPTS"),
             os.path.join(os.path.dirname(skill), "bmc-deck", "scripts"),                       # skills side by side
             os.path.join(skill, "..", "..", "..", "bmc-deck", "skills", "bmc-deck", "scripts")]  # this repo
    home = os.path.expanduser("~")
    found = glob.glob(os.path.join(home, ".claude", "plugins", "cache", "*", "bmc-deck", "*", "skills", "bmc-deck", "scripts"))
    found += glob.glob(os.path.join(home, ".claude", "plugins", "marketplaces", "*", "plugins", "bmc-deck", "skills", "bmc-deck", "scripts"))
    found += glob.glob("/mnt/skills/*/bmc-deck/scripts") + glob.glob("/mnt/user-data/*/bmc-deck/scripts")
    cands += sorted(found, key=os.path.getmtime, reverse=True)
    for c in cands:
        if c and os.path.isfile(os.path.join(c, "bmc.py")):
            return os.path.abspath(c)
    raise SystemExit("Cannot find the bmc-deck skill (its scripts folder holds bmc.py). Install the bmc-deck "
                     "plugin, or pass --bmc-deck /path/to/bmc-deck/scripts.")

def next_version(out_dir, name):
    vs = [int(m.group(1)) for f in os.listdir(out_dir)
          for m in [re.match(re.escape(name) + r"_v(\d+)\.pptx$", f)] if m]
    return max(vs, default=0) + 1

def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")

def avg_text(it):
    """An initiative's average Value to one decimal, as the slides show it."""
    return "%.1f" % it["avg"] if it["avg"] is not None else "Not scored"

def plural(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


# ---------------------------------------------------------------- slides
# Title size by length, as the approved deck sets it: (longest name, size).
INIT_TITLE = ((26, 34), (32, 30), (None, 26))
FEAT_TITLE = ((28, 34), (34, 30), (43, 26), (53, 22), (None, 19))

def build(data, P, path, bmc_dir):
    sys.path.insert(0, bmc_dir)
    import bmc
    g_ = globals()
    for k in dir(bmc):
        if not k.startswith("_") and k not in ("build", "plan", "fit", "text_width"):
            g_[k] = getattr(bmc, k)
    ORBIT = RGBColor(0x15, 0x23, 0x2E)
    RR = MSO_SHAPE.ROUNDED_RECTANGLE
    L, CEN, RT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
    MID = MSO_ANCHOR.MIDDLE

    def mix(c, p, base=WHITE):
        return RGBColor(*[int(base[i] + (c[i] - base[i]) * p) for i in range(3)])

    # Goal colors in priority order: the brand's Medium Blue, Plum, Lilac and
    # Electric, then Orbit and Midnight. Orange stays the accent and never
    # marks a goal. "ink" is the goal's color for text on a light ground.
    PALETTE = [(MEDBLUE, WHITE), (PLUM, WHITE), (LILAC, MIDNIGHT), (ELECTRIC, WHITE), (ORBIT, WHITE), (MIDNIGHT, WHITE)]
    for g in P["goals"]:
        g["col"], g["on"] = PALETTE[g["n"] - 1]
        g["ink"] = g["col"] if g["on"] is WHITE else MEDBLUE
        g["tint"] = mix(g["col"], 0.16)
    NOGOAL = RGBColor(0xCF, 0xD6, 0xE3)
    P["nogoal"].update(col=NOGOAL, on=MIDNIGHT, ink=MEDBLUE, tint=WHITE)
    ROW = mix(MEDBLUE, 0.06)            # F1F3F7, the neutral quadrant
    AXIS = mix(MEDBLUE, 0.55)           # 8798B9, every hairline rule
    BANNER = RGBColor(0xE0, 0xE5, 0xF9)
    goals, inits, ranked, unranked = P["goals"], P["inits"], P["ranked"], P["unranked"]
    NG, NR = len(goals), len(ranked)
    area = clean(data.get("product_area")) or NOT_IN_AHA
    release = clean(data.get("release")) or NOT_IN_AHA
    month = clean(data.get("month"))

    SL, JUMPS = {}, []                  # slide by key, and (shape, key) links to resolve at the end

    def jump(sh, key):
        JUMPS.append((sh, key))
        return sh

    def rr(s, x, y, w, h, fill=None, line=None, lw=0.75, adj=0.5, alpha=None):
        sh = R(s, x, y, w, h, fill=fill, line=line, lw=lw, kind=RR, alpha=alpha)
        sh.adjustments[0] = adj
        return sh

    def cap(s, x, y, w, txt, color=MEDBLUE, size=11, align=L, h=0.25, **k):
        return T(s, x, y, w, h, txt, size=size, bold=True, color=color, spacing=1.5, align=align, **k)

    def missing(s, x, y, w, h, txt, size, **k):
        return T(s, x, y, w, h, txt, size=size, color=MEDBLUE, **k)

    def under(s, x, txt, align=L, y=6.98, w=3.0):
        """An underlined link line in the footer row."""
        lk = T(s, x, y, w, 0.25, txt, size=11, color=MEDBLUE, align=align)
        lk.text_frame.paragraphs[0].runs[0].font.underline = True
        return lk

    def link(s, url, txt, x=0.7):
        if url:
            under(s, x, txt).text_frame.paragraphs[0].runs[0].hyperlink.address = url

    def notes(s, lines):
        s.notes_slide.notes_text_frame.text = "\n".join(l for l in lines if l)

    def title_for(name, short, w, where, steps, two=False):
        """The title and its size. The size steps down with the length of the
        name, and again if it still does not fit on one line (two lines at the
        smallest size when `two`). Falls back to the short title, then cuts."""
        sizes = [sz for _, sz in steps]

        def size_of(t):
            start = next(i for i, (mx, _) in enumerate(steps) if mx is None or len(t) <= mx)
            for sz in sizes[start:]:
                if lines_needed(t, w, sz, True) <= (2 if two and sz == sizes[-1] else 1):
                    return sz
            return None

        for t in (name, short):
            if t and size_of(t):
                return t, size_of(t)
        if short:
            warn("%s: the short title is still too long: \"%s\"" % (where, short))
        else:
            warn("%s: title cut to fit. Add a short \"title\" in release.json: \"%s\"" % (where, name))
        return cut(short or name, w, sizes[-1], 2 if two else 1, True), sizes[-1]

    def pill(s, x, y, maxw, runs, fill, size=11, base=0.46, per=0.072, minw=0):
        """A rounded pill sized to its text (base + per character, as the
        approved deck sizes them), cut with an ellipsis past maxw."""
        wide = lambda rs: max(base + per * sum(len(t) for t, _ in rs),
                              sum(text_width(t, size, bool(o.get("bold"))) for t, o in rs) + 0.2)
        last, o = runs[-1]
        while wide(runs) > maxw and len(last) > 4:
            last = last[:-2].rstrip(" …") + "…"
            runs = runs[:-1] + [(last, o)]
        w = max(minw, min(maxw, wide(runs)))
        p = rr(s, x, y, w, 0.34, fill=fill)
        label(p, [[(t, dict(o, size=size)) for t, o in runs]])
        return w

    def crumb(s, it, level, y=0.40, stop=9.0):
        """Goal > Initiative > level, the ladder back to the goal."""
        g = it["goal"]
        x = 0.67
        head = "GOAL %d   " % g["n"] if g["n"] else ""
        x += pill(s, x, y, 3.3, [(head, {"bold": True, "color": g["on"]}), (g["name"], {"bold": not g["n"], "color": g["on"]})], g["col"], minw=1.75)
        T(s, x, y + 0.02, 0.3, 0.3, "›", size=14, color=MEDBLUE, align=CEN)
        x += 0.3
        nm = it["name"] if len(it["name"]) <= 38 else it["name"][:37].rstrip() + "…"
        x += pill(s, x, y, max(1.2, stop - 1.3 - x), [(nm, {"bold": True, "color": MIDNIGHT})], g["tint"], base=0.32, per=0.08)
        T(s, x, y + 0.02, 0.3, 0.3, "›", size=14, color=MEDBLUE, align=CEN)
        cap(s, x + 0.34, y + 0.07, 2.0, level, color=ORANGE)

    def pos(v, size, gx, gy, gw, gh, gap, tight=False):
        cw, ch = (gw - gap) / 2, (gh - gap) / 2
        if size in SMALL:
            x = gx + cw * {"XS": 0.2, "S": 0.5, "M": 0.8}[size]
        else:
            x = gx + cw + gap + cw * {"L": 0.3, "XL": 0.7}[size]
        if v >= 4:
            y = gy + ch * ({5: 0.66, 4: 0.80} if tight else {5: 0.56, 4: 0.80})[v]
        else:
            y = gy + ch + gap + ch * ({3: 0.66, 2: 0.74, 1: 0.82} if tight else {3: 0.58, 2: 0.71, 1: 0.84})[v]
        return x, y

    STEP = 0.09                          # how far features with the same score sit apart

    def matrix(s, gx, gy, gw, gh, pts, hi=None, col=MEDBLUE, on=WHITE, tint=None, d=0.3):
        """The value / effort 2x2 with pale quadrants. pts: [(number, value,
        size)]. Features with the same Value and size overlap, with their
        numbers beside the circles. hi: one (value, size) marked in orange."""
        gap = 0.06
        cw, ch = (gw - gap) / 2, (gh - gap) / 2
        for nm, cx, cy in [("Quick wins", 0, 0), ("Big bets", 1, 0), ("Fill-ins", 0, 1), ("Reconsider", 1, 1)]:
            x, y = gx + cx * (cw + gap), gy + cy * (ch + gap)
            first = nm == "Quick wins"
            R(s, x, y, cw, ch, fill=(tint or mix(col, 0.16)) if first else ROW)
            T(s, x + 0.1, y + 0.07, cw - 0.15, 0.25, nm, size=11, bold=first, color=MIDNIGHT if first else MEDBLUE)
        arrowhead(H(s, gx - 0.11, gy + gh, gx - 0.11, gy, color=AXIS, w=0.75))
        arrowhead(H(s, gx, gy + gh + 0.11, gx + gw, gy + gh + 0.11, color=AXIS, w=0.75))
        v = cap(s, gx - 0.36 - gh / 2 + 0.11, gy + gh / 2 - 0.11, gh, "VALUE", color=MEDBLUE, align=CEN, h=0.22)
        v.rotation = -90
        cap(s, gx, gy + gh + 0.19, gw, "EFFORT", color=MEDBLUE, align=CEN, h=0.22)
        groups, placed = {}, []
        for num, val, size in pts:
            groups.setdefault((val, size), []).append(num)
        for (val, size), nums in groups.items():
            x, y = pos(val, size, gx, gy, gw, gh, gap)
            x0 = gx + (0 if size in SMALL else cw + gap)
            span = d + STEP * (len(nums) - 1)
            x = min(max(x, x0 + 0.05 + span / 2), x0 + cw - 0.05 - span / 2)   # keep the cluster inside its quadrant
            placed.append((val, nums, x, y, x0, span))
        for val, nums, x, y, x0, span in placed:
            for i, num in enumerate(nums):
                b = dot(s, x - span / 2 + d / 2 + i * STEP, y, d, fill=col, line=WHITE, lw=1.0)
                if len(nums) == 1:
                    label(b, [[(str(num), {"bold": True, "size": 11 if num < 10 else 9, "color": on})]], m=0)
            if len(nums) > 1:
                txt = ", ".join(str(n) for n in nums)
                w = max(0.2 + 0.16 * len(nums), text_width(txt, 10) + 0.1)
                lx = min(max(x - w / 2, x0), x0 + cw - w) if w <= cw else x - w / 2
                # The numbers go above a high-Value cluster and below a low one, unless another circle is there.
                above, below = y - d / 2 - 0.21, y + d / 2
                hit = lambda ly: any(o[2] - o[5] / 2 < lx + w and o[2] + o[5] / 2 > lx and o[3] - d / 2 < ly + 0.2
                                     and o[3] + d / 2 > ly for o in placed if o[1] is not nums)
                first, second = (above, below) if val >= 4 else (below, above)
                T(s, lx, second if hit(first) and not hit(second) else first, w, 0.2, txt, size=10, bold=True,
                  color=MIDNIGHT, align=CEN)
        if hi:
            x, y = pos(hi[0], hi[1], gx, gy, gw, gh, gap, tight=True)
            dot(s, x, y, 0.44, fill=ORANGE)
            s.shapes[-1]._element.spPr.find(qn("a:solidFill"))[0].append(
                etree.fromstring('<a:alpha xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="32000"/>'))
            dot(s, x, y, 0.25, fill=ORANGE, line=WHITE, lw=1.25)

    # ------------------------------------------------------------ cover
    cover = use("cover")
    ttl = cover_title(cover, "%s release review" % area)
    sub = find(cover, "Abhijit")
    retext(sub, "%s release%s" % (release, ", " + month if month else ""))
    ttl.top, sub.top = I(2.86), I(5.32)
    ttl.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM      # the title sits low, on the subtitle

    # ------------------------------------------------------------ strategy: the vision over one card per goal
    s = light([[("Our strategy to ", None), ("realize our vision", ORANGE)]], bg=CLOUD)
    H(s, 0.7, 1.42, 12.66, 1.42, color=ORANGE, w=1.0, alpha=55)
    vtxt = vision_text(data.get("vision"))
    ban = R(s, 0.7, 1.68, 11.96, 0.72, fill=BANNER)
    vshow = vtxt or "[Vision] The vision in one sentence"
    label(ban, [[("VISION     ", {"bold": True, "size": 11, "color": ORANGE, "spc": 1.5}),
                 (vshow, {"size": fit(vshow, 10.1, 0.3, (17, 16, 15, 14, 13), max_lines=1, where="Vision sentence"),
                          "color": MIDNIGHT if vtxt else MEDBLUE})]], align=L, m=0.3)
    PG = 0.115
    PW = (11.96 - PG * (NG - 1)) / NG
    pad, big = 0.2, NG <= 4
    for g in goals:
        x = 0.7 + (g["n"] - 1) * (PW + PG)
        iw = PW - pad - 0.15
        R(s, x, 2.55, PW, 4.40, fill=WHITE)
        R(s, x, 2.55, PW, 0.06, fill=g["col"])
        cap(s, x + pad, 2.88, iw, "PRIORITY %d" % g["n"])
        T(s, x + pad, 3.16, iw, 0.7, g["name"], bold=True, color=MIDNIGHT,
          size=fit(g["name"], iw, 0.79, (20, 18, 16) if big else (16, 15, 14, 13), bold=True, where="Strategy goal name"))
        out = g["outcome"] or NOT_IN_AHA
        T(s, x + pad, 3.95, iw, 1.0, out, color=MEDBLUE,
          size=fit(out, iw, 1.5, (14, 13, 12) if big else (12, 11, 10), where="Goal \"%s\" outcome" % g["name"]))
        H(s, x + pad, 5.60, x + PW - pad, 5.60, color=AXIS, w=0.75, alpha=60)
        cap(s, x + pad, 5.78, iw, "MEASURE")
        ms = g["measure"] or NOT_IN_AHA
        T(s, x + pad, 6.07, iw, 0.75, ms, color=MEDBLUE,
          size=fit(ms, iw, 0.75, (14, 13, 12) if big else (12, 11, 10), where="Goal \"%s\" measure" % g["name"]))

    # ------------------------------------------------------------ how Value and Engineering size are scored
    def scales_slide():
        s = light([[("How we score ", None), ("value and effort", ORANGE)]], bg=CLOUD,
                  sub="PMs score Value for each feature, and engineering sets its size")
        SL["scales"] = s
        x1, w1, gap, top, y0, pitch, pad = 0.7, 7.5, 0.12, 1.80, 3.0, 0.64, 0.3
        x2 = x1 + w1 + gap
        w2 = 12.66 - x2
        ht = y0 + 5 * pitch + 0.1 - top
        frames = ("How much the feature moves the success metric of the goal its initiative supports. Goal priority "
                  "is not part of it, because it is applied when initiatives are ranked.",
                  "Engineering's estimate of the effort, in person weeks.")
        for x, w, col, eb, frame in ((x1, w1, ORANGE, "VALUE", frames[0]), (x2, w2, MEDBLUE, "ENGINEERING SIZE", frames[1])):
            R(s, x, top, w, ht, fill=WHITE)
            R(s, x, top, w, 0.06, fill=col)
            cap(s, x + pad, top + 0.2, w - 2 * pad, eb, color=col)
            T(s, x + pad, top + 0.48, w - 2 * pad, 0.64, frame, color=MEDBLUE,
              size=fit(frame, w - 2 * pad, 0.64, (12, 11), where="Scales slide framing line"))
            for i in range(5):
                H(s, x + pad, y0 + i * pitch, x + w - pad, y0 + i * pitch, color=AXIS, w=0.75, alpha=45)
        tx = x1 + pad + 0.42 + 0.28                      # Value: a numbered circle, light to full orange
        for i, txt in enumerate(P["value_key"]):
            v, y = 5 - i, y0 + i * pitch
            hi_ = v >= HIGH_VALUE
            c = dot(s, x1 + pad + 0.21, y + pitch / 2, 0.42, fill=mix(ORANGE, v / 5.0))
            label(c, [[(str(v), {"bold": True, "size": 15, "color": WHITE if hi_ else MIDNIGHT})]], m=0)
            tw = x1 + w1 - pad - tx
            T(s, tx, y + 0.04, tw, pitch - 0.08, txt, bold=hi_, color=MIDNIGHT, anchor=MID,
              size=fit(txt, tw, pitch - 0.08, (12, 11), bold=hi_, max_lines=2, where="Value key for %d" % v))
        cw = [0.74, 0.68, 0.62, 0.56, 0.50]              # size: a chip that grows wider and darker to XL
        shade = [1.0, 0.75, 0.5, 0.3, 0.15]
        tx = x2 + pad + cw[0] + 0.3
        for i, txt in enumerate(P["size_key"]):
            z, y = SIZES[4 - i], y0 + i * pitch
            hi_ = z not in SMALL
            c = rr(s, x2 + pad, y + pitch / 2 - 0.16, cw[i], 0.32, fill=mix(MEDBLUE, shade[i]), adj=0.3)
            label(c, [[(z, {"bold": True, "size": 13, "color": WHITE if hi_ else MIDNIGHT})]], m=0)
            tw = x2 + w2 - pad - tx
            T(s, tx, y + 0.04, tw, pitch - 0.08, txt, bold=hi_, color=MIDNIGHT, anchor=MID,
              size=fit(txt, tw, pitch - 0.08, (12, 11), bold=hi_, max_lines=2, where="Size key for %s" % z))
        T(s, x1, top + ht + 0.16, 11.9, 0.3, threshold_line(), size=12, color=MEDBLUE)
        own = P["own_keys"]
        notes(s, ["How Value (1 to 5) and Engineering size (XS to XL) are scored.",
                  "The definitions of %s come from release.json." % " and ".join(
                      {"value_key": "Value", "size_key": "Engineering size"}[f] for f in own) if own
                  else "These are the standard definitions.", threshold_line()])

    scales_slide()

    # ------------------------------------------------------------ the ranking, drawn before and after the initiative pages
    per = 1.7 / 5                                                         # bar inches per point of average Value

    def ranking_slides(first):
        pages = [ranked[i:i + ROWS_PER_RANK_SLIDE] for i in range(0, NR, ROWS_PER_RANK_SLIDE)] or [[]]
        for pi, page in enumerate(pages):
            sub = "Ranked by goal priority, then by the average Value of each initiative's features"
            if len(pages) > 1:
                sub += "  (%d of %d)" % (pi + 1, len(pages))
            s = light([[(plural(NR, "initiative") + " ", None), ("in proposed rank order", ORANGE)]], sub=sub, bg=CLOUD)
            if first and pi == 0:
                SL["rank"] = s
            H(s, 0.7, 1.80, 12.66, 1.80, color=ORANGE, w=1.0, alpha=70)
            cap(s, 0.7, 2.0, 2.6, "GOAL, BY PRIORITY")
            cap(s, 3.2, 2.0, 0.8, "RANK")
            cap(s, 4.05, 2.0, 3.0, "INITIATIVE")
            cap(s, 8.0, 2.0, 1.3, "FEATURES", align=CEN)
            cap(s, 9.5, 2.0, 2.0, "AVERAGE VALUE")
            y0, pitch = 2.36, 0.35
            for r, it in enumerate(page):
                g = it["goal"]
                y = y0 + r * pitch
                lead = r == 0 or page[r - 1]["goal"] is not g
                if lead:
                    H(s, 0.7, y, 12.66, y, color=AXIS, w=0.75, alpha=60)
                if r:
                    H(s, 3.2, y, 12.66, y, color=AXIS, w=0.75, alpha=45)
                if lead:
                    n = sum(1 for z in page if z["goal"] is g)
                    R(s, 0.7, y + 0.03, 0.04, n * pitch - 0.06, fill=g["col"])
                    # The goal name wraps under itself when its group has the rows for it.
                    glab = "%d   %s" % (g["n"], g["name"])
                    two = n > 1 and text_width(glab, 12) > 2.3
                    # Two lines start where one line would, so every goal has the same top padding.
                    T(s, 0.86, y + (0.075 if two else 0), 2.3, pitch, cut(glab, 2.3, 12, 2, True) if two else shorten(glab, 2.3, 12),
                      size=12, bold=True, color=g["ink"], anchor=MSO_ANCHOR.TOP if two else MID)
                c = R(s, 3.2, y + 0.05, 0.30, 0.24, fill=g["col"])
                label(c, [[(str(it["rank"]), {"bold": True, "size": 11, "color": g["on"]})]], m=0)
                nsz = next((z for z in (12, 11) if text_width(it["name"], z) <= 3.9), 11)
                jump(T(s, 4.05, y, 3.9, pitch, shorten(it["name"], 3.9, nsz), size=nsz, bold=True, color=MIDNIGHT,
                       anchor=MID), ("init", it["rank"]))
                T(s, 8.0, y, 1.3, pitch, str(len(it["feats"])), size=12, color=MIDNIGHT, anchor=MID, align=CEN)
                bw = (it["avg"] or 0) * per
                if bw:
                    R(s, 9.5, y + 0.12, bw, 0.11, fill=g["col"])
                runs = [(avg_text(it), {"bold": True, "size": 13, "color": MIDNIGHT})] if it["scored"] else []
                if it["scored"] < len(it["feats"]):
                    runs.append(("%s%d of %d scored" % ("   " if runs else "", it["scored"], len(it["feats"])), {"size": 11, "color": MEDBLUE}))
                T(s, 9.5 + bw + (0.06 if bw else 0), y, 2.4, pitch, [runs], color=MIDNIGHT, anchor=MID)
            yb = y0 + len(page) * pitch
            H(s, 0.7, yb, 12.66, yb, color=AXIS, w=0.75, alpha=60)
            H(s, 3.2, yb, 12.66, yb, color=AXIS, w=0.75, alpha=45)
            T(s, 0.7, 6.68, 11.9, 0.3, "Average Value is the mean Value of the features scored in Aha!, and “4 of 5 scored” "
              "marks an initiative with unscored features. Select an initiative to open its page.", size=11, color=MEDBLUE)

    ranking_slides(True)

    # ------------------------------------------------------------ every sized feature on one 2x2, colored by goal
    def release_matrix():
        on = [(it["goal"], f) for it in inits for f in it["feats"] if f["quadrant"] is not None]
        off = [f for it in inits for f in it["feats"] if f["quadrant"] is None]
        nf = P["nf"]
        s = light([[("Every sized feature by ", None), ("value and effort", ORANGE)]], bg=CLOUD,
                  sub="%d of the %s planned for %s. Features with the same score sit on the same spot"
                      % (len(on), plural(nf, "feature"), release))
        SL["matrix"] = s
        gx, gy, col, row, gap, d = 1.35, 2.0, 1.5, 0.84, 0.07, 0.3
        lw, th = 3 * col, 2 * row                       # the left quadrants hold XS, S, M; the top ones 5 and 4
        gw, gh = 5 * col + gap, 5 * row + gap
        cx = {z: gx + (i + 0.5) * col + (gap if i > 2 else 0) for i, z in enumerate(SIZES)}
        cy = {v: gy + (5 - v + 0.5) * row + (gap if v < 4 else 0) for v in range(1, 6)}
        for nm, qx, qy, qw, qh in (("Quick wins", gx, gy, lw, th), ("Big bets", gx + lw + gap, gy, 2 * col, th),
                                   ("Fill-ins", gx, gy + th + gap, lw, 3 * row),
                                   ("Reconsider", gx + lw + gap, gy + th + gap, 2 * col, 3 * row)):
            first = nm == "Quick wins"
            R(s, qx, qy, qw, qh, fill=mix(ORANGE, 0.12) if first else mix(MEDBLUE, 0.09))
            T(s, qx + 0.1, qy + 0.07, 1.5, 0.25, nm, size=11, bold=first, color=MIDNIGHT if first else MEDBLUE)
        for z in SIZES:
            H(s, cx[z], gy, cx[z], gy + gh, color=AXIS, w=0.5, alpha=35, dashed=True)
            T(s, cx[z] - 0.4, gy + gh + 0.06, 0.8, 0.25, z, size=12, bold=True, color=MIDNIGHT, align=CEN)
        for v in range(1, 6):
            H(s, gx, cy[v], gx + gw, cy[v], color=AXIS, w=0.5, alpha=35, dashed=True)
            T(s, gx - 0.4, cy[v] - 0.125, 0.3, 0.25, str(v), size=12, bold=True, color=MIDNIGHT, align=RT, anchor=MID)
        vv = cap(s, 0.57 - gh / 2, gy + gh / 2 - 0.11, gh, "VALUE", align=CEN, h=0.22)
        vv.rotation = -90
        cap(s, gx, gy + gh + 0.36, gw, "EFFORT  (ENGINEERING SIZE)", align=CEN, h=0.22)
        spots = {}
        for g, f in on:                                 # inits is in rank order, so each spot stacks by goal priority
            spots.setdefault((f["value"], f["size"]), []).append(g)
        for (v, z), gs in spots.items():
            n = len(gs)
            step = min(STEP, (col - d - 0.1) / max(n - 1, 1))      # a crowded spot stays inside its column
            x0 = cx[z] - (d + step * (n - 1)) / 2 + d / 2
            for i, g in enumerate(gs):
                dot(s, x0 + i * step, cy[v], d, fill=g["col"], line=WHITE, lw=1.0)
            if n > 1:                                   # the count sits above a high-Value spot and below a low one
                T(s, cx[z] - col / 2, cy[v] - d / 2 - 0.27 if v >= 4 else cy[v] + d / 2 + 0.03, col, 0.22,
                  plural(n, "feature"), size=11, bold=True, color=MIDNIGHT, align=CEN)
        # Right: the goals in priority order, and what the chart leaves out.
        lx = 9.45
        cap(s, lx, 2.0, 3.2, "GOAL, BY PRIORITY")
        keys = [g for g in goals if any(x is g for x, _ in on)]
        if any(x is P["nogoal"] for x, _ in on):
            keys.append(P["nogoal"])
        pitch = min(0.38, 2.0 / max(len(keys), 1))
        for i, g in enumerate(keys):
            y = 2.47 + i * pitch
            dot(s, lx + 0.12, y, 0.22, fill=g["col"], line=WHITE, lw=1.0)
            head = "%d  " % g["n"] if g["n"] else ""
            T(s, lx + 0.34, y - 0.15, 2.9, 0.3, shorten(head + g["name"], 2.85, 13), size=13, bold=True,
              color=MIDNIGHT, anchor=MID)
        if off:
            no_v, no_z = any(f["value"] is None for f in off), any(f["size"] is None for f in off)
            what = "Value or Engineering size" if no_v and no_z else "Value" if no_v else "Engineering size"
            R(s, lx, 4.56, 3.2, 1.95, fill=WHITE)
            R(s, lx, 4.56, 0.06, 1.95, fill=ORANGE)
            cap(s, lx + 0.3, 4.74, 2.8, "NOT ON THIS CHART YET", color=ORANGE)
            T(s, lx + 0.3, 5.02, 2.8, 0.75, [[(str(len(off)), {"bold": True, "size": 40, "color": MIDNIGHT}),
                                              ("  of %s" % plural(nf, "feature"), {"size": 16, "color": MIDNIGHT})]],
              color=MIDNIGHT, anchor=MSO_ANCHOR.BOTTOM)
            T(s, lx + 0.3, 5.84, 2.75, 0.5, "%s no %s yet, so this is not the whole release."
              % ("has" if len(off) == 1 else "have", what), size=12, color=MEDBLUE)
        notes(s, ["Every feature with a Value and an Engineering size: %d of %d." % (len(on), nf),
                  off and "%d not on the chart: %s." % (len(off), ", ".join(f["id"] or f["name"] for f in off))])

    release_matrix()

    # ------------------------------------------------------------ initiative pages
    def initiative_slide(it, cards, rows, tight, part, parts):
        g = it["goal"]
        name = it["name"]
        ttl, tsz = title_for(name, it["title"], 8.5, "Initiative \"%s\"" % name, INIT_TITLE)
        s = light(ttl, size=tsz, bg=CLOUD)
        top_title(s, I(0.97), I(0.70), I(8.6), I(0.7))
        if part == 1:
            SL[("init", it["rank"])] = s
        back(s, R(s, 0, 0, 0.5, 7.5, fill=g["col"]))
        band = T(s, -2.35, 3.60, 5.2, 0.3, [[("GOAL %d    " % g["n"], {"bold": True}), (g["name"].upper(), {})]],
                 size=11, color=g["on"], spacing=1.5, align=CEN, anchor=MID)      # centred across the band
        band.rotation = -90
        cap(s, 1.0, 0.44, 4.0, "INITIATIVE" + (", PART %d OF %d" % (part, parts) if parts > 1 else ""), color=ORANGE)
        out = it["outcome"] or NOT_IN_AHA
        shown = cut(out, 8.4, 14, 2)
        if shown != out:
            warn("Initiative \"%s\": its outcome is cut to two lines on its page" % name)
        T(s, 1.0, 1.40, 8.4, 0.5, shown, size=14, color=MIDNIGHT if it["outcome"] else MEDBLUE)
        T(s, 9.6, 0.28, 3.05, 1.0, [[("RANK   ", {"bold": True, "size": 11, "color": MEDBLUE, "spc": 1.5}),
                                     (str(it["rank"]), {"bold": True, "size": 54, "color": ORANGE}),
                                     ("  of %d" % NR, {"size": 16, "color": MEDBLUE})]], align=RT, color=MIDNIGHT)
        T(s, 9.6, 1.40, 3.05, 0.3, [[("AVERAGE VALUE   ", {"bold": True, "size": 11, "color": MEDBLUE, "spc": 1.5}),
                                     (avg_text(it), {"bold": True, "size": 16, "color": MIDNIGHT})]], align=RT, color=MIDNIGHT)
        H(s, 1.0, 2.06, 12.65, 2.06, color=AXIS, w=0.75, alpha=60)
        pitch, ch = TIGHT_CARD_BOX if tight else CARD_BOX
        cy = 0.97 - (CARD_BOX[1] - ch)                # the Value, size and PM owner line keeps its distance from the card's foot
        for i, f in enumerate(cards):
            C = ROWS_TOP + i * pitch
            placed = f["quadrant"] is not None
            box(s, I(1.0), I(C), I(8.55), I(ch), style="light", fill=WHITE, adj=0.10)
            b = dot(s, 1.41, C + ch / 2, 0.42, fill=g["col"] if placed else WHITE, line=None if placed else AXIS, lw=0.75)
            label(b, [[(str(f["k"]), {"bold": True, "size": 15, "color": g["on"] if placed else MEDBLUE})]], m=0)
            # The name on one line at 13 or 12pt, else on two lines with the description moved down.
            fname, where = f["name"], "Feature %s on its initiative page" % f["id"]
            if lines_needed(fname, 7.6, 13, True) > 2 and f["title"]:
                fname = f["title"]
            nsz = 13 if len(fname) <= 72 else 12 if len(fname) <= 84 else None    # one line, as the approved deck sizes it
            two = nsz is None
            if two:
                nsz = 13
                if lines_needed(fname, 7.6, 13, True) > 2:
                    warn("%s: name cut to two lines. Add a short \"title\" in release.json" % where)
                    fname = cut(fname, 7.6, 13, 2, True)
            jump(T(s, 1.80, C + (0.06 if two else 0.10), 7.6, 0.44 if two else 0.28, fname, size=nsz, bold=True, color=MIDNIGHT),
                 ("feat", f["order"]))
            desc = f["solution"] or NOT_IN_PRD
            T(s, 1.80, C + (0.53 if two else 0.41), 7.6, 0.4 if two else 0.52, cut(desc, 7.6, 11, 2), size=11,
              color=MIDNIGHT if f["solution"] else MEDBLUE)
            # Labels, chips and values share one box and sit on its middle, so the row reads level.
            if f["value"] is None:
                T(s, 1.80, C + cy, 1.1, 0.24, "No Value", size=11, bold=True, color=ORANGE, anchor=MID)
            else:
                cap(s, 1.80, C + cy, 0.6, "VALUE", size=10, h=0.24, anchor=MID)
                label(rr(s, 2.40, C + cy, 0.44, 0.24, fill=g["tint"], adj=0.3),
                      [[(str(f["value"]), {"bold": True, "size": 11, "color": MIDNIGHT})]], m=0)
            if f["size"] is None:
                T(s, 3.10, C + cy, 0.9, 0.24, "No size", size=11, bold=True, color=ORANGE, anchor=MID)
            else:
                cap(s, 3.10, C + cy, 0.45, "SIZE", size=10, h=0.24, anchor=MID)
                label(rr(s, 3.53, C + cy, 0.44, 0.24, fill=g["tint"], adj=0.3),
                      [[(f["size"], {"bold": True, "size": 11, "color": MIDNIGHT})]], m=0)
            cap(s, 4.25, C + cy, 1.1, "PM OWNER", size=10, h=0.24, anchor=MID)
            T(s, 5.30, C + cy, 2.5, 0.24, shorten(f["pm"] or NOT_IN_AHA, 2.5, 11, False), size=11, color=MEDBLUE, anchor=MID)
        # Compact rows under the cards: number, name, Value and size. No header.
        ry = ROWS_TOP + (len(cards) - 1) * pitch + ch + ROW_GAP if cards else ROWS_TOP
        for i, f in enumerate(rows):
            y = ry + i * ROW_H
            placed = f["quadrant"] is not None
            H(s, 1.0, y, 9.55, y, color=AXIS, w=0.75, alpha=45)
            b = dot(s, 1.41, y + ROW_H / 2, 0.21, fill=g["col"] if placed else WHITE, line=None if placed else AXIS, lw=0.75)
            label(b, [[(str(f["k"]), {"bold": True, "size": 9 if f["k"] < 10 else 8, "color": g["on"] if placed else MEDBLUE})]], m=0)
            jump(T(s, 1.80, y, 4.75, ROW_H, shorten(f["name"], 4.7, 12), size=12, bold=True, color=MIDNIGHT, anchor=MID),
                 ("feat", f["order"]))
            cap(s, 6.70, y, 0.6, "VALUE", size=10, h=ROW_H, anchor=MID)
            if f["value"] is None:
                T(s, 7.30, y, 0.8, ROW_H, "No Value", size=11, bold=True, color=ORANGE, anchor=MID)
            else:
                label(rr(s, 7.30, y + 0.03, 0.44, ROW_H - 0.06, fill=g["tint"], adj=0.3),
                      [[(str(f["value"]), {"bold": True, "size": 11, "color": MIDNIGHT})]], m=0)
            cap(s, 8.20, y, 0.45, "SIZE", size=10, h=ROW_H, anchor=MID)
            if f["size"] is None:
                T(s, 8.63, y, 0.8, ROW_H, "No size", size=11, bold=True, color=ORANGE, anchor=MID)
            else:
                label(rr(s, 8.63, y + 0.03, 0.44, ROW_H - 0.06, fill=g["tint"], adj=0.3),
                      [[(f["size"], {"bold": True, "size": 11, "color": MIDNIGHT})]], m=0)
        if rows:
            H(s, 1.0, ry + len(rows) * ROW_H, 9.55, ry + len(rows) * ROW_H, color=AXIS, w=0.75, alpha=45)
        box(s, I(9.8), I(2.28), I(2.86), I(3.30), style="light", fill=WHITE, adj=0.05)
        cap(s, 10.02, 2.47, 2.4, "PRIORITIZATION")
        matrix(s, 10.3, 2.83, 2.12, 2.12, [(f["k"], f["value"], f["size"]) for f in it["feats"] if f["quadrant"] is not None],
               col=g["col"], on=g["on"], d=0.27)
        if not any(f["quadrant"] is not None for f in it["feats"]):
            c = rr(s, 10.41, 4.38, 1.9, 0.30, fill=WHITE, line=AXIS, adj=0.5)
            label(c, [[("Not on the 2x2 yet", {"bold": True, "size": 11, "color": MEDBLUE})]], m=0.03)
        box(s, I(9.8), I(5.72), I(2.86), I(0.86), style="light", fill=mix(g["col"], 0.105), adj=0.12)
        cap(s, 10.02, 5.81, 2.6, "GOAL MEASURE")
        ms = g["measure"] or NOT_IN_AHA
        T(s, 10.02, 6.05, 2.5, 0.5, cut(ms, 2.5, 10, 3), color=MIDNIGHT if g["measure"] else MEDBLUE,
          size=fit(cut(ms, 2.5, 10, 3), 2.5, 0.5, (11, 10), max_lines=3, where="Goal \"%s\" measure on an initiative page" % g["name"]))
        link(s, it["url"], "Open the initiative record", x=1.0)
        jump(under(s, 9.65, "Back to the ranking", align=RT), "rank")
        notes(s, ["Initiative: %s" % name, it["id"] and "Aha! record: %s" % it["id"],
                  ttl != name and "Full name: %s" % name,
                  "Rank %d of %d, average Value %s" % (it["rank"], NR, avg_text(it)),
                  "Goal: %s" % g["name"]])
        return s

    for it in ranked:
        pages = init_pages(it["feats"], P["low_value_display"])
        for pi, (cards, rows, tight) in enumerate(pages, 1):
            initiative_slide(it, cards, rows, tight, pi, len(pages))

    ranking_slides(False)

    # ------------------------------------------------------------ the Aha! fix list, only when something is missing
    unplotted = P["unplotted"]

    def fix_row(s, x, y, it, f):
        dot(s, x + 0.095, y + 0.125, 0.11, fill=it["goal"]["col"])
        nm = f["name"] if len(f["name"]) <= 40 else f["name"][:39].rstrip() + "…"
        jump(T(s, x + 0.27, y, 3.3, 0.25, nm, size=11, bold=True, color=MIDNIGHT),
             ("feat", f["order"]))
        what = needs(f)
        T(s, x + 3.55, y, 1.3, 0.25, what, size=11, color=MEDBLUE if what == "Size" else ORANGE)
        T(s, x + 4.95, y, 1.0, 0.25, (f["pm"] or NOT_IN_AHA).split()[0] if f["pm"] else NOT_IN_AHA, size=11, color=MEDBLUE)

    def fixlist_slides():
        bits = []
        if unranked:
            real = [it for it in unranked if it["real"]]
            loose = sum(len(it["feats"]) for it in unranked if not it["real"])
            if real:
                bits.append("%s with no current goal %s not ranked" % (plural(len(real), "initiative"), "is" if len(real) == 1 else "are"))
            if loose:
                bits.append("%s no initiative" % plural(loose, "feature has", "features have"))
        if unplotted:
            bits.append("%d of %d features are not on the 2x2 yet" % (len(unplotted), P["nf"]))
        sub = ", and ".join(bits) if len(bits) < 3 else "%s, %s, and %s" % tuple(bits)
        sub = sub[0].upper() + sub[1:] if sub[0].isalpha() else sub
        s = light([[("Aha! fix list: ", None), ("what the ranking leaves out", ORANGE)]], sub=sub, bg=CLOUD)
        SL["fix"] = s
        # Left, top: what is not ranked.
        ycards = 1.86
        if unranked:
            cap(s, 0.7, 1.86, 3.8, "NOT RANKED: NO CURRENT GOAL")
            cap(s, 4.55, 1.86, 1.0, "FEATURES", align=CEN)
            shown = unranked[:4]
            for i, it in enumerate(shown):
                y = 2.14 + i * 0.70
                rr(s, 0.7, y, 5.6, 0.62, fill=WHITE, adj=0.12)
                nm = T(s, 0.9, y + 0.05, 3.6, 0.28, shorten(it["name"], 3.6, 13), size=13, bold=True, color=MIDNIGHT)
                if it["url"]:
                    nm.text_frame.paragraphs[0].runs[0].hyperlink.address = it["url"]
                    nm.text_frame.paragraphs[0].runs[0].font.color.rgb = MIDNIGHT
                why = ("Not linked to an initiative in Aha!" if not it["real"] else
                       "Its goal in Aha! is “%s”" % it["goal_name"] if it["goal_name"] else "No current goal in Aha!")
                T(s, 0.9, y + 0.31, 3.7, 0.28, why if len(why) <= 60 else why[:59].rstrip() + "…", size=11, color=MEDBLUE)
                T(s, 4.55, y, 1.0, 0.62, str(len(it["feats"])), size=15, bold=True, color=MIDNIGHT, anchor=MID, align=CEN)
                op = jump(under(s, 5.45, "Open", y=y, w=0.8), ("feat", it["feats"][0]["order"]))
                op.height = I(0.62); op.text_frame.vertical_anchor = MID
            ycards = 2.14 + len(shown) * 0.70
            if len(unranked) > 4:
                T(s, 0.7, ycards, 5.6, 0.25, "And %d more, listed in the gaps file" % (len(unranked) - 4), size=11, color=MEDBLUE)
                ycards += 0.3
            ycards += 0.15
        # Left, bottom: missing scores by PM owner, sitting on the footer.
        pms = P["pms"]
        room = int((6.84 - ycards - 0.56) / 0.29)
        shown = pms[:max(room, 1)]
        y = max(ycards, 6.84 - 0.56 - len(shown) * 0.29)
        cap(s, 0.7, y, 5.6, "MISSING SCORES, BY PM OWNER")
        for x, w, lab in ((3.0, 1.0, "FEATURES"), (4.0, 1.1, "NO VALUE"), (5.1, 1.1, "NO SIZE")):
            cap(s, x, y + 0.30, w, lab, size=10, align=CEN)
        for i, p in enumerate(shown):
            yy = y + 0.56 + i * 0.29
            T(s, 0.9, yy, 2.2, 0.27, shorten(p["name"], 2.1, 12), size=12, bold=True, color=MIDNIGHT)
            for x, w, n, flag in ((3.0, 1.0, p["n"], False), (4.0, 1.1, p["no_value"], True), (5.1, 1.1, p["no_size"], True)):
                hot = flag and n
                T(s, x, yy, w, 0.27, str(n), size=12, bold=bool(hot), color=ORANGE if hot else MIDNIGHT, align=CEN)
        if len(pms) > len(shown):
            warn("The fix list shows %d of %d PM owners; the rest are in the gaps file" % (len(shown), len(pms)))
        # Right: every feature that is not on the 2x2. Past one column the list
        # runs on to more slides, two columns each.
        N = ROWS_PER_FIX_COLUMN
        if unplotted:
            cap(s, 6.75, 1.86, 5.9, "NOT ON THE 2X2 YET: %s" % plural(len(unplotted), "FEATURE", "FEATURES"))
            for i, (it, f) in enumerate(unplotted[:N]):
                fix_row(s, 6.75, 2.12 + i * 0.26, it, f)
        jump(under(s, 9.65, "Back to the ranking", align=RT), "rank")
        rest = unplotted[N:]
        pages = [rest[i:i + 2 * N] for i in range(0, len(rest), 2 * N)]
        for pi, page in enumerate(pages):
            s = light([[("Aha! fix list: ", None), ("what the ranking leaves out", ORANGE)]], bg=CLOUD,
                      sub="Features that are not on the 2x2 yet, continued  (%d of %d)" % (pi + 2, len(pages) + 1))
            for i, (it, f) in enumerate(page):
                fix_row(s, 0.7 if i < N else 6.75, 2.12 + (i % N) * 0.26, it, f)
            jump(under(s, 9.65, "Back to the ranking", align=RT), "rank")

    if unranked or unplotted:
        fixlist_slides()

    # ------------------------------------------------------------ one slide per feature
    PX, PWD = 8.72, 3.94

    def feature_slide(it, f):
        g = it["goal"]
        n = len(it["feats"])
        ttl, tsz = title_for(f["name"], f["title"], 8.9, "Feature %s" % f["id"], FEAT_TITLE, two=True)
        s = light(ttl, size=tsz, bg=CLOUD)
        top_title(s, I(0.67), I(0.78), I(9.0), I(0.7))
        SL[("feat", f["order"])] = s
        crumb(s, it, "FEATURE", stop=9.4)
        placed = f["quadrant"] is not None
        if placed:
            T(s, 9.1, 0.62, 3.55, 0.8, [[("RANK IN INITIATIVE   ", {"bold": True, "size": 11, "color": MEDBLUE, "spc": 1.5}),
                                         (str(f["k"]), {"bold": True, "size": 40, "color": MIDNIGHT}),
                                         ("  of %d" % n, {"size": 16, "color": MEDBLUE})]], align=RT, color=MIDNIGHT)
        else:
            need = {"Value and size": "Value and Engineering size", "Value": "Value", "Size": "Engineering size"}[needs(f)]
            T(s, 9.1, 0.92, 3.55, 0.6, [[("NOT ON THE 2X2 YET", {"bold": True, "size": 11, "color": ORANGE, "spc": 1.5})],
                                        [("needs " + need, {"size": 12, "color": MEDBLUE})]], align=RT, color=MIDNIGHT)
        blocks = [("PROBLEM", MIDNIGHT, WHITE, 1.75, (15, 14, 13, 12), f["problem"]),
                  ("SOLUTION", g["col"], WHITE, 3.42, (15, 14, 13, 12), f["solution"]),
                  ("EVIDENCE", MEDBLUE, CLOUD, 5.09, (14, 13, 12, 11), f["evidence"])]
        for nm, ink, fill, y, sizes, body in blocks:
            box(s, I(0.7), I(y), I(7.72), I(1.55), style="light", fill=fill, adj=0.07)
            R(s, 0.98, y + 0.27, 0.07, 0.2, fill=ink)
            cap(s, 1.15, y + 0.26, 3.0, nm, color=MIDNIGHT)
            if body:
                T(s, 0.98, y + 0.6, 7.15, 0.85, body, color=MIDNIGHT,
                  size=fit(body, 7.15, 0.85, sizes, where="Feature %s %s" % (f["id"], nm.lower())))
            else:
                missing(s, 0.98, y + 0.6, 7.15, 0.85, NOT_IN_PRD, sizes[0])
        link(s, f["url"], "Open the feature record")
        if it["rank"]:
            jump(under(s, 9.65, "Back to the initiative", align=RT), ("init", it["rank"]))
        else:
            jump(under(s, 9.65, "Back to the fix list", align=RT), "fix")
        box(s, I(PX), I(1.75), I(PWD), I(4.89), style="light", fill=WHITE, adj=0.04)
        cap(s, PX + 0.3, 1.97, 3.0, "PRIORITIZATION")
        matrix(s, PX + 0.62, 2.33, PWD - 0.92, 1.6, [], hi=(f["value"], f["size"]) if placed else None,
               col=g["col"], on=g["on"], tint=mix(g["col"], 0.16))
        if not placed:
            c = rr(s, 9.90, 3.46, 1.9, 0.30, fill=WHITE, line=AXIS, adj=0.5)
            label(c, [[("Not on the 2x2 yet", {"bold": True, "size": 11, "color": MEDBLUE})]], m=0.03)
        H(s, PX + 0.3, 4.52, PX + PWD - 0.3, 4.52, color=AXIS, w=0.75, alpha=60)
        fx, fy, fp = PX + 0.3, 4.72, 0.37
        for i, lab in enumerate(["PRODUCT", "PERSONA", "PM OWNER", "VALUE", "ENG SIZE"]):
            cap(s, fx, fy + i * fp + 0.03, 1.3, lab)
        vx = fx + 1.35
        for i, key in enumerate(("product", "persona", "pm")):
            val = f[key] or NOT_IN_AHA
            if f[key]:
                sz = 13 if len(val) <= 22 else 12 if len(val) <= 26 else 11 if len(val) <= 30 else 10
                T(s, vx, fy + i * fp, 2.2, 0.26, shorten(val, 2.2, sz, False), size=sz, bold=True, color=MIDNIGHT)
            else:
                missing(s, vx, fy + i * fp, 2.2, 0.26, val, 13)
        if f["value"]:
            for j in range(5):
                sel = j + 1 == f["value"]
                c = dot(s, vx + 0.135 + j * 0.418, fy + 3 * fp + 0.135, 0.27, fill=g["col"] if sel else None,
                        line=None if sel else AXIS, lw=0.75)
                label(c, [[(str(j + 1), {"bold": sel, "size": 11, "color": g["on"] if sel else MEDBLUE})]], m=0)
        else:
            missing(s, vx, fy + 3 * fp, 2.2, 0.26, NOT_IN_AHA, 13)
        if f["size"]:
            for j, z in enumerate(SIZES):
                sel = z == f["size"]
                c = rr(s, vx + j * 0.42 - 0.07, fy + 4 * fp, 0.4, 0.26, fill=g["col"] if sel else None, adj=0.3)
                label(c, [[(z, {"bold": sel, "size": 11, "color": g["on"] if sel else MEDBLUE})]], m=0)
        else:
            missing(s, vx, fy + 4 * fp, 2.2, 0.26, NOT_IN_AHA, 13)
        notes(s, ["Feature: %s" % f["name"], f["id"] and "Aha! record: %s" % f["id"],
                  "Initiative: %s" % it["name"], "Goal: %s" % g["name"],
                  placed and "2x2: %s, Value %d, size %s" % (QUADRANTS[f["quadrant"]], f["value"], f["size"])])
        return s

    drawn = 0
    for it in inits:
        for f in it["feats"]:
            feature_slide(it, f)
            drawn += 1
    assert drawn == P["nf"] == sum(len(it["feats"]) for it in ranked) + sum(len(it["feats"]) for it in unranked)

    # ------------------------------------------------------------ last: how the 2x2 and the ranking work
    s = light([[("Features rank on ", None), ("value against effort", ORANGE)]], bg=CLOUD,
              sub="How every feature lands on the 2x2 and gets its rank within an initiative", subw=9.3)
    gx, gy, cw, ch, gap = 1.75, 1.95, 2.75, 1.95, 0.08
    cells = [("1", "Quick wins", "High value, low effort", 0, 0), ("2", "Big bets", "High value, high effort", 1, 0),
             ("3", "Fill-ins", "Low value, low effort", 0, 1), ("4", "Reconsider", "Low value, high effort", 1, 1)]
    for num, nm, d_, cx, cy in cells:
        x, y = gx + cx * (cw + gap), gy + cy * (ch + gap)
        first, last = num == "1", num == "4"
        R(s, x, y, cw, ch, fill=MIDNIGHT if last else WHITE, line=ORANGE if first else None, lw=2.25)
        T(s, x + 0.25, y + 0.2, 0.8, 0.8, num, size=44, bold=True, color=ORANGE if first else (WHITE if last else MEDBLUE))
        T(s, x + 0.25, y + 1.08, cw - 0.4, 0.75, [[(nm, {"bold": True, "size": 18, "color": WHITE if last else MIDNIGHT})],
                                                  [(d_, {"size": 13, "color": TINT if last else MEDBLUE})]], after=2)
    gw, gh = 2 * cw + gap, 2 * ch + gap
    arrowhead(H(s, gx - 0.15, gy + gh, gx - 0.15, gy - 0.05, color=MIDNIGHT, w=1.25))
    arrowhead(H(s, gx, gy + gh + 0.15, gx + gw + 0.05, gy + gh + 0.15, color=MIDNIGHT, w=1.25))
    T(s, gx - 1.0, gy, 0.75, ch, "4 or 5", size=12, color=MEDBLUE, align=RT, anchor=MID)
    T(s, gx - 1.0, gy + ch + gap, 0.75, ch, "1 to 3", size=12, color=MEDBLUE, align=RT, anchor=MID)
    vv = cap(s, 0.72 - gh / 2 + 0.11, gy + gh / 2 - 0.11, gh, "VALUE", align=CEN, h=0.22); vv.rotation = -90
    T(s, gx, gy + gh + 0.22, cw, 0.25, "XS, S, or M", size=12, color=MEDBLUE, align=CEN)
    T(s, gx + cw + gap, gy + gh + 0.22, cw, 0.25, "L or XL", size=12, color=MEDBLUE, align=CEN)
    cap(s, gx, gy + gh + 0.5, gw, "EFFORT", align=CEN)
    rx = 8.35
    BOXLINE = RGBColor(0x92, 0xA2, 0xBF)
    cap(s, rx, 2.0, 4.3, "VALUE, SCORED BY THE PM")
    for j in range(5):
        hi_ = j >= 3
        c = R(s, rx + j * 0.62, 2.35, 0.5, 0.5, fill=MIDNIGHT if hi_ else WHITE, line=None if hi_ else BOXLINE)
        label(c, [[(str(j + 1), {"bold": True, "size": 14, "color": WHITE if hi_ else MIDNIGHT})]], m=0)
    T(s, rx + 3.3, 2.35, 1.0, 0.5, "4 and 5 are high", size=12, color=MEDBLUE, anchor=MID)
    cap(s, rx, 3.25, 4.3, "EFFORT, SIZED BY ENGINEERING")
    for j, z in enumerate(SIZES):
        hi_ = j >= 3
        c = R(s, rx + j * 0.62, 3.6, 0.5, 0.5, fill=MIDNIGHT if hi_ else WHITE, line=None if hi_ else BOXLINE)
        label(c, [[(z, {"bold": True, "size": 14, "color": WHITE if hi_ else MIDNIGHT})]], m=0)
    T(s, rx + 3.3, 3.6, 1.0, 0.5, "L and XL are high", size=12, color=MEDBLUE, anchor=MID)
    cap(s, rx, 4.5, 4.3, "HOW INITIATIVES RANK")
    T(s, rx, 4.85, 4.2, 0.6, "Goal priority comes first. Within a goal, the initiative with the higher average "
      "feature Value ranks higher.", size=13, color=MIDNIGHT)
    cap(s, rx, 5.75, 4.3, "FEATURES SCORED THE SAME")
    for i in range(3):
        dot(s, rx + 0.135 + i * STEP, 6.165, 0.25, fill=MIDNIGHT, line=WHITE, lw=1.0)
    T(s, rx - 0.05, 6.30, 0.6, 0.2, "1, 2, 3", size=10, bold=True, color=MIDNIGHT, align=CEN)
    T(s, rx + 0.75, 6.02, 3.5, 0.5, "Features with the same Value and size overlap on the 2x2, with their numbers "
      "beside the circles.", size=12, color=MIDNIGHT)

    for sh, key in JUMPS:                # every slide exists now: point the links at their slides
        if key in SL:
            sh.click_action.target_slide = SL[key]
    for sl in DECK:                      # no theme shadow on any drawn shape
        for e in sl._element.iter(qn("a:effectRef")):
            e.set("idx", "0")
    save(path)
    return len(DECK)


# ---------------------------------------------------------------- render
def tool(name):
    """A command on PATH, or in the Homebrew folders a non-login shell may leave off PATH."""
    return shutil.which(name) or next((p for p in ("/opt/homebrew/bin/" + name, "/usr/local/bin/" + name)
                                       if os.path.exists(p)), None)

def render(pptx):
    """PDF beside the deck and a contact sheet, when LibreOffice and poppler are installed."""
    soffice = tool("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not os.path.exists(soffice):
        print("render: LibreOffice is not installed, so no PDF or contact sheet. Install it "
              "(brew install --cask libreoffice) or export the PDF from PowerPoint.")
        return None
    out = os.path.dirname(os.path.abspath(pptx))
    subprocess.run([soffice, "--headless", "--norestore", "-env:UserInstallation=file:///tmp/lo_profile_rr",
                    "--convert-to", "pdf", "--outdir", out, pptx], check=True, capture_output=True, timeout=600)
    pdf = os.path.splitext(pptx)[0] + ".pdf"
    print("pdf:", pdf)
    pdftoppm = tool("pdftoppm")
    if not pdftoppm:
        print("render: poppler is not installed, so no contact sheet (brew install poppler).")
        return pdf
    tmp = os.path.join(out, ".sheet")
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    subprocess.run([pdftoppm, "-png", "-r", "50", pdf, os.path.join(tmp, "s")], check=True)
    from PIL import Image
    fs = sorted(glob.glob(os.path.join(tmp, "s-*.png")))
    ims = [Image.open(f) for f in fs]
    w, h = ims[0].size
    for start in range(0, len(ims), 24):          # one sheet per 24 slides keeps each one legible
        chunk = ims[start:start + 24]
        c = 4; r = (len(chunk) + c - 1) // c
        S = Image.new("RGB", (c * (w + 6), r * (h + 6)), (128, 128, 128))
        for i, im in enumerate(chunk):
            S.paste(im, ((i % c) * (w + 6), (i // c) * (h + 6)))
        p = os.path.splitext(pptx)[0] + "_sheet%d.png" % (start // 24 + 1)
        S.save(p); print("sheet: %s (slides %d to %d)" % (p, start + 1, start + len(chunk)))
    shutil.rmtree(tmp, ignore_errors=True)
    return pdf


def write_gaps(path, data, P, deck):
    lines = ["# Gaps in %s" % os.path.basename(deck), "",
             "Everything below shows on the slides as missing or as a placeholder. Fix it in Aha! "
             "and build again, or edit the slides.", ""]
    lines += ["- " + g for g in P["gaps"]] or ["- None"]
    if WARN:
        lines += ["", "## Layout warnings", "", "Check these slides in the render.", ""]
        lines += ["- " + w for w in WARN]
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True, help="release.json")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--name", help="file name before _vN (default: <product area>_<release>_release_review)")
    ap.add_argument("--bmc-deck", help="the bmc-deck skill's scripts folder")
    ap.add_argument("--render", action="store_true", help="also write the PDF and a contact sheet")
    a = ap.parse_args(argv)
    with open(a.data) as fh:
        data = json.load(fh)
    P = plan(data)
    os.makedirs(a.out_dir, exist_ok=True)
    name = a.name or slug("%s %s release review" % (data.get("product_area") or "", data.get("release") or ""))
    v = next_version(a.out_dir, name)
    deck = os.path.join(a.out_dir, "%s_v%d.pptx" % (name, v))
    n = build(data, P, deck, find_bmc(a.bmc_deck))
    gaps = os.path.join(a.out_dir, "%s_v%d_gaps.md" % (name, v))
    write_gaps(gaps, data, P, deck)
    print("deck: %s (%d slides: %d goals, %d initiatives, %d features)" % (deck, n, len(P["goals"]), len(P["inits"]), P["nf"]))
    print("gaps: %s (%d gaps, %d layout warnings)" % (gaps, len(P["gaps"]), len(WARN)))
    for w in WARN:
        print("  warning:", w)
    if a.render:
        render(deck)

if __name__ == "__main__":
    main()
