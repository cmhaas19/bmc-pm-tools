"""Fit the CAB cover (shell slide 27) for reuse: a wider title box anchored to
the bottom, ending just above the subtitle, so a long title grows upward into
the empty space instead of down onto the subtitle."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from pptx.util import Inches
from pptx.oxml.ns import qn
from prune_anim import prune_anim
SRC, OUT = sys.argv[1:3]
p = Presentation(SRC)
s = p.slides[26]
for sh in s.shapes:
    if not sh.has_text_frame:
        continue
    t = sh.text_frame.text.strip()
    if t.startswith("Welcome"):
        sh.left, sh.top, sh.width, sh.height = Inches(0.67), Inches(1.10), Inches(7.54), Inches(2.35)
        sh.text_frame._txBody.find(qn("a:bodyPr")).set("anchor", "b")
        print("title: 7.54in wide, bottom-anchored at 3.45in")
    elif t.startswith("Abhijit"):
        sh.left, sh.top, sh.width, sh.height = Inches(0.67), Inches(3.56), Inches(7.54), Inches(1.75)
        sh.text_frame._txBody.find(qn("a:bodyPr")).set("anchor", "t")
        print("subtitle pinned at 3.56in")
print("animation steps pruned:", prune_anim(s))
p.save(OUT)
