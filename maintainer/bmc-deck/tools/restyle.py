"""Give the original 11 patterns the CAB look: purple wash on panels and cards,
indigo-to-rose rim on cards and chips, lilac card headings."""
import sys, copy
from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree
SRC, OUT = sys.argv[1:3]
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
E = 914400
NAVY = {"0B2C50", "0E3560", "123A63", "0B2E52", "1C3A63"}
WASH = ('<a:gradFill xmlns:a="%s" rotWithShape="1"><a:gsLst>'
        '<a:gs pos="0"><a:schemeClr val="accent3"><a:alpha val="0"/></a:schemeClr></a:gs>'
        '<a:gs pos="100000"><a:schemeClr val="accent6"><a:alpha val="34000"/></a:schemeClr></a:gs>'
        '</a:gsLst><a:lin ang="5400000" scaled="1"/></a:gradFill>') % A
RIM = ('<a:ln xmlns:a="%s" w="%d"><a:gradFill><a:gsLst>'
       '<a:gs pos="0"><a:srgbClr val="443598"/></a:gs><a:gs pos="100000"><a:srgbClr val="A5455B"/></a:gs>'
       '</a:gsLst><a:lin ang="9600000" scaled="0"/></a:gradFill></a:ln>')
def navy(fill):
    if fill is None: return False
    c = fill[0]
    if c.tag == qn("a:srgbClr"): return c.get("val") in NAVY
    if c.tag == qn("a:schemeClr"): return c.get("val") in ("accent3", "tx2")
    return False
def set_fill(sp, xml):
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:grpFill", "a:pattFill", "a:blipFill"):
        for f in sp.findall(qn(tag)): sp.remove(f)
    new = etree.fromstring(xml) if xml else etree.SubElement(sp, qn("a:noFill"))
    geom = sp.find(qn("a:prstGeom")) if sp.find(qn("a:prstGeom")) is not None else sp.find(qn("a:custGeom"))
    sp.remove(new) if new.getparent() is sp else None
    geom.addnext(new)
def set_rim(sp, w):
    old = sp.find(qn("a:ln"))
    new = etree.fromstring(RIM % (A, w))
    if old is not None:
        for k in ("cap", "cmpd", "algn"):
            if old.get(k): new.set(k, old.get(k))
        for child in old:                      # keep dash, joins, arrow heads
            if child.tag not in (qn("a:solidFill"), qn("a:gradFill"), qn("a:noFill")):
                new.append(copy.deepcopy(child))
        old.addprevious(new); sp.remove(old)
    else:
        fill = next((c for c in sp if c.tag in (qn("a:solidFill"), qn("a:gradFill"), qn("a:noFill"))), None)
        (fill if fill is not None else sp.find(qn("a:prstGeom"))).addnext(new)

p = Presentation(SRC)
count = {}
for i in range(11):
    s = p.slides[i]; n = 0
    for el in s._element.iter(qn("p:sp")):
        sp = el.find(qn("p:spPr"))
        if sp is None or sp.find(qn("a:prstGeom")) is None: continue
        if sp.find(qn("a:prstGeom")).get("prst") not in ("rect", "roundRect"): continue
        ext = sp.find(qn("a:xfrm") + "/" + qn("a:ext"))
        if ext is None: continue
        w, h = int(ext.get("cx")) / E, int(ext.get("cy")) / E
        fill = sp.find(qn("a:solidFill"))
        ln = sp.find(qn("a:ln"))
        has_line = ln is not None and ln.find(qn("a:noFill")) is None and len(ln)
        if navy(fill):
            if w * h >= 2.0 or w >= 8:
                set_fill(sp, WASH); set_rim(sp, 9525); n += 1
                for fx in sp.findall(qn("a:effectLst")):      # an orange glow turns the wash pink
                    for e in list(fx): fx.remove(e)
            elif h >= 0.25:
                set_fill(sp, None); set_rim(sp, 9525); n += 1
        elif fill is None and has_line and w * h >= 0.5 and ln.find(qn("a:solidFill")) is not None:
            set_rim(sp, int(ln.get("w") or 12700)); n += 1      # outline-only boxes
    count[i] = n
# card headings that were orange on the numbered timeline cards become lilac, as on the CAB step cards
s = p.slides[10]
for r in s._element.iter(qn("a:r")):
    rpr = r.find(qn("a:rPr"))
    if rpr is None: continue
    sf = rpr.find(qn("a:solidFill"))
    if sf is not None and len(sf) and (sf[0].get("val") in ("FF5A4D", "accent1")):
        sz = int(rpr.get("sz") or 0)
        if 1400 <= sz <= 2000:
            sf.remove(sf[0]); etree.SubElement(sf, qn("a:schemeClr")).set("val", "accent5")
print("restyled shapes per pattern:", count)
p.save(OUT)
