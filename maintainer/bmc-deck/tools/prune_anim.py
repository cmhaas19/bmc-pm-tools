from pptx.oxml.ns import qn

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
