"""BMC deck helpers. Import from a build script:

    import sys; sys.path.insert(0, TOOLS)      # the folder holding this file
    from bmc import *

Importing opens a fresh copy of BMC_Template_Shell.pptx from the skill's
assets folder beside this one (or $BMC_ASSETS), so every build
starts clean. Slides go into the deck in the order add() and use() are
called, and save(path) writes the file, drops unclaimed patterns and lints.
The API is documented in the bmc-deck skill in references/building.md.
"""
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
import copy, hashlib, io, os, sys
from lxml import etree

_HERE  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The skill keeps its files in assets/ beside scripts/. The older Deck Builder
# folder keeps them in the folder above tools/, with the logo in ../BMC.
ASSETS = os.environ.get("BMC_ASSETS") or (os.path.join(_HERE, "assets")
         if os.path.isdir(os.path.join(_HERE, "assets")) else _HERE)
SHELL  = os.path.join(ASSETS, "BMC_Template_Shell.pptx")
LOGO   = next((p for p in (os.path.join(ASSETS, "logos", "BMC Logo_reversed.png"),
               os.path.join(os.path.dirname(ASSETS), "BMC", "BMC Logo_reversed.png"))
               if os.path.exists(p)), os.path.join(ASSETS, "logos", "BMC Logo_reversed.png"))
OUT    = os.path.join(os.getcwd(), "deck.pptx")

MIDNIGHT = RGBColor(0x05, 0x21, 0x40); WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ORANGE   = RGBColor(0xFF, 0x5A, 0x4D); CLOUD = RGBColor(0xF7, 0xF8, 0xFD)
TINT     = RGBColor(0xD6, 0xE2, 0xEE); MUTED = RGBColor(0x8F, 0xA6, 0xBC)
CARD     = RGBColor(0x0C, 0x30, 0x58); MEDBLUE = RGBColor(0x26, 0x45, 0x80)
LILAC    = RGBColor(0x75, 0x8C, 0xE5); PLUM  = RGBColor(0x91, 0x47, 0x96)
SKY      = RGBColor(0xED, 0xFB, 0xFF); ELECTRIC = RGBColor(0x40, 0x40, 0xD9)
TRACK    = RGBColor(0x1B, 0x3A, 0x63)

EYEBROW_TOP, TITLE_TOP, SUBHEAD_TOP = Inches(0.60), Inches(1.06), Inches(1.73)
BAND_TOP, BAND_BOTTOM = Inches(2.90), Inches(6.15)
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

prs = Presentation(SHELL)
LAYOUTS = prs.slide_masters[0].slide_layouts
SW, SH = prs.slide_width, prs.slide_height
DECK = []                       # slides in presentation order, filled by add() and use()

PATTERNS = {
 "hero-three-statements": {"idx": 0},
 "stat-row-4":          {"idx": 1,  "cols": [0.57, 3.54, 6.65, 9.61], "unit": 3.37, "row": (2.30, 5.20)},
 "layer-stack":         {"idx": 2},
 "two-columns-icons":   {"idx": 3,  "cols": [0.92, 7.17],             "unit": 5.25, "row": (2.30, 5.00)},
 "card-row-4-icons":    {"idx": 4,  "cols": [0.67, 3.74, 6.82, 9.89], "unit": 2.78, "row": (2.00, 5.60)},
 "flow-three-panels":   {"idx": 5},
 "two-panels-nested":   {"idx": 6,  "cols": [0.67, 6.82],             "unit": 5.85, "row": (2.05, 6.15)},
 "card-row-4-numbered": {"idx": 7,  "cols": [0.67, 3.73, 6.79, 9.85], "unit": 2.81, "row": (1.75, 5.60)},
 "customer-story":      {"idx": 8,  "cols": [4.42, 7.37, 9.67],       "unit": 2.66, "row": (4.40, 6.10)},
 "stats-photo":         {"idx": 9,  "cols": [0.57, 3.74],             "unit": 2.89, "row": (1.70, 3.80)},
 "card-row-5-numbered": {"idx": 10, "cols": [0.55, 2.92, 5.23, 7.60, 9.92], "unit": 2.30, "row": (2.85, 5.65)},
 "topic-bubbles":       {"idx": 11},
 "hub-wheel":           {"idx": 12},
 "persona-rows":        {"idx": 13},
 "outcomes-callout":    {"idx": 14, "cols": [0.56, 3.25, 6.16],       "unit": 2.24, "row": (3.00, 5.20)},
 "icon-flow-4":         {"idx": 15, "cols": [0.75, 4.02, 7.43, 10.81], "unit": 1.52, "row": (2.55, 4.60),
                         "spread": True, "links": "Arrow: Chevron"},
 "timeline-4":          {"idx": 16},
 "three-orbs":          {"idx": 17},
 "icon-list-graphic":   {"idx": 18},
 "venn-3":              {"idx": 19},
 "feature-screenshot":  {"idx": 20},
 "persona-columns":     {"idx": 21, "cols": [0.67, 4.77, 8.87],       "unit": 3.79, "row": (2.40, 6.00)},
 "evolution-arc":       {"idx": 22},
 "step-row-5-chips":    {"idx": 23, "cols": [0.67, 3.13, 5.59, 8.05, 10.51], "unit": 2.15, "row": (1.90, 5.20),
                         "links": "Triangle"},
 "two-panels-chips":    {"idx": 24},
 "stat-bubbles":        {"idx": 25},
 "cover":               {"idx": 26},
}

# ---------------------------------------------------------------- slides
def add(layout_idx, fills=None):
    """Add a slide and fill placeholders by index.
    fills: {idx: "text"} or {idx: ["line", "line"]} or {idx: [("heading", 0), ("body", 1)]}
    where the second element of a pair is the outline level.
    Placeholders left unfilled are removed so no prompt text survives.
    Pass {idx: ""} to keep one you need to read geometry from."""
    fills = fills or {}
    slide = prs.slides.add_slide(LAYOUTS[layout_idx])
    for ph in list(slide.placeholders):
        idx = ph.placeholder_format.idx
        if idx not in fills:
            if str(ph.placeholder_format.type).startswith(("FOOTER", "SLIDE_NUMBER", "DATE")):
                continue          # these carry template content, leave them
            ph._element.getparent().remove(ph._element)
            continue
        val = fills[idx]
        items = val if isinstance(val, list) else [val]
        items = [i if isinstance(i, tuple) else (i, 0) for i in items]
        tf = ph.text_frame
        tf.text, tf.paragraphs[0].level = items[0][0], items[0][1]
        for text, level in items[1:]:
            p = tf.add_paragraph()
            p.text, p.level = text, level
    DECK.append(slide)
    return slide

def use(name):
    """Claim a pattern slide that ships in the shell."""
    slide = prs.slides[PATTERNS[name]["idx"]]
    DECK.append(slide)
    FREE_TITLES.add(slide.part)      # a pattern keeps its own title box
    return slide

def prune_anim(slide):
    """Remove animation steps that point at shapes no longer on the slide.
    PowerPoint reports a file as damaged when a timing node targets a missing
    shape id, and LibreOffice ignores it, so the render never shows it."""
    el = slide._element
    timing = el.find(qn("p:timing"))
    if timing is None:
        return 0
    ids = {e.get("id") for e in el.iter(qn("p:cNvPr"))}
    def attached(node):
        while node is not None:
            if node is timing:
                return True
            node = node.getparent()
        return False
    removed = 0
    for t in list(timing.iter(qn("p:spTgt"))):
        if t.get("spid") in ids or not attached(t):
            continue
        node = t
        while node is not None and not (node.tag == qn("p:par") and node.find(qn("p:cTn")) is not None
                                        and node.find(qn("p:cTn")).get("presetClass")):
            node = node.getparent()
        if node is None or node is timing:
            el.remove(timing)
            return removed + 1
        node.getparent().remove(node)
        removed += 1
    for b in list(timing.iter(qn("p:bldP"))):
        if b.get("spid") not in ids:
            b.getparent().remove(b); removed += 1
    changed = True
    while changed:                                  # drop containers left empty
        changed = False
        for lst in list(timing.iter(qn("p:childTnLst"))):
            if len(lst) == 0:
                par = lst.getparent().getparent()
                if par is not None and par.tag == qn("p:par") and par.getparent() is not None:
                    par.getparent().remove(par); changed = True; break
    for bl in list(timing.iter(qn("p:bldLst"))):
        if len(bl) == 0:
            bl.getparent().remove(bl)
    if not list(timing.iter(qn("p:spTgt"))):
        el.remove(timing)
    return removed


# ---------------------------------------------------------------- title fit
# Layout 9 anchors its title to the bottom of a one-line box, so a second line
# grows upward over the eyebrow and any chip. Layout 19 grows it downward over
# the standfirst. Renders use a wider font than Tenorite and do not show this
# reliably, so save() measures every title on those layouts instead.
FREE_TITLES = set()          # pattern slides and titles top_title() placed on purpose
TITLE_SCALE = 1.09

def _em(ch):
    """Rough advance width of one character in a bold sans, in ems."""
    if ch == " ": return 0.25
    if ch in "il.,:;'|!": return 0.28
    if ch in "mwMW%": return 0.85
    if ch.isupper(): return 0.66
    if ch.isdigit(): return 0.56
    return 0.52

def title_width(text, size=40):
    """Estimated width in inches of a one-line title at size points. Scaled so
    a measured 40pt title (36 characters, 9.55in) comes out 5% wider than it
    is, which leaves a margin for the font and for heavier words."""
    return sum(_em(c) for c in text) * size / 72.0 * TITLE_SCALE

def _title_problems(slides):
    one_line = {LAYOUTS[9].name, LAYOUTS[19].name}
    bad = []
    for n, s in enumerate(slides, 1):
        if s.slide_layout.name not in one_line or s.part in FREE_TITLES:
            continue
        try:
            ph = s.placeholders[0]
        except KeyError:
            continue
        txt = ph.text_frame.text
        if not txt.strip() or "\n" in txt or "\x0b" in txt:
            continue
        sizes = [r.font.size.pt for p in ph.text_frame.paragraphs for r in p.runs if r.font.size]
        size = max(sizes) if sizes else 40
        room = ph.width / 914400 - 0.2
        need = title_width(txt, size)
        if need > room:
            keep = int(len(txt) * room / need)
            bad.append('slide %d title runs to two lines at %gpt: "%s" (%d characters, room for about %d). '
                       "Shorten it, or pass size=36 (never below 34)." % (n, size, txt, len(txt), keep))
    return bad


# ---------------------------------------------------------------- motion
# Every slide gets one quiet Fade on save(). morph() and build() are the only
# other motion, within the budget below. Pattern slides lose the animations
# they came with unless build() is called on them.
NS_MC   = "http://schemas.openxmlformats.org/markup-compatibility/2006"
NS_P14  = "http://schemas.microsoft.com/office/powerpoint/2010/main"
NS_P159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
MOTION  = {"morph": set(), "build": {}}     # slide part -> click count
BUDGET  = {"build_slides": 3, "clicks": 4, "morph_slides": 2}
FADE_MS, MORPH_MS = 400, 1000
EFFECTS = {"fade": ("10", "0", "fade", 400), "wipe": ("22", "8", "wipe(left)", 500)}

def _drop_transition(el):
    for child in list(el):
        tag = etree.QName(child).localname
        if tag == "transition" or (tag == "AlternateContent" and child.find(".//" + qn("p:transition")) is not None):
            el.remove(child)

def _place_transition(el, node):
    """Insert after clrMapOvr (or cSld), before timing and extLst."""
    _drop_transition(el)
    anchor = el.find(qn("p:clrMapOvr"))
    if anchor is None:
        anchor = el.find(qn("p:cSld"))
    anchor.addnext(node)

def _transition_xml(kind):
    if kind == "morph":
        choice = ('<mc:Choice Requires="p159"><p:transition xmlns:p14="%s" spd="slow" p14:dur="%d">'
                  '<p159:morph option="byObject"/></p:transition></mc:Choice>' % (NS_P14, MORPH_MS))
        extra = 'xmlns:p159="%s"' % NS_P159
    else:
        choice = ('<mc:Choice Requires="p14"><p:transition spd="fast" p14:dur="%d"><p:fade/></p:transition>'
                  '</mc:Choice>' % FADE_MS)
        extra = 'xmlns:p14="%s"' % NS_P14
    xml = ('<mc:AlternateContent xmlns:mc="%s" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" %s>'
           '%s<mc:Fallback><p:transition spd="fast"><p:fade/></p:transition></mc:Fallback>'
           '</mc:AlternateContent>') % (NS_MC, extra, choice)
    return etree.fromstring(xml)

def transition(slide, kind="fade"):
    """Set a slide's transition: "fade" (the deck default) or "morph"."""
    _place_transition(slide._element, _transition_xml(kind))

def pair(shape, key):
    """Name a shape so Morph matches it with the shape of the same key on the
    next slide. Use the same key on both slides."""
    shape.name = "!!" + key
    return shape

def morph(slide):
    """Morph into this slide from the one before it. Shapes named with the same
    pair() key on both slides move and resize between them, and the rest fade."""
    MOTION["morph"].add(slide.part)
    transition(slide, "morph")
    return slide

def build(slide, steps, effect="fade"):
    """Reveal shapes one click at a time, in the order the presenter speaks.
    steps: a list whose items are a shape or a list of shapes that appear
    together on one click. effect: "fade" or "wipe" (left to right). Shapes not
    in steps are on the slide from the start. Nothing exits or moves."""
    preset, subtype, filt, dur = EFFECTS[effect]
    el = slide._element
    old = el.find(qn("p:timing"))
    if old is not None:
        el.remove(old)
    ids = iter(range(3, 10000))
    clicks = []
    for step in steps:
        shapes = step if isinstance(step, (list, tuple)) else [step]
        inner = []
        for k, sh in enumerate(shapes):
            if sh.is_placeholder and str(sh.placeholder_format.type).startswith(("TITLE", "CENTER_TITLE")):
                raise SystemExit("build(): titles do not animate - leave the title out of the steps")
            spid = sh.shape_id
            a, b, c = next(ids), next(ids), next(ids)
            inner.append(
                '<p:par><p:cTn id="%d" presetID="%s" presetClass="entr" presetSubtype="%s" fill="hold" nodeType="%s">'
                '<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                '<p:set><p:cBhvr><p:cTn id="%d" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                '<p:tgtEl><p:spTgt spid="%d"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                '</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                '<p:animEffect transition="in" filter="%s"><p:cBhvr><p:cTn id="%d" dur="%d"/>'
                '<p:tgtEl><p:spTgt spid="%d"/></p:tgtEl></p:cBhvr></p:animEffect>'
                '</p:childTnLst></p:cTn></p:par>'
                % (a, preset, subtype, "clickEffect" if k == 0 else "withEffect", b, spid, filt, c, dur, spid))
        o, i = next(ids), next(ids)
        clicks.append('<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                      '<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>%s'
                      '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>' % (o, i, "".join(inner)))
    xml = ('<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:tnLst><p:par>'
           '<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
           '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>%s'
           '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
           '</p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
           '</p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>') % "".join(clicks)
    node = etree.fromstring(xml)
    ext = el.find(qn("p:extLst"))
    if ext is not None:
        ext.addprevious(node)
    else:
        el.append(node)
    MOTION["build"][slide.part] = len(steps)
    return slide

def _apply_motion(slides, motion):
    """Fade on every slide but the morphs, and drop animations nobody asked for."""
    for s in slides:
        el = s._element
        if not motion:
            _drop_transition(el)
            t = el.find(qn("p:timing"))
            if t is not None:
                el.remove(t)
            continue
        if s.part not in MOTION["morph"]:
            transition(s, "fade")
        if s.part not in MOTION["build"]:
            t = el.find(qn("p:timing"))
            if t is not None:
                el.remove(t)

def _motion_budget(more_motion):
    builds, morphs = MOTION["build"], MOTION["morph"]
    over = []
    if len(builds) > BUDGET["build_slides"]:
        over.append("%d slides have builds (at most %d)" % (len(builds), BUDGET["build_slides"]))
    for n in builds.values():
        if n > BUDGET["clicks"]:
            over.append("a build has %d clicks (at most %d)" % (n, BUDGET["clicks"]))
    if len(morphs) > BUDGET["morph_slides"]:
        over.append("%d morph slides (at most %d)" % (len(morphs), BUDGET["morph_slides"]))
    print("motion: fade on every slide,", len(builds), "build slides,", len(morphs), "morphs")
    if over and not more_motion:
        raise SystemExit("motion over budget: " + "; ".join(over) + ". Cut it, or pass more_motion=True only when the user asked for more.")

def save(path=OUT, motion=True, more_motion=False):
    """Write the deck in call order, drop unclaimed patterns, prune animation
    steps left pointing at deleted shapes, apply the deck's motion, lint the
    result. motion=False writes a deck with no transitions or animations."""
    lst = prs.slides._sldIdLst
    els = list(lst)
    pmap = {el: prs.part.rels[el.get(RID)].target_part for el in els}
    keep = [s.part for s in DECK]
    long_titles = _title_problems(DECK)
    if long_titles:
        raise SystemExit("\n".join(long_titles))
    for s in DECK:
        prune_anim(s)
    _apply_motion(DECK, motion)
    if motion:
        _motion_budget(more_motion)
    for el in els:
        lst.remove(el)
    for el in els:
        if pmap[el] not in keep:
            prs.part.drop_rel(el.get(RID))
    for part in keep:
        for el in els:
            if pmap[el] is part:
                lst.append(el)
                break
    prs.save(path)
    bad = []
    for n, slide in enumerate(Presentation(path).slides, 1):
        for sh in slide.shapes:
            xf = sh._element.find('.//' + qn('a:xfrm'))
            if xf is not None and xf.find(qn('a:ext')) is None:
                bad.append((n, sh.name))
        ids = {e.get("id") for e in slide._element.iter(qn("p:cNvPr"))}
        for tg in slide._element.iter(qn("p:spTgt")):
            if tg.get("spid") not in ids:
                bad.append((n, "animation targets missing shape " + tg.get("spid")))
    print("slides:", len(keep), "geometry problems:", bad or "none")
    if bad:
        raise SystemExit("a shape was moved without pin() or an animation lost its shape - fix before delivering")

# ---------------------------------------------------------------- text
def walk(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            for x in walk(sh.shapes):
                yield x
        else:
            yield sh

def findall(slide, needle, exact=False, contains=False):
    """Every shape whose text starts with needle, in document order."""
    out = []
    for sh in walk(slide.shapes):
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if (t == needle) if exact else ((needle in t) if contains else t.startswith(needle)):
            out.append(sh)
    return out

def find(slide, needle, exact=False, contains=False):
    """The shape whose text starts with needle. Patterns are addressed by their
    own wording, because shape indices change if anything is regrouped.
    exact=True matches the whole text, for a handle that prefixes another field.
    contains=True matches anywhere, for a figure behind a glyph run."""
    hits = findall(slide, needle, exact, contains)
    if not hits:
        raise KeyError(needle)
    return hits[0]

def retext(shape, lines):
    """Replace a shape's text one paragraph per line, keeping each paragraph's
    formatting. A \n inside a line becomes a soft break, as the template uses.
    Extra paragraphs are removed and extra lines clone the last paragraph."""
    if isinstance(lines, str):
        lines = [lines]
    tf = shape.text_frame
    while len(tf.paragraphs) < len(lines):
        last = tf.paragraphs[-1]._p
        last.getparent().append(copy.deepcopy(last))
    for i, para in enumerate(list(tf.paragraphs)):
        if i >= len(lines):
            para._p.getparent().remove(para._p)
            continue
        parts = lines[i].split("\n")
        runs = para.runs
        if not runs:
            para.text = parts[0]
            runs = para.runs
        keep = runs[0]
        keep.text = parts[0]
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        for br in para._p.findall(qn("a:br")):
            para._p.remove(br)
        for extra in parts[1:]:
            para._p.append(para._p.makeelement(qn("a:br"), {}))
            r = copy.deepcopy(keep._r)
            para._p.append(r)
            for t in r.findall(qn("a:t")):
                t.text = extra

def setruns(shape, para, texts):
    """Set one paragraph's runs, keeping each run's own formatting. Use where the
    template styles part of a value differently, such as the % after a number."""
    p = shape.text_frame.paragraphs[para]
    runs = p.runs
    for i, t in enumerate(texts):
        if i < len(runs):
            runs[i].text = t
        else:
            runs[-1].text += t
    for r in runs[len(texts):]:
        r._r.getparent().remove(r._r)

def force(slide, idx, size=None, color=WHITE, bold=None):
    """Override inherited run styling on a placeholder. Needed on layout 17."""
    for para in slide.placeholders[idx].text_frame.paragraphs:
        for run in para.runs:
            if size: run.font.size = Pt(size)
            if color is not None: run.font.color.rgb = color
            if bold is not None: run.font.bold = bold

# ---------------------------------------------------------------- patterns
def units(slide, name):
    """The shapes making up each repeating unit, from the declared geometry."""
    g = PATTERNS[name]
    tol = Inches(0.22)
    cols = [[] for _ in g["cols"]]
    for sh in slide.shapes:
        if not sh.width or not sh.height:
            continue
        if g.get("links") and sh.name.startswith(g["links"]):   # placed by trim()
            continue
        if sh.top < Inches(g["row"][0]) - tol or sh.top > Inches(g["row"][1]):
            continue
        if sh.width > Inches(g["unit"]) + tol:      # full-width bars stay put
            continue
        for i, c in enumerate(g["cols"]):
            right = (Inches(g["cols"][i + 1]) - tol if i + 1 < len(g["cols"])
                     else Inches(c + g["unit"]))
            if Inches(c) - tol <= sh.left < right:
                cols[i].append(sh)
                break
    return cols

def trim(slide, name, keep):
    """Drop the units past `keep` and respread the rest across the same band.
    Groups move without resizing, because scaling a group frame does not scale
    what is inside it. spread=True keeps every unit at its size and re-centres
    them at even spacing. Link shapes are re-centred in the new gaps and the
    spare ones deleted."""
    g = PATTERNS[name]
    cols = units(slide, name)
    links = sorted([sh for sh in slide.shapes
                    if g.get("links") and sh.name.startswith(g["links"])], key=lambda s: s.left)
    span_l, span_r = Inches(g["cols"][0]), Inches(g["cols"][-1] + g["unit"])
    unit = Inches(g["unit"])
    gap = Inches(g["cols"][1] - g["cols"][0] - g["unit"])
    for c in cols[keep:]:
        for sh in c:
            sh._element.getparent().remove(sh._element)
    if g.get("spread"):
        new_unit = unit
        if keep > 1:
            pitch = int((span_r - span_l - unit) / (keep - 1))
            lefts = [span_l + i * pitch for i in range(keep)]
        else:
            lefts = [int((span_l + span_r - unit) / 2)]
    else:
        new_unit = int((span_r - span_l - gap * (keep - 1)) / keep)
        lefts = [span_l + i * (new_unit + gap) for i in range(keep)]
    scale = new_unit / unit
    for i, c in enumerate(cols[:keep]):
        old_l = Inches(g["cols"][i])
        for sh in c:
            off = sh.left - old_l
            if g.get("spread") or sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                sh.left = lefts[i] + off
            else:
                sh.left = lefts[i] + int(off * scale)
                if sh.width > unit * 0.6:
                    sh.width = int(sh.width * scale)
    for k, ln in enumerate(links):
        if k >= keep - 1:
            ln._element.getparent().remove(ln._element)
            continue
        mid = int((lefts[k] + new_unit + lefts[k + 1]) / 2)
        ln.left = mid - int(ln.width / 2)

def statfields(slide):
    """The label, number and sentence of each figure on stat-row-4 and
    stats-photo, left to right. In each group the sentence sits lowest and the
    number is the shape whose text starts with a digit."""
    out = []
    for g in sorted([sh for sh in slide.shapes if sh.shape_type == MSO_SHAPE_TYPE.GROUP],
                    key=lambda g: g.left):
        parts = [sh for sh in walk([g]) if sh.has_text_frame and sh.text_frame.text.strip()]
        if len(parts) < 2:
            continue
        sent = max(parts, key=lambda sh: sh.top)
        rest = [sh for sh in parts if sh is not sent]
        num = next(sh for sh in rest if sh.text_frame.text.strip()[0].isdigit())
        label = next((sh for sh in rest if sh is not num), None)
        out.append((label, num, sent))
    return out

# ---------------------------------------------------------------- built slides
def pin(slide, idx):
    """Copy the layout's geometry onto a slide placeholder before moving it.
    Setting .top alone writes an <a:off> with no <a:ext>, which PowerPoint reads
    as a zero-width box at x=0. LibreOffice hides this, so the render looks fine
    and the file opens broken on the Mac."""
    lay  = {ph.placeholder_format.idx: ph for ph in slide.slide_layout.placeholders}
    have = {ph.placeholder_format.idx: ph for ph in slide.placeholders}
    if idx in have and idx in lay:
        ph, src = have[idx], lay[idx]
        ph.left, ph.top, ph.width, ph.height = src.left, src.top, src.width, src.height
        return ph
    return None

def topblock(slide, eyebrow=15, title=0, subhead=14):
    """Move the layout 9 title block to the top of the slide."""
    for idx, top in ((eyebrow, EYEBROW_TOP), (title, TITLE_TOP), (subhead, SUBHEAD_TOP)):
        ph = pin(slide, idx)
        if ph is not None:
            ph.top = top

def center(slide, top=BAND_TOP, bottom=BAND_BOTTOM, shapes=None):
    """Shift everything that is not a placeholder as one block so it sits
    centered in the content band. Call it after the last shape is added.
    Pass shapes= to move only that block, on a slide composed freely."""
    shapes = shapes or [sh for sh in slide.shapes if not sh.is_placeholder]
    if not shapes:
        return
    hi = min(sh.top for sh in shapes)
    lo = max(sh.top + sh.height for sh in shapes)
    delta = int((top + bottom - hi - lo) / 2)
    for sh in shapes:
        sh.top += delta

def fit(slide, idx, text, steps=((20, 60), (35, 44), (55, 36), (999, 28))):
    """Set a title and drop the size by length so it stays inside its box.
    Use on layouts 14, 4, 8, 11 and 12, whose title boxes are narrow."""
    tf = slide.placeholders[idx].text_frame
    tf.text = text
    pt = next(p for limit, p in steps if len(text) <= limit)
    for para in tf.paragraphs:
        for run in para.runs:
            run.font.size = Pt(pt)
    return pt

def cover_title(slide, text):
    """Set the cover title and size it by length so it stays within two lines
    of the 7.5" box. The box grows upward from just above the subtitle."""
    sh = find(slide, "Welcome") if findall(slide, "Welcome") else slide.shapes.title
    retext(sh, text)
    pt = 54 if len(text) <= 30 else 44 if len(text) <= 46 else 36
    for para in sh.text_frame.paragraphs:
        for run in para.runs:
            run.font.size = Pt(pt)
    return sh

def _grad(stops, ang):
    g = etree.SubElement(etree.Element(qn("a:x")), qn("a:gradFill"))
    g.set("rotWithShape", "1")
    lst = etree.SubElement(g, qn("a:gsLst"))
    for pos, tag, val, alpha in stops:
        gs = etree.SubElement(lst, qn("a:gs")); gs.set("pos", str(pos))
        c = etree.SubElement(gs, qn(tag)); c.set("val", val)
        if alpha is not None:
            etree.SubElement(c, qn("a:alpha")).set("val", str(alpha))
    lin = etree.SubElement(g, qn("a:lin")); lin.set("ang", str(ang)); lin.set("scaled", "1")
    return g

def wash(sh, strength=34000):
    """The house panel fill: clear at the top, plum at the bottom."""
    sp = sh._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        for f in sp.findall(qn(tag)):
            sp.remove(f)
    sp.find(qn("a:prstGeom")).addnext(_grad([(0, "a:schemeClr", "accent3", 0),
                                             (100000, "a:schemeClr", "accent6", strength)], 5400000))

def rim(sh, pt=0.75):
    """The house outline: indigo to rose."""
    sp = sh._element.spPr
    for ln in sp.findall(qn("a:ln")):
        sp.remove(ln)
    ln = etree.Element(qn("a:ln")); ln.set("w", str(int(pt * 12700)))
    ln.append(_grad([(0, "a:srgbClr", "443598", None), (100000, "a:srgbClr", "A5455B", None)], 9600000))
    fill = next((c for c in sp if c.tag in (qn("a:solidFill"), qn("a:gradFill"), qn("a:noFill"))), None)
    (fill if fill is not None else sp.find(qn("a:prstGeom"))).addnext(ln)

def box(slide, l, t, w, h, text="", style="panel", fill=CARD, line=None, lw=1.0, size=13,
        color=WHITE, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.10, mx=0.14, my=0.08):
    """A card, panel, chip or pill in the house style.
    style="panel": plum wash and gradient rim, for cards and panels.
    style="chip":  no fill and gradient rim, for labels, pills and tags.
    style="light": flat light fill and gradient rim, for cards on a light
    slide. `fill` defaults to Cloud, pass WHITE on a Cloud or Sky ground.
    Pass color= for Midnight or Medium Blue text.
    style="solid": the old flat look, `fill` and `line` as given. Use it only
    for something that must stand apart, such as one highlighted ask."""
    sh = slide.shapes.add_shape(shape, l, t, w, h)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = adj
    if style == "panel":
        wash(sh); rim(sh)
    elif style == "chip":
        sh.fill.background(); rim(sh)
    elif style == "light":
        sh.fill.solid(); sh.fill.fore_color.rgb = CLOUD if fill is CARD else fill
        rim(sh)
    else:
        if fill is None:
            sh.fill.background()
        else:
            sh.fill.solid(); sh.fill.fore_color.rgb = fill
        if line is None:
            sh.line.fill.background()
        else:
            sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(mx)
    tf.margin_top = tf.margin_bottom = Inches(my)
    tf.vertical_anchor = anchor
    tf.text = text
    p = tf.paragraphs[0]; p.alignment = align
    if p.runs:
        r = p.runs[0]; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return sh

def para(shape, text, size=13, color=TINT, bold=False, space=8, align=PP_ALIGN.LEFT):
    """A further line inside a box, such as a card's body under its heading."""
    p = shape.text_frame.add_paragraph()
    p.text, p.alignment, p.space_before = text, align, Pt(space)
    r = p.runs[0]; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return p

def line(slide, x1, y1, x2, y2, color=MEDBLUE, w=1.0, dashed=False):
    """A connector between two points in a diagram."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = color
    c.line.width = Pt(w)
    if dashed:
        c.line.dash_style = MSO_LINE.DASH
    return c

# ---------------------------------------------------------------- free drawing
# These are the tools for designing a slide from scratch. Use them as freely as
# box(): most good slides combine text(), hairline(), draw() and one hero
# element such as figure(), ring(), bar_chart(), orb() or photo().

def place(slide, idx, l=None, t=None, w=None, h=None):
    """Move or resize a placeholder safely, through pin(). Use it to give a
    title placeholder a free position, such as the left half of the slide."""
    have = {p.placeholder_format.idx: p for p in slide.placeholders}
    ph = have.get(idx)
    if ph is None:
        return None
    xf = ph._element.spPr.find(qn("a:xfrm"))
    if xf is None or xf.find(qn("a:ext")) is None:
        ph = pin(slide, idx)          # only copy layout geometry when the placeholder has none
    if l is not None: ph.left = l
    if t is not None: ph.top = t
    if w is not None: ph.width = w
    if h is not None: ph.height = h
    return ph

def headline(slide, lines, idx=0, size=None, color=None):
    """Set a title placeholder with colored phrases, the brand's orange-phrase
    headline. lines: a string, or a list of lines where each line is a string
    or a list of (text, color) runs, color None for the placeholder's own:
    headline(s, [[("APJ is the one region ", None), ("below plan", ORANGE)]])"""
    tf = slide.placeholders[idx].text_frame
    lines = [lines] if isinstance(lines, str) else lines
    tf.text = ""
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        for t, c in ([(ln, None)] if isinstance(ln, str) else ln):
            r = p.add_run(); r.text = t
            if c is not None: r.font.color.rgb = c
            elif color is not None: r.font.color.rgb = color
            if size: r.font.size = Pt(size)
    return slide.placeholders[idx]

def text(slide, l, t, w, h, paras, size=14, color=WHITE, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None, after=0):
    """A free text box with no margins, for labels, figures and copy placed
    exactly. paras: a string, or a list of paragraphs where each paragraph is
    a string or a list of (text, {"color", "bold", "size", "spc"}) runs.
    spacing is letter spacing in points, 2.5 for an all-caps eyebrow."""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, p in enumerate(paras if isinstance(paras, list) else [paras]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if i: para.space_before = Pt(after)
        for rt in (p if isinstance(p, list) else [p]):
            t_, o = (rt, {}) if isinstance(rt, str) else rt
            r = para.add_run(); r.text = t_
            r.font.size = Pt(o.get("size", size)); r.font.bold = o.get("bold", bold)
            r.font.color.rgb = o.get("color", color)
            spc = o.get("spc", spacing)
            if spc is not None:
                r._r.get_or_add_rPr().set("spc", str(int(spc * 100)))
    return tb

def figure(slide, l, t, w, h, num, unit="", size=96, color=ORANGE,
           align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """A big number with its unit raised and about half its size, as the brand
    guide sets 84%. The raised run is drawn smaller than its set size, so the
    unit is set at three quarters. figure(s, x, y, w, h, "94", "%")"""
    tb = text(slide, l, t, w, h, [[(num, {"size": size, "bold": True, "color": color})]],
              align=align, anchor=anchor)
    if unit:
        r = tb.text_frame.paragraphs[0].add_run(); r.text = unit
        r.font.size = Pt(int(size * 0.75)); r.font.bold = True; r.font.color.rgb = color
        r._r.get_or_add_rPr().set("baseline", "30000")
    return tb

def draw(slide, kind, l, t, w, h, fill=None, line=None, lw=0.75, alpha=None):
    """Any preset shape (MSO_SHAPE.OVAL, RIGHT_TRIANGLE, CHEVRON, DONUT, ARC...)
    with a flat fill or none, an optional outline and no shadow. alpha is the
    fill opacity from 0 to 100. Follow with gradient(), rim() or wash()."""
    sh = slide.shapes.add_shape(kind, l, t, w, h); sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
        if alpha is not None:
            clr = sh._element.spPr.find(qn("a:solidFill"))[0]
            etree.SubElement(clr, qn("a:alpha")).set("val", str(int(alpha * 1000)))
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
    return sh

def gradient(sh, stops, angle=90, kind="linear"):
    """Replace a shape's fill with a gradient. stops: [(position 0-100,
    RGBColor, opacity 0-100)]. angle in degrees, 90 runs top to bottom and 0
    left to right. kind="radial" runs from the centre out, for a glow."""
    sp = sh._element.spPr
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:blipFill", "a:pattFill"):
        for f in sp.findall(qn(tag)):
            sp.remove(f)
    g = etree.Element(qn("a:gradFill")); g.set("rotWithShape", "1")
    lst = etree.SubElement(g, qn("a:gsLst"))
    for pos, col, op in stops:
        gs = etree.SubElement(lst, qn("a:gs")); gs.set("pos", str(int(pos * 1000)))
        c = etree.SubElement(gs, qn("a:srgbClr")); c.set("val", str(col))
        if op is not None and op < 100:
            etree.SubElement(c, qn("a:alpha")).set("val", str(int(op * 1000)))
    if kind == "radial":
        path = etree.SubElement(g, qn("a:path")); path.set("path", "circle")
        rect = etree.SubElement(path, qn("a:fillToRect"))
        for k in "ltrb":
            rect.set(k, "50000")
    else:
        lin = etree.SubElement(g, qn("a:lin")); lin.set("ang", str(int(angle * 60000))); lin.set("scaled", "0")
    geom = sp.find(qn("a:prstGeom"))
    (geom if geom is not None else sp.find(qn("a:custGeom"))).addnext(g)

def adjust(sh, **vals):
    """Set a preset shape's adjustment values in raw OOXML units, which
    python-pptx's adjustments do not expose for angles. Angles are degrees
    times 60000, ratios are share times 100000."""
    geom = sh._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = etree.SubElement(geom, qn("a:avLst"))
    for g in list(av):
        av.remove(g)
    for k, v in vals.items():
        gd = etree.SubElement(av, qn("a:gd")); gd.set("name", k); gd.set("fmla", "val %d" % v)

def ring(slide, cx, cy, d, pct, color=ORANGE, track=TRACK, thick=0.07):
    """A progress ring of diameter d centred on cx, cy, filled clockwise from
    twelve o'clock to pct of 100. thick is the band width as a share of d.
    track=None leaves the unfilled part empty."""
    l, t = cx - d // 2, cy - d // 2
    if track is not None:
        adjust(draw(slide, MSO_SHAPE.DONUT, l, t, d, d, fill=track), adj=int(thick * 100000))
    if pct <= 0:
        return None
    if pct >= 100:
        a = draw(slide, MSO_SHAPE.DONUT, l, t, d, d, fill=color)
        adjust(a, adj=int(thick * 100000))
        return a
    a = draw(slide, MSO_SHAPE.BLOCK_ARC, l, t, d, d, fill=color)
    adjust(a, adj1=270 * 60000, adj2=int(((270 + pct * 3.6) % 360) * 60000), adj3=int(thick * 100000))
    return a

def orb(slide, cx, cy, d, color=ELECTRIC, strength=60):
    """A soft radial glow centred on cx, cy, for depth behind a figure or a
    statement on a dark slide. LibreOffice renders it as a hard-edged disc,
    PowerPoint as the intended fade. Add it first so it sits behind."""
    o = draw(slide, MSO_SHAPE.OVAL, cx - d // 2, cy - d // 2, d, d, fill=color)
    gradient(o, [(0, color, strength), (100, color, 0)], kind="radial")
    return o

def hairline(slide, x1, y1, x2, y2, color=LILAC, w=0.75, alpha=None, dashed=False):
    """A thin rule or connector, the brand's line work. alpha 0-100."""
    c = line(slide, x1, y1, x2, y2, color=color, w=w, dashed=dashed)
    if alpha is not None:
        clr = c.line._get_or_add_ln().find(qn("a:solidFill"))[0]
        etree.SubElement(clr, qn("a:alpha")).set("val", str(int(alpha * 1000)))
    return c

def bar_chart(slide, l, t, w, h, cats, vals, highlight=None, color=MEDBLUE, hi=ORANGE,
              ink=WHITE, horizontal=False, fmt='0"%"', size=12):
    """A native column or bar chart in the brand style: one series, no
    gridlines or value axis, direct labels, and the bar at index `highlight`
    in orange. Pass ink=MIDNIGHT on a light slide. fmt is the label format,
    such as '0"%"', '$0.0"M"' or '0'."""
    cd = CategoryChartData(); cd.categories = cats; cd.add_series("s", vals)
    kind = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    ch = slide.shapes.add_chart(kind, l, t, w, h, cd).chart
    ch.has_legend = False; ch.has_title = False
    ch.font.size = Pt(size); ch.font.color.rgb = ink
    plot = ch.plots[0]; plot.gap_width = 60; plot.has_data_labels = True
    dl = plot.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False
    dl.font.size = Pt(size + 2); dl.font.bold = True; dl.font.color.rgb = ink
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
    ca = ch.category_axis; ca.format.line.fill.background()
    ca.tick_labels.font.color.rgb = ink; ca.tick_labels.font.size = Pt(size)
    if horizontal:
        ca.reverse_order = True
    s = plot.series[0]; s.format.fill.solid(); s.format.fill.fore_color.rgb = color
    if highlight is not None:
        pt = s.points[highlight]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = hi
    return ch

def photo(slide, path, l, t, w, h):
    """Place an image cropped to fill the box without distortion."""
    pic = slide.shapes.add_picture(path, l, t)
    iw, ih = pic.image.size
    box_r, img_r = w / h, iw / ih
    if img_r > box_r:
        k = (1 - box_r / img_r) / 2; pic.crop_left = pic.crop_right = k
    else:
        k = (1 - img_r / box_r) / 2; pic.crop_top = pic.crop_bottom = k
    pic.left, pic.top, pic.width, pic.height = l, t, w, h
    return pic

def lift(src, slide, left=None, top=None):
    """Copy one shape, such as an icon, a picture or a piece of art, from a
    pattern slide onto a built slide in the same deck, with its image
    relationships remapped and fresh shape ids. The pattern does not need to
    be claimed, and the image survives save() dropping it."""
    el = copy.deepcopy(src._element)
    slide.shapes._spTree.append(el)
    for node in el.iter():
        for k, v in list(node.attrib.items()):
            if k.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
                rel = src.part.rels[v]
                if rel.is_external:
                    node.set(k, slide.part.relate_to(rel.target_ref, rel.reltype, is_external=True))
                else:
                    node.set(k, slide.part.relate_to(rel.target_part, rel.reltype))
    nid = max(int(e.get("id")) for e in slide._element.iter(qn("p:cNvPr")))
    for e in el.iter(qn("p:cNvPr")):
        nid += 1; e.set("id", str(nid))
    sh = slide.shapes[-1]
    if left is not None: sh.left = left
    if top is not None: sh.top = top
    return sh

SVG_NS  = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
_SVG_PARTS = {}                 # SVG markup hash -> its image part, so a repeated SVG is stored once

def _cairosvg():
    """Import cairosvg. A Mac's system Python does not search Homebrew's lib
    folder for cairo, so look there before giving up."""
    try:
        import cairosvg
        return cairosvg
    except ImportError:
        raise SystemExit("svg_art() needs cairosvg: pip3 install cairosvg")
    except OSError:
        pass
    import ctypes.util
    found = ctypes.util.find_library
    def find_library(name):
        for d in ("/opt/homebrew/lib", "/usr/local/lib"):
            f = os.path.join(d, "lib%s.dylib" % name)
            if os.path.exists(f):
                return f
        return found(name)
    for m in [m for m in sys.modules if m.split(".")[0] in ("cairosvg", "cairocffi")]:
        del sys.modules[m]
    ctypes.util.find_library = find_library
    try:
        import cairosvg
        return cairosvg
    except OSError:
        raise SystemExit("svg_art() needs the cairo library: brew install cairo on a Mac, "
                         "apt install libcairo2 on Linux")
    finally:
        ctypes.util.find_library = found

def svg_art(slide, svg, x, y, w, h):
    """Place hand-drawn SVG markup as one picture, in inches. The SVG is drawn
    to a PNG at twice the placed size, which is the picture older PowerPoint
    and LibreOffice show, and the SVG itself rides in the picture's blip, so
    current versions of both draw the vector. Give the SVG a viewBox in the same
    proportion as w by h. One per slide, hero art only, no words inside."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.opc.package import Part
    data = svg.encode("utf-8") if isinstance(svg, str) else svg
    png = _cairosvg().svg2png(bytestring=data, output_width=round(w * 192), output_height=round(h * 192))
    pic = slide.shapes.add_picture(io.BytesIO(png), I(x), I(y), I(w), I(h))
    pic.name = "SVG art"; pic._element.nvPicPr.cNvPr.set("descr", "")
    key = hashlib.sha1(data).hexdigest()
    part = _SVG_PARTS.get(key)
    if part is None:
        pkg = slide.part.package
        part = _SVG_PARTS[key] = Part(pkg.next_image_partname("svg"), "image/svg+xml", pkg, data)
    rid = slide.part.relate_to(part, RT.IMAGE)
    blip = pic._element.find(".//" + qn("a:blip"))
    ext = etree.SubElement(etree.SubElement(blip, qn("a:extLst")), qn("a:ext"))
    ext.set("uri", SVG_EXT)
    etree.SubElement(ext, "{%s}svgBlip" % SVG_NS, nsmap={"asvg": SVG_NS}).set(RID.replace("}id", "}embed"), rid)
    return pic


PALE = RGBColor(0xB9, 0xC6, 0xEC)
I = Inches

def back(slide, sh):
    tree = slide.shapes._spTree; tree.remove(sh._element); tree.insert(2, sh._element); return sh

def veil(slide, l, t, w, h, stops, angle=0):
    v = draw(slide, MSO_SHAPE.RECTANGLE, l, t, w, h, fill=MIDNIGHT); gradient(v, stops, angle=angle); return v

def outline(slide, cx, cy, d, color=LILAC, lw=0.75, alpha=None, fill=None):
    o = draw(slide, MSO_SHAPE.OVAL, I(cx - d / 2), I(cy - d / 2), I(d), I(d), fill=fill, line=color, lw=lw)
    if alpha is not None:
        clr = o._element.spPr.find(qn("a:ln")).find(qn("a:solidFill"))[0]
        etree.SubElement(clr, qn("a:alpha")).set("val", str(int(alpha * 1000)))
    return o

def arrowhead(conn):
    ln = conn.line._get_or_add_ln()
    t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return conn

def top_title(slide, l, t, w, h):
    """Move the title and anchor it to the top, so extra lines grow downward.
    Its title may run to more than one line, so save() does not measure it."""
    FREE_TITLES.add(slide.part)
    ph = place(slide, 0, l=l, t=t, w=w, h=h)
    ph.text_frame.vertical_anchor = MSO_ANCHOR.TOP; ph.text_frame.word_wrap = True
    return ph

def label(sh, paras, size=14, color=WHITE, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
          m=0.05, after=0):
    """Write text inside a shape, centred both ways, so it stays centred in a
    circle or a bar in PowerPoint and in the render alike."""
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = I(m)
    tf.text = ""
    for i, p in enumerate(paras if isinstance(paras, list) else [paras]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if i: para.space_before = Pt(after)
        for rt in (p if isinstance(p, list) else [p]):
            t_, o = (rt, {}) if isinstance(rt, str) else rt
            r = para.add_run(); r.text = t_
            r.font.size = Pt(o.get("size", size)); r.font.bold = o.get("bold", bold)
            r.font.color.rgb = o.get("color", color)
            if "spc" in o: r._r.get_or_add_rPr().set("spc", str(int(o["spc"] * 100)))
    return sh

def dashed(conn):
    conn.line.dash_style = MSO_LINE.DASH; return conn

def eyebrow(slide, l, t, w, txt, color=ORANGE, size=12):
    return text(slide, l, t, w, I(0.3), txt, size=size, bold=True, color=color, spacing=2.0)

def dark(eb, title, sub=None, size=None):
    fills = {15: eb, 0: ""}
    if sub: fills[14] = sub
    s = add(9, fills); topblock(s)
    headline(s, title if isinstance(title, list) else [title], size=size)
    return s

def light(title, sub=None, bg=None, size=None, subw=11.8):
    s = add(19, {0: ""})
    if bg is not None:
        s.background.fill.solid(); s.background.fill.fore_color.rgb = bg
    headline(s, title if isinstance(title, list) else [title], size=size)
    if sub:
        text(s, s.shapes.title.left, I(1.15), I(subw), I(0.6), sub, size=18, color=MEDBLUE)
    return s


# ---------------------------------------------------------------- shorthand, inches in, shapes out
def T(s, x, y, w, h, paras, **k):
    """text() with plain inches."""
    return text(s, I(x), I(y), I(w), I(h), paras, **k)

def R(s, x, y, w, h, fill=None, line=None, lw=0.75, kind=MSO_SHAPE.RECTANGLE, alpha=None):
    """draw() with plain inches. kind=MSO_SHAPE.OVAL, DIAMOND, ROUNDED_RECTANGLE..."""
    return draw(s, kind, I(x), I(y), I(w), I(h), fill=fill, line=line, lw=lw, alpha=alpha)

def H(s, x1, y1, x2, y2, **k):
    """hairline() with plain inches."""
    return hairline(s, I(x1), I(y1), I(x2), I(y2), **k)

def dot(s, cx, cy, d, fill=None, line=None, lw=1.0):
    """A circle of diameter d centred on cx, cy. Put text in it with label()."""
    return R(s, cx - d / 2, cy - d / 2, d, d, fill=fill, line=line, lw=lw, kind=MSO_SHAPE.OVAL)

def chip(s, txt, x=10.35, y=0.55, w=2.3, color=ORANGE):
    """A status pill such as "Product position" or "Illustrative". Top right at
    y=0.55 on a dark slide. On a light slide, or under a long title, use y=1.17
    and pass subw= to light() so the standfirst stops short of it."""
    c = draw(s, MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(y), I(w), I(0.32), line=color, lw=1.0)
    c.adjustments[0] = 0.5
    return label(c, [[(txt, {"size": 11, "bold": True, "color": color})]])

def arcseg(s, cx, cy, d, a0, a1, color, thick=0.16):
    """One segment of a donut, clockwise from a0 to a1 degrees, where 270 is
    twelve o'clock. Leave a 1 to 2 degree gap between segments."""
    a = draw(s, MSO_SHAPE.BLOCK_ARC, I(cx - d / 2), I(cy - d / 2), I(d), I(d), fill=color)
    adjust(a, adj1=int((a0 % 360) * 60000), adj2=int((a1 % 360) * 60000), adj3=int(thick * 100000))
    return a
