"""Rehost CAB slides into the BMC shell: bring their layouts along onto the
shell master, copy each slide's tree and media, remap every r: id."""
import copy, hashlib, sys
from pptx import Presentation
from pptx.opc.package import Part
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.parts.slide import SlideLayoutPart
from pptx.oxml.ns import qn

SHELL, CAB, OUT = sys.argv[1:4]
PICKS = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else []
LAYOUT_ONLY = len(sys.argv) > 5
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

shell, cab = Presentation(SHELL), Presentation(CAB)
pkg = shell.part.package
master = shell.slide_masters[0]
print("shell slides before:", len(shell.slides))

# unique ids for new sldLayoutId entries
ids = [int(e.get("id")) for e in master._element.iter(qn("p:sldLayoutId"))]
ids += [int(e.get("id")) for e in shell.part._element.iter(qn("p:sldMasterId"))]
next_id = max(ids) + 1

media = {}
def copy_part(src):
    key = hashlib.sha1(src.blob).hexdigest()
    if key in media:
        return media[key]
    ext = str(src.partname).rsplit(".", 1)[-1]
    pn = pkg.next_partname("/ppt/media/cab%d." + ext)
    media[key] = Part(pn, src.content_type, pkg, src.blob)
    return media[key]

layout_map = {}
def bring_layout(cl):
    global next_id
    name = cl.name
    if name in layout_map:
        return layout_map[name]
    el = copy.deepcopy(cl._element)
    el.find(qn("p:cSld")).set("name", "CAB " + name)
    pn = pkg.next_partname("/ppt/slideLayouts/slideLayout%d.xml")
    from lxml import etree
    part = SlideLayoutPart.load(pn, cl.part.content_type, pkg, etree.tostring(el, xml_declaration=True, encoding="UTF-8", standalone=True))
    part.relate_to(master.part, RT.SLIDE_MASTER)
    rid = master.part.relate_to(part, RT.SLIDE_LAYOUT)   # link first, so new media names see this part
    lmap = {}
    for src_rid, rel in cl.part.rels.items():     # background art and other media
        if rel.reltype == RT.SLIDE_MASTER:
            continue
        if rel.is_external:
            lmap[src_rid] = part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            lmap[src_rid] = part.relate_to(copy_part(rel.target_part), rel.reltype)
    for e in part._element.iter():
        for k, v in list(e.attrib.items()):
            if k.startswith("{%s}" % RNS) and v in lmap:
                e.set(k, lmap[v])
    lst = master._element.find(qn("p:sldLayoutIdLst"))
    e = lst.makeelement(qn("p:sldLayoutId"), {"id": str(next_id), "{%s}id" % RNS: rid})
    lst.append(e); next_id += 1
    layout_map[name] = [l for l in master.slide_layouts if l.part is part][0]
    return layout_map[name]

for n in PICKS:
    cs = cab.slides[n - 1]
    lay = bring_layout(cs.slide_layout)
    if LAYOUT_ONLY:
        continue
    ns = shell.slides.add_slide(lay)
    for ch in list(ns._element):
        ns._element.remove(ch)
    for ch in cs._element:
        ns._element.append(copy.deepcopy(ch))
    rmap = {}
    for rid, rel in cs.part.rels.items():
        if rel.reltype in (RT.SLIDE_LAYOUT, RT.NOTES_SLIDE):
            continue
        if rel.is_external:
            rmap[rid] = ns.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            rmap[rid] = ns.part.relate_to(copy_part(rel.target_part), rel.reltype)
    for el in ns._element.iter():
        for k, v in list(el.attrib.items()):
            if k.startswith("{%s}" % RNS) and v in rmap:
                el.set(k, rmap[v])
    left = [v for el in ns._element.iter() for k, v in el.attrib.items()
            if k.startswith("{%s}" % RNS) and v not in ns.part.rels]
    print(n, "->", len(shell.slides), lay.name, "rels", len(rmap), "dangling", left or "none")

shell.save(OUT)
print("layouts now:", len(master.slide_layouts))
