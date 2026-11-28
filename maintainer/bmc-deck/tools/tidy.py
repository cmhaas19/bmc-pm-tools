"""Housekeeping on the rehosted CAB patterns (slides 12-26 of the shell)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prune_anim import prune_anim
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.shapes import MSO_SHAPE_TYPE as T
SRC, OUT = sys.argv[1:3]
p = Presentation(SRC)
def walk(shapes):
    for sh in shapes:
        if sh.shape_type == T.GROUP:
            yield from walk(sh.shapes)
        else:
            yield sh
def drop(sh): sh._element.getparent().remove(sh._element)
for i in range(11, 26):
    s = p.slides[i]
    for sh in list(s.placeholders):           # empty body placeholders show prompt text in edit view
        if sh.placeholder_format.type is not None and sh.has_text_frame and not sh.text_frame.text.strip() \
           and sh.placeholder_format.idx not in (0,):
            drop(sh); print(i, "dropped empty placeholder", sh.name)
# Venn: a stray 'Modernization' label sits on top of the middle circle's label
for sh in list(p.slides[19].shapes):
    if sh.has_text_frame and sh.text_frame.text.strip() == "Modernization":
        drop(sh); print("19 dropped stray label")
# eyebrows that sit on the title line
for i in (23, 24):
    for sh in p.slides[i].shapes:
        if sh.has_text_frame and sh.text_frame.text.isupper() and abs(sh.top - Inches(0.56)) < Inches(0.05):
            sh.top = Inches(0.24); print(i, "eyebrow raised", sh.text_frame.text)
p.save(OUT)
# feature-screenshot: the standfirst ran under the screenshot
p = Presentation(OUT)
for sh in p.slides[20].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Run Windows"):
        sh.width = Inches(7.40); print("20 standfirst narrowed")
p.save(OUT)

# drop animation steps left pointing at deleted shapes
p = Presentation(OUT)
for i in range(11, 26):
    n = prune_anim(p.slides[i])
    if n: print(i, "pruned", n, "orphaned animation steps")
p.save(OUT)

# Title blocks. The CAB layouts bottom-anchor the title in a 0.63" box with no
# autofit, so a second line grows upward into the eyebrow in PowerPoint
# (LibreOffice renders it differently, so the contact sheet hides it). Anchor every
# title to the top so a second line grows down, and give it room for two lines.
from pptx.oxml.ns import qn as _qn
p = Presentation(OUT)
TITLE_TOP = {23: 0.62, 24: 0.62}            # these two carry an eyebrow above the title
EYEBROW = {23: 0.30, 24: 0.30, 25: 1.85}    # stat-bubbles keeps its eyebrow under a two-line title
for i in range(11, 26):
    s = p.slides[i]
    for sh in s.placeholders:
        if sh.placeholder_format.idx != 0:
            continue
        lay = {ph.placeholder_format.idx: ph for ph in s.slide_layout.placeholders}.get(0)
        l, t, w = sh.left, sh.top, sh.width
        sh.left, sh.top, sh.width, sh.height = l, t, w, Inches(1.25)
        if i in TITLE_TOP:
            sh.top = Inches(TITLE_TOP[i])
        bp = sh.text_frame._txBody.find(_qn("a:bodyPr"))
        bp.set("anchor", "t")
        print(i, "title top-anchored at", round(sh.top / 914400, 2))
    for sh in s.shapes:
        if not sh.has_text_frame:
            continue
        txt = sh.text_frame.text.strip()
        if i in EYEBROW and txt.isupper() and sh.height < Inches(0.4) and len(txt) > 6:
            sh.top = Inches(EYEBROW[i]); print(i, "eyebrow at", EYEBROW[i], txt)
        if txt.startswith("©") and sh.left < Inches(0.5):
            sh.left = Inches(1.45); print(i, "copyright moved clear of the logo")
p.save(OUT)
