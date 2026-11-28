"""Reference build: DBA product process and release planning, for engineering
leaders. The design bar for every internal deck. Build with:
    python3 eng_leaders_v2_build.py      (writes deck.pptx in the working folder)
"""
import sys, os, math, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from bmc import *

OUT = os.path.join(os.getcwd(), "deck.pptx")

# ------------------------------------------------------------------ 1 cover
cover = use("cover")
cover_title(cover, "DBA product process and release planning")
retext(find(cover, "Abhijit"), "For engineering leaders, Q4 FY27 pilot")

# ------------------------------------------------------------------ 2 org map
s = dark("HOW PRODUCT IS ORGANIZED", "5 product areas, 3 engineering groups")
areas = [("Control-M SaaS", "Chris Haas", [0]), ("Control-M on-prem", "Erez Gordon", [1]),
         ("Add-ons and integrations", "Basil Faruqui", "addon"),
         ("Control-M AI and portfolio UX", "Orly Bulshtein", [2]),
         ("New bets", "Beacon, Managed Airflow, Agent Fabric. New products leader, open seat", [2])]
groups = [("SaaS", "Amir Arama", "VP Engineering, SaaS", "Add-ons: Archive Service, Workflow Insights"),
          ("On-prem", "Karol Smeczechowski", "VP R&D, on-prem", "Add-ons: MFT, MFTe"),
          ("UX, AI, new", "Sri Varadarajan", "VP R&D, UX, AI and new products", "Add-ons: Workload Change Manager")]
gy = [3.0, 4.45, 5.9]
gx = 7.55
orb(s, I(gx), I(4.45), I(4.6), strength=40)
for i, (name, lead, to) in enumerate(areas):
    y = 2.5 + i * 0.75
    is_add = to == "addon"
    T(s, 0.7, y, 4.0, 0.7, [[(name, {"bold": True, "size": 17, "color": ORANGE if is_add else WHITE})],
                           [(lead, {"size": 12, "color": TINT})]], after=1)
    dot(s, 4.95, y + 0.22, 0.14, fill=ORANGE if is_add else LILAC)
    targets = [0, 1, 2] if is_add else to
    for g in targets:
        c = H(s, 5.02, y + 0.22, gx - 0.6, gy[g], color=ORANGE if is_add else LILAC, w=1.0 if is_add else 1.25,
              alpha=None if not is_add else 85)
        if is_add:
            dashed(c)
for g, (short, vp, role, addons) in enumerate(groups):
    c = dot(s, gx, gy[g], 1.15, fill=MIDNIGHT, line=LILAC, lw=1.5)
    label(c, [[(short, {"bold": True, "size": 13})]])
    outline(s, gx, gy[g], 1.45, alpha=35)
    T(s, gx + 0.95, gy[g] - 0.48, 4.2, 1.1,
      [[(vp, {"bold": True, "size": 17})], [(role, {"size": 13, "color": TINT})],
       [(addons, {"size": 12, "color": ORANGE})]], after=1)
T(s, 0.7, 6.5, 11.5, 0.3, "Each group has its own capacity, list and cut line. Dashed lines are add-ons, built by the group that owns each one.",
  size=12, color=TINT)

# ------------------------------------------------------------------ 3 strategy meets evidence
s = dark("HOW WE DECIDE WHAT TO BUILD", [[("Themes are where ", None), ("strategy meets evidence", ORANGE)]], size=36)
bands = [("DBA Product Strategy", "Varnit, approved by AK. Reviewed twice a year"),
         ("Product line one-pagers", "Product leaders, refreshed each strategy review"),
         ("Mandates", "CEO or ELT through Varnit, between reviews"),
         ("Themes", "PMs form them, Varnit ranks them each quarter"),
         ("Features", "PMs write them, product leaders order them")]
bx, bw = 3.15, 7.05
for i, (name, own) in enumerate(bands):
    y = 2.5 + i * 0.74
    hi = name == "Themes"
    if hi:
        orb(s, I(bx + bw / 2), I(y + 0.31), I(7.5), color=PLUM, strength=40)
    b = R(s, bx, y, bw, 0.62, fill=MEDBLUE if not hi else MIDNIGHT, line=ORANGE if hi else None, lw=2.0,
          alpha=None if hi else 70)
    label(b, [[(name, {"bold": True, "size": 18 if hi else 16, "color": ORANGE if hi else WHITE})]],
          align=PP_ALIGN.LEFT, m=0.22)
    T(s, bx + 2.75, y + 0.2, bw - 2.95, 0.3, own, size=12, color=TINT, align=PP_ALIGN.RIGHT)
arrowhead(H(s, 2.75, 2.55, 2.75, 4.95, color=ORANGE, w=2.0))
T(s, 0.7, 2.5, 1.85, 1.6, [[("TOP-DOWN", {"bold": True, "size": 12, "color": ORANGE, "spc": 2})],
                           "Direction, mandates and the order of themes"], size=13, color=TINT, align=PP_ALIGN.RIGHT, after=3)
arrowhead(H(s, 10.6, 6.0, 10.6, 4.95, color=LILAC, w=2.0))
T(s, 10.8, 4.6, 1.9, 1.7, [[("BOTTOM-UP", {"bold": True, "size": 12, "color": LILAC, "spc": 2})],
                           "Discovery and evidence become features, grouped into themes"], size=13, color=TINT, after=3)
T(s, 0.7, 6.4, 12, 0.35, [[("Example mandate   ", {"bold": True, "color": ORANGE}),
                           ("The CEO's ask to close the Redwood competitive gaps in 6 months, ranked above all other work", {})]],
  size=13, color=TINT)

# ------------------------------------------------------------------ 4 lenses around the theme rank
s = dark("HOW WE DECIDE WHAT TO BUILD", [[("4 lenses", ORANGE), (" before Varnit ranks the themes", None)]], size=36)
cx, cy = 6.67, 4.45
orb(s, I(cx), I(cy), I(4.4), strength=45)
for d, a in ((3.3, 25), (2.8, 40)):
    outline(s, cx, cy, d, alpha=a)
hub = dot(s, cx, cy, 2.5, fill=MIDNIGHT, line=ORANGE, lw=2.0)
label(hub, [[("Portfolio", {"bold": True, "size": 17})], [("theme rank", {"bold": True, "size": 17})],
            [("Ranked once, confirmed each quarter", {"size": 11, "color": TINT})]], m=0.12, after=3)
lenses = [("Strategy", "Advance the product strategy", "Steady metric decline as users feel unheard"),
          ("Vision", "Build toward the vision, in prerequisite order", "Heavy new-bet spend while the core still has room"),
          ("Customer", "Solve the problems customers ask for", "Each request adds less, and low-adoption features pile up"),
          ("Business", "Move the drivers of our KPIs quickly", "Metric lifts that fade without real product gains")]
pos = [(0.7, 2.45, "l"), (9.05, 2.45, "r"), (0.7, 4.75, "l"), (9.05, 4.75, "r")]
for (name, purpose, sign), (x, y, side) in zip(lenses, pos):
    al = PP_ALIGN.LEFT if side == "l" else PP_ALIGN.RIGHT
    T(s, x, y, 3.6, 1.8, [[(name, {"bold": True, "size": 24})], [(purpose, {"size": 14, "color": TINT})],
                          [("TOO MUCH WEIGHT SHOWS AS", {"bold": True, "size": 10, "color": ORANGE, "spc": 1.5})],
                          [(sign, {"size": 13, "color": LILAC})]], align=al, after=4)
    ex = x + 3.75 if side == "l" else x - 0.15
    H(s, ex, y + 0.3, cx + (-1.15 if side == "l" else 1.15) * 0.8, cy + (-0.75 if y < 4 else 0.75), alpha=60)

# ------------------------------------------------------------------ 5 evidence sources around Aha! Discovery
s = light("PMs source evidence from 7 places", sub="Every source lands in Aha! Discovery, so evidence travels with the feature")
cx, cy, a, b = 4.6, 4.25, 2.55, 1.9
e = R(s, cx - a, cy - b, 2 * a, 2 * b, line=LILAC, lw=1.0, kind=MSO_SHAPE.OVAL)
e.line.dash_style = MSO_LINE.DASH
hub = dot(s, cx, cy, 1.9, fill=MIDNIGHT)
label(hub, [[("Aha!", {"bold": True, "size": 24})], [("Discovery", {"size": 14, "color": TINT})]])
srcs = ["Customers", "Prospects and lost deals", "Internal stakeholders", "Idea portals",
        "Competitive research", "Customer advisory board", "Product and business data"]
for k, name in enumerate(srcs):
    ang = math.radians(-64.3 + k * 360 / 7)
    px, py = cx + a * math.cos(ang), cy + b * math.sin(ang)
    dot(s, px, py, 0.2, fill=ORANGE if k == 0 else MEDBLUE)
    ox, oy = px + 0.32 * math.cos(ang), py + 0.36 * math.sin(ang)
    al = PP_ALIGN.CENTER if abs(math.cos(ang)) < 0.35 else (PP_ALIGN.LEFT if math.cos(ang) > 0 else PP_ALIGN.RIGHT)
    lx = ox - 0.9 if al == PP_ALIGN.CENTER else (ox if al == PP_ALIGN.LEFT else ox - 1.8)
    T(s, lx, oy - 0.22 if abs(math.cos(ang)) >= 0.35 else (oy - 0.05 if math.sin(ang) > 0 else oy - 0.5), 1.8, 0.6, name, size=14, bold=True, color=MIDNIGHT, align=al)
arrowhead(H(s, 7.35, cy, 9.15, cy, color=ORANGE, w=2.0))
T(s, 9.4, 3.35, 3.3, 2.2, [[("Evidence on ", {}), ("every feature", {"color": ORANGE})],
                           [("Any Feature Owner can open the evidence behind a feature in Aha!", {"size": 16, "bold": False, "color": MEDBLUE})]],
  size=28, bold=True, color=MIDNIGHT, after=10)

# ------------------------------------------------------------------ 6 tiers and the PRD
s = dark("HOW WE DECIDE WHAT TO BUILD", [[("Evidence and PRD depth ", None), ("scale with tier", ORANGE)]], size=36)
tiers = [("1", "New product, paid offering, or pricing or packaging change", "Full brief and 2 evidence sources", 5.4),
         ("2", "Other customer-facing features", "Full brief and 1 evidence source", 3.9),
         ("3", "Compatibility, lifecycle, security best practices", "Problem, type of work, value score", 3.1)]
for i, (n, what, need, w) in enumerate(tiers):
    y = 2.55 + i * 1.18
    figure(s, I(0.7), I(y - 0.12), I(0.9), I(1.0), n, size=60, color=ORANGE if i == 0 else LILAC)
    T(s, 1.65, y, 6.0, 0.35, [[("TIER " + n + "   ", {"bold": True, "color": LILAC, "spc": 1.5, "size": 11}), (what, {})]],
      size=12, color=TINT)
    bar = R(s, 1.65, y + 0.4, w, 0.5, fill=MEDBLUE)
    gradient(bar, [(0, LILAC, 100), (100, MEDBLUE, 100)], angle=0)
    label(bar, [[(need, {"bold": True, "size": 14})]], align=PP_ALIGN.LEFT, m=0.18)
T(s, 0.7, 6.15, 6.6, 0.5, "Bar length shows how much evidence each tier needs. Mandate features skip the evidence gate.",
  size=12, color=TINT)
p = box(s, I(7.95), I(2.4), I(4.7), I(4.3), "", style="panel", adj=0.04)
T(s, 8.25, 2.55, 4.2, 0.5, [[("PRD in Aha!", {"bold": True, "size": 22})],
                            [("DUE BEFORE PLANNING STARTS", {"bold": True, "size": 10, "color": ORANGE, "spc": 1.5})]], after=2)
fields = ["Problem, target customer and segment", "Evidence for the launch tier", "Value score, type of work and KPI",
          "Requirements, user stories, acceptance criteria", "Out of scope", "Security, compliance and legal",
          "Pricing, packaging and SKU impact", "Known dependencies on other orgs"]
T(s, 8.25, 3.3, 4.2, 2.0, fields, size=12, color=TINT, after=2)
H(s, 8.25, 5.3, 12.35, 5.3, alpha=50)
T(s, 8.25, 5.38, 4.2, 0.3, "READY FOR JIRA WHEN IT", size=10, bold=True, color=LILAC, spacing=1.5)
for j, c in enumerate(["Links to a theme or mandate", "Has the brief for its tier", "Has every required field",
                       "Is reviewed by its product leader"]):
    T(s, 8.25, 5.65 + j * 0.25, 4.2, 0.3, [[("✓  ", {"color": ORANGE, "bold": True}), (c, {})]],
      size=11, color=WHITE)

# ------------------------------------------------------------------ 7 value against effort
s = light([[("Features rank on ", None), ("value against effort", ORANGE)]], bg=CLOUD)
ox, oy, qw, qh = 1.5, 1.95, 3.0, 1.95
quads = [(0, 0, "Ranks first", "High value, low effort", WHITE, ORANGE, ORANGE),
         (1, 0, "High value, high effort", None, WHITE, None, MIDNIGHT),
         (0, 1, "Low value, low effort", None, WHITE, None, MIDNIGHT),
         (1, 1, "Don't do", "Ideas are set to Won't Do", MIDNIGHT, None, WHITE)]
for c, r, h1, h2, fill, ln, ink in quads:
    q = R(s, ox + c * (qw + 0.08), oy + r * (qh + 0.08), qw, qh, fill=fill, line=ln, lw=2.5)
    paras = [[(h1, {"bold": True, "size": 22 if h2 else 15, "color": ink})]]
    if h2:
        paras.append([(h2, {"size": 13, "color": ink if ink != ORANGE else MEDBLUE})])
    label(q, paras, after=3)
H(s, ox - 0.15, oy + 2 * qh + 0.2, ox + 2 * qw + 0.25, oy + 2 * qh + 0.2, color=MIDNIGHT, w=1.25)
H(s, ox - 0.15, oy + 2 * qh + 0.2, ox - 0.15, oy - 0.1, color=MIDNIGHT, w=1.25)
vt = T(s, -0.05, 3.85, 1.6, 0.3, "VALUE", size=11, bold=True, color=MEDBLUE, align=PP_ALIGN.CENTER, spacing=2)
vt.rotation = 270
T(s, 0.6, oy + 0.85, 0.75, 0.3, "4 or 5", size=11, color=MEDBLUE, align=PP_ALIGN.RIGHT)
T(s, 0.6, oy + qh + 0.95, 0.75, 0.3, "1 or 2", size=11, color=MEDBLUE, align=PP_ALIGN.RIGHT)
T(s, ox, oy + 2 * qh + 0.3, qw, 0.3, "XS or S", size=11, color=MEDBLUE, align=PP_ALIGN.CENTER)
T(s, ox + qw, oy + 2 * qh + 0.3, qw, 0.3, "L or XL", size=11, color=MEDBLUE, align=PP_ALIGN.CENTER)
T(s, ox, oy + 2 * qh + 0.58, 2 * qw, 0.3, "EFFORT", size=11, bold=True, color=MEDBLUE, align=PP_ALIGN.CENTER, spacing=2)
rx = 8.2
T(s, rx, 1.95, 4.4, 0.3, "Value, scored by the PM", size=15, bold=True, color=MIDNIGHT)
for k, v in enumerate("12345"):
    q = R(s, rx + k * 0.55, 2.35, 0.45, 0.45, fill=ORANGE if v in "45" else WHITE, line=None if v in "45" else LILAC)
    label(q, [[(v, {"bold": True, "size": 14, "color": WHITE if v in "45" else MEDBLUE})]], m=0)
T(s, rx, 3.05, 4.4, 0.3, "Effort, sized by engineering", size=15, bold=True, color=MIDNIGHT)
for k, v in enumerate(["XS", "S", "M", "L", "XL"]):
    q = R(s, rx + k * 0.55, 3.45, 0.45, 0.45, fill=MEDBLUE if k < 2 else WHITE, line=None if k < 2 else LILAC)
    label(q, [[(v, {"bold": True, "size": 12, "color": WHITE if k < 2 else MEDBLUE})]], m=0)
T(s, rx, 4.15, 4.4, 0.3, "Theme rank sets the order", size=15, bold=True, color=MIDNIGHT)
for k, t_ in enumerate(["Mandates first, without scoring", "Then each theme in rank order", "Until capacity runs out"]):
    n = dot(s, rx + 0.17, 4.72 + k * 0.42, 0.32, fill=MIDNIGHT)
    label(n, [[(str(k + 1), {"bold": True, "size": 11})]], m=0)
    T(s, rx + 0.5, 4.6 + k * 0.42, 4, 0.3, t_, size=14, color=MIDNIGHT)
T(s, rx, 5.95, 4.5, 0.8, "Most quarters have no mandates. Scaling work scores on what it unblocks, and routine tech debt stays in RTB.",
  size=12, color=MEDBLUE)

# ------------------------------------------------------------------ 8 release timeline
s = dark("THE RELEASE PROCESS", [[("6 to plan, 8 to build, 4 to test", None)]],
         sub="Then W13 and 3 release waves")
chip(s, "Adopted from Amir")
U = 0.575
def wx(u): return 0.7 + u * U
segs = [(0, 6, "Plan", "W-6 to W-1", MEDBLUE, WHITE), (6, 14, "Build", "W1 to W8, refinement every 2 weeks", LILAC, WHITE),
        (14, 18, "Test", "W9 to W12", TINT, MIDNIGHT), (18, 19, "W13", None, PLUM, WHITE), (19, 20.7, "Waves", None, ORANGE, WHITE)]
by = 3.85
for u0, u1, n, sub, fill, ink in segs:
    b = R(s, wx(u0) + 0.02, by, (u1 - u0) * U - 0.04, 0.8, fill=fill)
    paras = [[(n, {"bold": True, "size": 15, "color": ink})]]
    if sub:
        paras.append([(sub, {"size": 11, "color": ink})])
    label(b, paras if (u1 - u0) > 1.2 else [[(n, {"bold": True, "size": 11, "color": ink})]], align=PP_ALIGN.LEFT if (u1 - u0) > 2 else PP_ALIGN.CENTER, m=0.04)
for wk, u in (("W-6", 0), ("W-4", 2), ("W-2", 4), ("W1", 6), ("W3", 8), ("W5", 10), ("W7", 12), ("W9", 14), ("W11", 16), ("W13", 18)):
    H(s, wx(u), by + 0.8, wx(u), by + 0.92, alpha=60)
    T(s, wx(u) - 0.3, by + 0.95, 0.6, 0.25, wk, size=11, color=TINT, align=PP_ALIGN.CENTER)
for name, when, u, x0 in (("Quarterly Product Review", "End of W-1", 6, 1.9), ("Mid Release Review", "W6", 11.5, 6.0),
                          ("Launch Readiness Review", "End of W12", 18, 9.6)):
    d = R(s, wx(u) - 0.13, by - 0.13, 0.26, 0.26, fill=ORANGE, kind=MSO_SHAPE.DIAMOND)
    H(s, wx(u), by - 0.15, wx(u), 3.35, color=ORANGE, w=1.0)
    T(s, wx(u) - 1.4, 2.65, 2.8, 0.7, [[(name, {"bold": True, "size": 15})], [(when, {"size": 12, "color": TINT})]],
      align=PP_ALIGN.CENTER, after=1)
for name, when, u in (("Plan vs. actual", "W9", 14.5), ("Retro", "W11", 16.5)):
    R(s, wx(u) - 0.11, by + 0.69, 0.22, 0.22, fill=LILAC, kind=MSO_SHAPE.DIAMOND)
    T(s, wx(u) - 0.8, by + 1.25, 1.6, 0.6, [[(name, {"bold": True, "size": 13})], [(when, {"size": 11, "color": TINT})]],
      align=PP_ALIGN.CENTER)
T(s, wx(18.2), by + 1.25, 2.0, 0.8, "3 Sunday waves: Dev, then Test, then Production", size=12, color=TINT)
dashed(H(s, wx(12), 5.95, wx(17.8), 5.95, color=LILAC, w=1.0))
T(s, wx(12), 6.02, 3.4, 0.3, "Next quarter plans its W-6 to W-1 here", size=12, color=LILAC)
R(s, 0.75, 6.12, 0.18, 0.18, fill=ORANGE, kind=MSO_SHAPE.DIAMOND)
T(s, 1.0, 6.05, 3.2, 0.3, "Product milestones we're proposing", size=12, color=TINT)
R(s, 4.05, 6.12, 0.18, 0.18, fill=LILAC, kind=MSO_SHAPE.DIAMOND)
T(s, 4.3, 6.05, 2.2, 0.3, "Engineering reviews", size=12, color=TINT)

# ------------------------------------------------------------------ 9 three milestones
s = dark("THE RELEASE PROCESS", [[("We're proposing ", None), ("3 product milestones", ORANGE)]])
chip(s, "Product position")
U = 11.9 / 19
def tx(u): return 0.7 + u * U
cols = [("W-1", "Quarterly Product Review", "End of W-1, after PI Planning",
         ["Varnit chairs", "Pre-read 2 business days before", "Scope and capacity, announced"], 6),
        ("W6", "Mid Release Review", "W6",
         ["Varnit chairs", "Feature Owners' confidence status", "Scope changes and carry-over"], 11.5),
        ("W12", "Launch Readiness Review", "End of W12, after QA approves",
         ["Product leader for each area", "Launch plan and readiness checks", "Go, go with conditions or no-go"], 18)]
for i, (wk, name, when, items, u) in enumerate(cols):
    x = 0.7 + i * 4.15
    orb(s, I(x + 0.6), I(2.95), I(1.9), color=PLUM, strength=35)
    T(s, x, 2.4, 3.8, 0.9, wk, size=54, bold=True, color=ORANGE)
    T(s, x, 3.35, 3.8, 0.75, [[(name, {"bold": True, "size": 19})], [(when, {"size": 13, "color": LILAC})]], after=2)
    for j, it in enumerate(items):
        yy = 4.2 + j * 0.36
        H(s, x, yy, x + 3.7, yy, alpha=40)
        T(s, x, yy + 0.06, 3.7, 0.3, it, size=14, color=TINT)
    H(s, x + 0.35, 5.35, tx(u), 5.82, color=ORANGE, w=1.0)
for u0, u1, n, fill in ((0, 6, "Plan", MEDBLUE), (6, 14, "Build", LILAC), (14, 18, "Test", TINT), (18, 19, "", PLUM)):
    b = R(s, tx(u0) + 0.02, 5.85, (u1 - u0) * U - 0.04, 0.32, fill=fill)
    label(b, [[(n, {"bold": True, "size": 12, "color": MIDNIGHT if fill == TINT else WHITE})]], align=PP_ALIGN.LEFT, m=0.1)
for wk, u in (("W-6", 0), ("W1", 6), ("W9", 14), ("W13", 18)):
    T(s, tx(u), 6.22, 0.8, 0.25, wk, size=11, color=TINT)
for u in (6, 11.5, 18):
    R(s, tx(u) - 0.12, 5.73, 0.24, 0.24, fill=ORANGE, kind=MSO_SHAPE.DIAMOND)

# ------------------------------------------------------------------ 10 planning weeks with exit tests
s = light([[("Each planning week ends with an ", None), ("exit test", ORANGE)]],
          sub="Six weeks from the PRD gate to committed scope", subw=8.8)
chip(s, "W-6 PRD gate: product position", x=9.7, y=1.17, w=2.95)
wks = [("W-6", "Rank and send", ["Varnit confirms the theme rank", "Complete PRDs go to Jira", "Feature Owners named, sized RTB submitted"],
        "Complete PRD and a Feature Owner"),
       ("W-5", "Approve, size", ["Engineering and QA approve or send back", "T-shirt size for every feature", "Asks filed, RTB ranked"],
        "Approved and sized"),
       ("W-4", "Rank", ["Solution approach, epics, stories", "Informed estimates", "Product and engineering rank the list"],
        "Ranked, with an expected cut line"),
       ("W-3", "Specs", ["Lead dev or architect writes the SRS", "QA writes the STP", "Resolving org ranks asks"],
        "SRS and STP drafted"),
       ("W-2", "Cut", ["SRS and STP signed off", "Joint cut line, flagged asks settled", "Everyone hears what's out"],
        "Final scope for each org"),
       ("W-1", "Commit", ["PI Planning in each org", "Joint session for cross-org work", "Docs dates locked, QPR at week's end"],
        "Committed scope announced")]
cw = 1.93
H(s, 0.7, 2.6, 12.65, 2.6, color=LILAC, w=1.5)
for i, (wk, step, items, ex) in enumerate(wks):
    x = 0.7 + i * (cw + 0.074)
    T(s, x, 1.8, cw, 0.7, wk, size=36, bold=True, color=ORANGE if i == 0 else MIDNIGHT)
    dot(s, x + 0.12, 2.6, 0.2, fill=ORANGE if i == 0 else MEDBLUE)
    T(s, x, 2.75, cw, 0.35, step, size=16, bold=True, color=MEDBLUE)
    T(s, x, 3.15, cw - 0.1, 1.9, items, size=12, color=MIDNIGHT, after=5)
    st = R(s, x, 5.2, cw, 1.05, fill=MIDNIGHT)
    label(st, [[("EXIT TEST", {"bold": True, "size": 10, "color": ORANGE, "spc": 1.5})], [(ex, {"bold": True, "size": 13})]],
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, m=0.14, after=3)

# ------------------------------------------------------------------ 11 worked example: inputs to a group list
s = dark("WORKED EXAMPLE", [[("One portfolio order, ", None), ("one list per group", ORANGE)]], size=36)
chip(s, "Illustrative")
eyebrow(s, I(0.7), I(2.45), I(4), "INPUTS AT W-6", color=LILAC, size=11)
T(s, 0.7, 2.8, 4, 0.35, "Mandates", size=16, bold=True, color=ORANGE)
m = box(s, I(0.7), I(3.18), I(4.2), I(0.45), "Mandate A: close the Redwood gaps", style="chip", size=13,
        color=WHITE, bold=True, align=PP_ALIGN.LEFT, mx=0.18)
T(s, 0.7, 3.7, 4.2, 0.3, "Arrived after the strategy review. Most quarters have none.", size=12, color=TINT)
T(s, 0.7, 4.2, 4, 0.35, "Theme rank", size=16, bold=True, color=LILAC)
for k in range(4):
    y = 4.6 + k * 0.43
    n = dot(s, 0.88, y + 0.18, 0.34, fill=LILAC)
    label(n, [[(str(k + 1), {"bold": True, "size": 12})]], m=0)
    T(s, 1.25, y + 0.04, 3, 0.3, "Theme %d" % (k + 1), size=15, color=WHITE)
eyebrow(s, I(6.4), I(2.45), I(6), "SAAS GROUP LIST, BEFORE SIZING", color=LILAC, size=11)
feats = [("A", "Mandate A"), ("B", "Mandate A"), ("C", "Theme 1"), ("D", "Theme 1"), ("E", "Theme 2"), ("F", "Theme 2"),
         ("G", "Theme 3"), ("H", "Theme 4")]
for k, (f, tag) in enumerate(feats):
    y = 2.8 + k * 0.44
    row = box(s, I(6.4), I(y), I(6.25), I(0.38), "Feature " + f, style="panel", size=14, bold=True,
              align=PP_ALIGN.LEFT, mx=0.18, adj=0.12)
    mand = tag.startswith("Mandate")
    t = R(s, 11.15, y + 0.06, 1.35, 0.26, fill=ORANGE if mand else MEDBLUE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)
    t.adjustments[0] = 0.5
    label(t, [[(tag, {"bold": True, "size": 11})]], m=0)
arrowhead(H(s, 4.95, 3.4, 6.3, 3.24, color=ORANGE, w=1.5))
arrowhead(H(s, 4.3, 5.25, 6.3, 5.0, color=LILAC, w=1.5))
T(s, 6.4, 6.4, 6.3, 0.3, "Every feature arrives with a complete PRD and a value score.", size=12, color=TINT)

# ------------------------------------------------------------------ 12 size, rank, cut
s = dark("WORKED EXAMPLE", [[("Size, rank by theme, ", None), ("then cut", ORANGE)]])
chip(s, "Illustrative, joint cut line adopted", x=9.45, w=3.2)
T(s, 0.7, 2.4, 5, 0.3, "1   Score and size", size=14, bold=True, color=LILAC)
mx0, my0, mw, mh = 1.05, 2.85, 4.4, 3.1
R(s, mx0, my0, mw / 2, mh / 2, line=ORANGE, lw=1.5)
R(s, mx0 + mw / 2, my0 + mh / 2, mw / 2, mh / 2, fill=CARD)
T(s, mx0 + 0.1, my0 + 0.08, 2, 0.3, "Ranks first", size=11, bold=True, color=ORANGE)
T(s, mx0 + mw / 2 + 0.1, my0 + mh - 0.35, 2, 0.3, "Don't do", size=11, bold=True, color=TINT)
H(s, mx0, my0 + mh, mx0 + mw, my0 + mh, alpha=70); H(s, mx0, my0, mx0, my0 + mh, alpha=70)
vt = T(s, 0.05, 4.25, 1.2, 0.3, "VALUE", size=10, bold=True, color=TINT, align=PP_ALIGN.CENTER, spacing=2); vt.rotation = 270
T(s, mx0, my0 + mh + 0.05, mw, 0.25, "EFFORT", size=10, bold=True, color=TINT, align=PP_ALIGN.CENTER, spacing=2)
eff = {"XS": 0, "S": 1, "M": 2, "L": 3, "XL": 4}
pts = [("C", 5, "S", True), ("G", 4, "XS", False), ("E", 4, "L", True), ("D", 3, "M", True), ("H", 2, "S", False), ("F", 2, "XL", False)]
for f, v, z, hi in pts:
    px = mx0 + 0.45 + eff[z] * (mw - 0.9) / 4
    py = my0 + mh - 0.35 - (v - 1) * (mh - 0.7) / 4
    d = dot(s, px, py, 0.44, fill=LILAC if hi else WHITE)
    label(d, [[(f, {"bold": True, "size": 13, "color": WHITE if hi else MIDNIGHT})]], m=0)
    T(s, px + 0.27, py - 0.13, 0.9, 0.25, "%d, %s" % (v, z), size=11, color=TINT)
dot(s, 1.15, 6.37, 0.16, fill=LILAC); T(s, 1.3, 6.25, 1.6, 0.3, "Themes 1 and 2", size=11, color=TINT)
dot(s, 2.95, 6.37, 0.16, fill=WHITE); T(s, 3.1, 6.25, 1.6, 0.3, "Themes 3 and 4", size=11, color=TINT)
T(s, 1.05, 6.52, 4.6, 0.3, "A and B serve a mandate, so they skip scoring.", size=11, color=TINT)
T(s, 6.15, 2.4, 6, 0.3, "2   Rank by theme, then cut against capacity", size=14, bold=True, color=LILAC)
sz = {"XS": 0.45, "S": 0.8, "M": 1.25, "L": 1.8, "XL": 2.4}
rows = [("Mandates", "A", "M"), ("", "B", "L"), ("Theme 1", "C", "S"), ("", "D", "M"), ("Theme 2", "E", "L"),
        ("CUT", None, None), ("Theme 3", "G", "XS"), ("Theme 4", "H", "S")]
y = 2.85
for grp, f, z in rows:
    if grp == "CUT":
        dashed(H(s, 6.15, y + 0.08, 12.65, y + 0.08, color=ORANGE, w=1.75))
        T(s, 7.4, y + 0.15, 5.2, 0.3, "Cut line at W-2, drawn by product and engineering together", size=11, bold=True, color=ORANGE)
        y += 0.5
        continue
    below = f in "GH"
    if grp:
        T(s, 6.15, y + 0.06, 1.15, 0.3, grp, size=12, bold=True, color=LILAC if not below else MUTED)
    T(s, 7.4, y + 0.05, 1.2, 0.3, "Feature " + f, size=13, bold=True, color=WHITE if not below else MUTED)
    b = R(s, 8.65, y, sz[z], 0.36, fill=LILAC if not below else None, line=None if not below else MUTED)
    label(b, [[(z, {"bold": True, "size": 11, "color": WHITE if not below else MUTED})]], m=0)
    y += 0.4
rtb = box(s, I(11.35), I(2.85), I(1.3), I(1.95), "", style="panel", adj=0.06)
label(rtb, [[("RTB", {"bold": True, "size": 18})], [("20% or more", {"size": 12, "color": ORANGE, "bold": True})],
            [("KTLO, support, PSG requests, platform work", {"size": 11, "color": TINT})]], m=0.1, after=3)
T(s, 6.15, 6.3, 6.5, 0.6, "G scores 4 at XS but sits in Theme 3, so it ranks after Themes 1 and 2 and misses the line. F is don't do.",
  size=12, color=TINT)

# ------------------------------------------------------------------ 13 asks between orgs
s = light([[("Asks between orgs ", None), ("follow the cut line", ORANGE)]], bg=CLOUD)
chip(s, "Adopted from Amir", x=10.35, y=1.17)
steps = [("Ask filed", "The asking org marks another org as involved, with a target quarter"),
         ("Ranked", "The resolving org sizes and ranks it with its own work by W-5"),
         ("Cut line answers", "Above the line at W-2 is a yes, below means not this quarter"),
         ("Flagged if cut", "The tool flags an ask the asking org needs that the other org cut"),
         ("Escalated", "The 2 orgs first, then VPs and PM leaders, then Varnit decides")]
xs = [1.75 + i * 2.45 for i in range(5)]
H(s, xs[0], 2.35, xs[3], 2.35, color=LILAC, w=2.0)
dashed(H(s, xs[3], 2.35, xs[4], 2.35, color=ORANGE, w=2.0))
for i, (n, d_) in enumerate(steps):
    last = i == 4
    c = dot(s, xs[i], 2.35, 0.85, fill=ORANGE if last else MIDNIGHT)
    label(c, [[(str(i + 1), {"bold": True, "size": 22})]], m=0)
    T(s, xs[i] - 1.15, 2.95, 2.3, 1.6, [[(n, {"bold": True, "size": 17, "color": ORANGE if last else MIDNIGHT})],
                                       [(d_, {"size": 13, "color": MEDBLUE})]], align=PP_ALIGN.CENTER, after=4)
T(s, 0.7, 4.55, 4, 0.3, "AND ALWAYS", size=11, bold=True, color=MEDBLUE, spacing=2)
rules = [("Logged", "Every decision is recorded on the ask"), ("Late asks", "Wait a quarter unless a VP pulls one in"),
         ("Cross-org features", "The Feature Owner leads a squad across orgs"), ("Shared features", "One joint session at W-1 covers them")]
for j, (h1, d_) in enumerate(rules):
    x = 0.7 + j * 3.03
    H(s, x, 4.95, x + 2.83, 4.95, color=MEDBLUE, w=1.5)
    T(s, x, 5.1, 2.83, 1.0, [[(h1, {"bold": True, "size": 17, "color": MIDNIGHT})], [(d_, {"size": 14, "color": MEDBLUE})]], after=3)

# ------------------------------------------------------------------ 14 the QPR
s = dark("THE RELEASE PROCESS", [[("The QPR is a ", None), ("joint review", ORANGE), (" at the end of W-1", None)]], size=36)
chip(s, "Product position")
orb(s, I(2.55), I(3.6), I(3.6), strength=45)
outline(s, 2.55, 3.6, 2.75, alpha=30)
r = dot(s, 2.55, 3.6, 2.45, fill=MIDNIGHT, line=ORANGE, lw=2.0)
label(r, [[("End of", {"bold": True, "size": 20})], [("W-1", {"bold": True, "size": 34, "color": ORANGE})], [("after PI Planning", {"size": 13, "color": TINT})]], after=2)
T(s, 0.7, 5.0, 3.9, 0.9, ["Varnit chairs", "Pre-read 2 business days before", "In hours both Tel Aviv and US work"],
  size=13, color=TINT, align=PP_ALIGN.CENTER, after=2)
T(s, 0.7, 5.95, 3.9, 0.6, [[("AUDIENCE  ", {"bold": True, "size": 10, "color": ORANGE, "spc": 1.5}),
                            ("AK, Product Marketing, product and engineering leaders, cross-functional leaders, PMO", {})]],
  size=12, color=TINT, align=PP_ALIGN.CENTER)
agenda = [("What we learned", "KPI progress from each KPI owner", None),
          ("Mandates", "Status of each mandate", None),
          ("Decisions needed", "Decisions needed from Varnit, including stage gates", None),
          ("Committed scope", "By mandate and theme, and what fell below each cut line", "What each group committed at PI Planning"),
          ("Capacity", None, "By category against the target split and last quarter"),
          ("Asks between orgs", None, "Asks committed to other orgs"),
          ("Roadmap changes", "Changes since the last review", None),
          ("Idea disposition", "Idea volumes, triage and dispositions", None)]
for k, (n, prod, eng) in enumerate(agenda):
    col, row = divmod(k, 4)
    x, y = 5.3 + col * 3.8, 2.4 + row * 0.95
    H(s, x, y, x + 3.55, y, alpha=40)
    T(s, x, y + 0.08, 0.45, 0.4, str(k + 1), size=20, bold=True, color=ORANGE)
    T(s, x + 0.45, y + 0.1, 3.1, 0.35, n, size=16, bold=True)
    paras = []
    if prod: paras.append([(prod, {"color": TINT})])
    if eng: paras.append([(eng, {"color": LILAC})])
    T(s, x + 0.45, y + 0.42, 3.1, 0.55, paras, size=11, after=1)
dot(s, 5.38, 6.67, 0.14, fill=TINT); T(s, 5.52, 6.55, 1.8, 0.3, "Product brings", size=11, color=TINT)
dot(s, 7.18, 6.67, 0.14, fill=LILAC); T(s, 7.32, 6.55, 2.2, 0.3, "Engineering brings", size=11, color=LILAC)

# ------------------------------------------------------------------ 15 meetings at a glance
s = light("Meetings at a glance")
VP_, EL, PL, BO = PLUM, MEDBLUE, ORANGE, MIDNIGHT
for k, (c, n) in enumerate(((VP_, "Chaired by Varnit"), (EL, "Chaired by engineering leaders"),
                            (PL, "Chaired by product leaders"), (BO, "Product and engineering together"))):
    dot(s, 0.82 + k * 3.05, 1.3, 0.18, fill=c)
    T(s, 1.0 + k * 3.05, 1.18, 2.8, 0.3, n, size=12, color=MEDBLUE)
gx0, gx1 = 3.9, 9.4
WK = (gx1 - gx0) / 19.5
def mx(u): return gx0 + (u + 0.5) * WK
top, rh = 2.0, 0.335
R(s, gx0, top - 0.3, 6 * WK, 13 * rh + 0.3, fill=CLOUD)
R(s, gx0 + 14 * WK, top - 0.3, 5.5 * WK, 13 * rh + 0.3, fill=SKY)
for lbl, u0, u1 in (("PLANNING", 0, 6), ("BUILD", 6, 14), ("TEST AND RELEASE", 14, 19.5)):
    T(s, gx0 + u0 * WK, top - 0.27, (u1 - u0) * WK, 0.25, lbl, size=10, bold=True, color=MEDBLUE, align=PP_ALIGN.CENTER, spacing=1.5)
T(s, 9.6, top - 0.27, 3, 0.25, "DECIDES OR PRODUCES", size=10, bold=True, color=MEDBLUE, spacing=1.5)
mt = [("Strategy review, twice a year", [None], VP_, "Tested strategy, theme rank"),
      ("Theme rank confirmation", [0], VP_, "Confirmed theme rank"),
      ("Group list ranking", [2], EL, "Ranked list, expected cut line"),
      ("Cut line review", [4], BO, "Final scope for each group"),
      ("PI Planning", [5], EL, "Committed sprints, docs dates"),
      ("Joint session", [5], EL, "Plan for cross-org features"),
      ("Quarterly Product Review", [5.4], VP_, "Announced scope and capacity"),
      ("Idea walkthrough", [6.5], PL, "How ideas were handled"),
      ("Plan refinement", [7, 9, 11, 13], EL, "Updated plan, confidence status"),
      ("Mid Release Review", [11], VP_, "Scope changes, carry-over"),
      ("Plan vs. actual", [14], EL, "Variance and actions"),
      ("Retrospective", [16], EL, "Changes for next quarter"),
      ("Launch Readiness Review", [17.5], PL, "Go, go with conditions, no-go")]
for k, (n, us, c, out) in enumerate(mt):
    y = top + k * rh
    if k:
        H(s, 0.7, y, 12.65, y, color=LILAC, alpha=35)
    T(s, 0.7, y + 0.07, 3.1, 0.25, n, size=12, bold=True, color=MIDNIGHT)
    T(s, 9.6, y + 0.07, 3.1, 0.25, out, size=12, color=MEDBLUE)
    for u in us:
        if u is None:
            dot(s, mx(12), y + rh / 2, 0.2, line=c, lw=1.5)
            T(s, mx(12) + 0.15, y + 0.07, 1.6, 0.25, "W7, prior quarter", size=11, color=MEDBLUE)
        else:
            dot(s, mx(u), y + rh / 2, 0.2, fill=c)
for wk, u in (("W-6", 0), ("W-4", 2), ("W-2", 4), ("W1", 6), ("W3", 8), ("W5", 10), ("W7", 12), ("W9", 14), ("W11", 16), ("W13", 18)):
    T(s, mx(u) - 0.3, top + 13 * rh + 0.05, 0.6, 0.25, wk, size=11, color=MEDBLUE, align=PP_ALIGN.CENTER)
T(s, 0.7, 6.75, 12, 0.3, "Dropped from the DBA model: the weekly dependency forum and the W-4 joint pass.", size=11, color=MEDBLUE)

# ------------------------------------------------------------------ 16 strategy reviewed twice a year
s = light([[("The strategy is reviewed ", None), ("twice a year", ORANGE)]], bg=CLOUD,
          sub="Each review ends before W-6 of the July and January releases", subw=9.3)
chip(s, "Product position", x=10.35, y=1.17)
D0, D1 = dt.date(2026, 12, 1), dt.date(2028, 2, 1)
cx0, cx1 = 2.75, 12.65
def dx(d): return cx0 + (d - D0).days / (D1 - D0).days * (cx1 - cx0)
for (a_, b_), lab in (((dt.date(2027, 1, 31), dt.date(2027, 2, 28)), "Review 1   Jan 31 to Feb 28"),
                      ((dt.date(2027, 8, 1), dt.date(2027, 8, 29)), "Review 2   Aug 1 to Aug 29")):
    R(s, dx(a_), 2.0, dx(b_) - dx(a_), 2.2, fill=ORANGE, alpha=18)
    T(s, dx(a_), 1.75, 3, 0.25, lab, size=11, bold=True, color=ORANGE)
rels = [("April 2027 release", dt.date(2026, 11, 29)), ("July 2027 release", dt.date(2027, 2, 28)),
        ("October 2027 release", dt.date(2027, 5, 30)), ("January 2028 release", dt.date(2027, 8, 29))]
for k, (n, w6) in enumerate(rels):
    y = 2.2 + k * 0.48
    T(s, 0.7, y + 0.02, 2.0, 0.3, n, size=13, bold=True, color=MIDNIGHT)
    ph = [(w6, 42, MEDBLUE), (w6 + dt.timedelta(42), 56, LILAC), (w6 + dt.timedelta(98), 28, TINT), (w6 + dt.timedelta(126), 14, ORANGE)]
    for st, days, c in ph:
        a_ = max(st, D0); b_ = min(st + dt.timedelta(days), D1)
        if b_ > a_:
            R(s, dx(a_), y, dx(b_) - dx(a_) - 0.02, 0.32, fill=c)
for mth in range(14):
    d = dt.date(2026 + (11 + mth) // 12, (11 + mth) % 12 + 1, 1)
    H(s, dx(d), 4.15, dx(d), 4.25, color=MEDBLUE, alpha=60)
    T(s, dx(d), 4.25, 0.7, 0.25, d.strftime("%b"), size=11, color=MEDBLUE)
for k, (c, n) in enumerate(((MEDBLUE, "Plan"), (LILAC, "Build"), (TINT, "Test"), (ORANGE, "W13 and waves"))):
    R(s, 0.72, 2.25 + 4 * 0.48 + k * 0.0, 0, 0)  # spacer, no-op
T(s, 0.7, 4.85, 4, 0.3, "REVIEW 1, WEEK BY WEEK", size=11, bold=True, color=MEDBLUE, spacing=2)
H(s, 0.7, 5.45, 12.65, 5.45, color=MEDBLUE, w=1.5)
wk = [("W4", "Jan 31", "Draft shared with engineering leaders", False), ("W6", "Feb 14", "Engineering feedback due", False),
      ("W7", "Feb 21", "Strategy review", True), ("W8", "Feb 28", "July release W-6: theme rank confirmed", False)]
for k, (w_, d_, t_, hi) in enumerate(wk):
    x = 1.2 + k * 3.0
    R(s, x - 0.14, 5.31, 0.28, 0.28, fill=ORANGE if hi else MEDBLUE, kind=MSO_SHAPE.DIAMOND)
    T(s, x - 0.2, 5.65, 2.8, 0.75, [[(w_ + "  " + d_, {"bold": True, "size": 15, "color": ORANGE if hi else MIDNIGHT})],
                                   [(t_, {"size": 13, "color": MEDBLUE})]], after=2)
T(s, 0.7, 6.55, 12, 0.3, "Review 2 runs the same weeks before the January 2028 release: Aug 1, 15, 22 and 29.", size=11, color=MEDBLUE)

# ------------------------------------------------------------------ 17 Aha! and Jira
s = dark("THE RELEASE PROCESS", [[("We stay on Aha!, with ", None), ("2-way Jira sync", ORANGE)]], size=36)
for x0, name, items in ((0.7, "Aha!", ["Strategy and mandates", "Theme rank", "Ideas and customer conversations",
                                         "Opportunity briefs and value scores", "PRD fields", "Roadmaps"]),
                        (8.35, "Jira", ["Group lists and RTB", "Jira features and approvals", "Estimates, epics and stories",
                                         "Asks between orgs", "Confidence status"])):
    orb(s, I(x0 + 2.15), I(4.3), I(4.6), strength=35)
    box(s, I(x0), I(2.45), I(4.3), I(3.75), "", style="panel", adj=0.05)
    T(s, x0 + 0.3, 2.6, 3.8, 0.7, name, size=36, bold=True, color=ORANGE if name == "Aha!" else WHITE)
    for j, it in enumerate(items):
        y = 3.4 + j * 0.42
        H(s, x0 + 0.3, y, x0 + 4.0, y, alpha=35)
        T(s, x0 + 0.3, y + 0.08, 3.8, 0.3, it, size=14, color=TINT)
pm = box(s, I(8.65), I(5.62), I(3.7), I(0.42), "PMO release tool reads release state from Jira", style="chip", size=12, color=LILAC)
arrowhead(H(s, 5.15, 3.55, 8.2, 3.55, color=ORANGE, w=2.25))
T(s, 5.15, 3.0, 3.05, 0.5, "Feature sent once at W-6", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
arrowhead(dashed(H(s, 8.2, 4.75, 5.15, 4.75, color=LILAC, w=1.75)))
T(s, 5.15, 4.9, 3.05, 0.9, [[("Doesn't sync back today", {"bold": True, "size": 14, "color": LILAC})],
                            [("2-way sync is part of the Aha! re-implementation", {"size": 12, "color": TINT})]],
  align=PP_ALIGN.CENTER, after=2)
T(s, 0.7, 6.4, 12, 0.3, "Until 2-way sync is in place, PMs copy Jira changes into Aha!, so engineering never enters anything twice.",
  size=13, color=TINT)

# ------------------------------------------------------------------ 18 12 differences
s = light([[("12 differences, ", None), ("4 still open", ORANGE)]])
cx, cy, dd = 2.1, 3.25, 2.6
arcseg(s, cx, cy, dd, 271, 389, ORANGE)
arcseg(s, cx, cy, dd, 31, 179, MEDBLUE)
arcseg(s, cx, cy, dd, 181, 269, LILAC)
T(s, cx - 1.0, cy - 0.6, 2.0, 0.9, "4", size=66, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
T(s, cx - 1.0, cy + 0.35, 2.0, 0.3, "still open", size=15, color=MIDNIGHT, align=PP_ALIGN.CENTER)
for k, (c, n, cnt) in enumerate(((ORANGE, "Open", 4), (MEDBLUE, "Adopted", 5), (LILAC, "Combined", 3))):
    dot(s, 0.85, 5.08 + k * 0.33, 0.17, fill=c)
    T(s, 1.05, 4.95, 3.0, 0.3, "", size=1)
    T(s, 1.05, 4.96 + k * 0.33, 3.0, 0.3, [[("%d  " % cnt, {"bold": True}), (n, {})]], size=13, color=MIDNIGHT)
T(s, 0.7, 6.0, 3.3, 0.9, "Open: product holds its position and we need to align. Adopted: we take Amir's version. Combined: Amir's mechanism, part of the DBA model.",
  size=11, color=MEDBLUE)
diffs = [("Ranking", "Varnit ranks mandates and themes, groups rank at W-4", "Open"),
         ("PRD timing", "Complete PRD before W-6, then engineering sizes it", "Open"),
         ("Requirements ownership", "PM writes the PRD, the Feature Owner owns the SRS", "Open"),
         ("Governance after cut", "Confidence status, MRR and LRR through release", "Open"),
         ("Pilot calendar", "Sunday weeks, W-6 starts Nov 29", "Adopted"),
         ("Release shape", "8 build, 4 test, W13 and 3 waves, GA at the production wave", "Adopted"),
         ("Cut line owner", "Product and engineering leaders together", "Adopted"),
         ("RTB floor", "20% floor, reported in product's 10 capacity categories", "Combined"),
         ("Feature Owner", "Full scope, with squads for cross-org work", "Adopted"),
         ("Asks between orgs", "Tool flags cut asks, no standing forum", "Adopted"),
         ("Release tool", "The PMO tool tracks release state from Jira", "Combined"),
         ("Org map", "5 product areas across 3 groups, add-ons across all 3", "Combined")]
col = {"Open": ORANGE, "Adopted": MEDBLUE, "Combined": LILAC}
for k, (n, d_, st) in enumerate(diffs):
    y = 1.85 + k * 0.4
    if k == 4:
        H(s, 4.3, y - 0.02, 12.65, y - 0.02, color=ORANGE, w=1.25)
    elif k:
        H(s, 4.3, y, 12.65, y, color=LILAC, alpha=35)
    T(s, 4.3, y + 0.08, 0.4, 0.3, str(k + 1), size=12, bold=True, color=ORANGE if st == "Open" else MEDBLUE)
    T(s, 4.7, y + 0.08, 2.4, 0.3, n, size=12, bold=True, color=MIDNIGHT)
    T(s, 7.1, y + 0.09, 4.4, 0.3, d_, size=11, color=MEDBLUE)
    c = R(s, 11.6, y + 0.07, 1.05, 0.26, fill=col[st] if st == "Open" else None, line=None if st == "Open" else col[st],
          kind=MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.0)
    c.adjustments[0] = 0.5
    label(c, [[(st, {"bold": True, "size": 10, "color": WHITE if st == "Open" else col[st]})]], m=0)

# ------------------------------------------------------------------ 19 4 points to align on
s = dark("WHERE WE ALIGN", [[("4 points", ORANGE), (" to align on", None)]])
box(s, I(6.2), I(2.35), I(3.3), I(4.0), "", style="panel", adj=0.04)
for x, h_, c in ((3.15, "AMIR'S PROPOSAL", LILAC), (6.45, "DBA MODEL", ORANGE), (9.75, "WHAT ENGINEERING GETS", WHITE)):
    T(s, x, 2.5, 3.0, 0.3, h_, size=11, bold=True, color=c, spacing=1.5)
pts4 = [("Ranking", "Varnit ranks every CTB item into one list, locked at W-6",
         "Varnit ranks mandates and themes, and groups rank sized work by theme at W-4",
         "Engineering ranks with product, on sized work"),
        ("PRD timing", "Draft sized at W-7, PRDs approved by W-4", "Complete PRD before W-6, sized at W-5",
         "Sizing starts from a complete PRD"),
        ("Requirements", "PM approves own PRD, Feature Owner writes the requirements",
         "PM writes it, engineering and QA approve, Feature Owner owns the SRS", "Technical requirements stay in engineering"),
        ("Governance", "No product checkpoints after the cut line", "Confidence status, MRR, QPR and LRR",
         "Scope and go or no-go calls on a set calendar")]
for k, (n, amir, dba, eng) in enumerate(pts4):
    y = 2.9 + k * 0.85
    H(s, 0.7, y, 12.65, y, alpha=35)
    T(s, 0.7, y + 0.1, 0.5, 0.6, str(k + 1), size=26, bold=True, color=ORANGE)
    T(s, 1.25, y + 0.2, 1.85, 0.4, n, size=17, bold=True)
    T(s, 3.15, y + 0.12, 2.9, 0.7, amir, size=13, color=TINT)
    T(s, 6.45, y + 0.12, 2.9, 0.7, dba, size=13, color=WHITE)
    T(s, 9.75, y + 0.12, 2.9, 0.7, eng, size=14, bold=True, color=WHITE)

# ------------------------------------------------------------------ 20 the pilot
s = light([[("Pilot: Q4 FY27, PRDs due ", None), ("before Nov 29", ORANGE)]], bg=CLOUD,
          sub="Development starts Jan 10 and the production wave goes out Apr 18", subw=9.3)
chip(s, "Adopted from Amir", x=10.35, y=1.17)
P0, P1 = dt.date(2026, 11, 20), dt.date(2027, 4, 22)
px0, px1 = 0.7, 12.65
def pxd(d): return px0 + (d - P0).days / (P1 - P0).days * (px1 - px0)
phs = [(P0, dt.date(2026, 11, 29), "PRD", ORANGE), (dt.date(2026, 11, 29), dt.date(2027, 1, 10), "Plan, W-6 to W-1", MEDBLUE),
       (dt.date(2027, 1, 10), dt.date(2027, 3, 7), "Build, W1 to W8", MIDNIGHT), (dt.date(2027, 3, 7), dt.date(2027, 4, 4), "Test, W9 to W12", LILAC),
       (dt.date(2027, 4, 4), P1, "W13, waves", PLUM)]
for a_, b_, n, c in phs:
    b = R(s, pxd(a_), 1.9, pxd(b_) - pxd(a_) - 0.03, 0.5, fill=c)
    label(b, [[(n, {"bold": True, "size": 12})]], align=PP_ALIGN.LEFT if n != "PRD" else PP_ALIGN.CENTER, m=0.08)
for mth in ((2026, 12), (2027, 1), (2027, 2), (2027, 3), (2027, 4)):
    d = dt.date(*mth, 1)
    H(s, pxd(d), 2.42, pxd(d), 2.55, color=MEDBLUE)
    T(s, pxd(d) + 0.05, 2.45, 0.6, 0.25, d.strftime("%b"), size=11, color=MEDBLUE)
ay = 4.55
H(s, px0, ay, px1, ay, color=MEDBLUE, w=1.5)
ms = [(dt.date(2026, 11, 22), "Before Nov 29", "Complete PRDs in Aha!", True),
      (dt.date(2026, 11, 29), "Nov 29", "W-6: theme rank confirmed, PRDs to Jira", True),
      (dt.date(2026, 12, 13), "Dec 13  W-4", "Ranked lists, expected cut lines", False),
      (dt.date(2026, 12, 27), "Dec 27", "W-2: final cut lines", False),
      (dt.date(2027, 1, 3), "Jan 3  W-1", "PI Planning and the QPR", False),
      (dt.date(2027, 1, 10), "Jan 10", "W1: development starts", False),
      (dt.date(2027, 2, 14), "Feb 14  W6", "Mid Release Review", False),
      (dt.date(2027, 3, 7), "Mar 7", "W9: testing starts, plan vs. actual", False),
      (dt.date(2027, 4, 1), "Apr 1  W12", "Launch Readiness Review", False),
      (dt.date(2027, 4, 11), "Apr 4 to 18", "Release waves", True)]
for k, (d, h1, t_, hi) in enumerate(ms):
    x = pxd(d)
    up = k % 2 == 0
    dot(s, x, ay, 0.2, fill=ORANGE if hi else MEDBLUE)
    H(s, x, ay - (0.12 if up else -0.12), x, ay - (0.55 if up else -0.55), color=MEDBLUE, alpha=60)
    lw_ = 1.55 if up else 1.05
    lx = min(x - 0.05, 12.65 - lw_)
    ty = ay - 1.35 if up else ay + 0.6
    T(s, lx, ty, lw_, 0.9, [[(h1, {"bold": True, "size": 13, "color": ORANGE if hi else MIDNIGHT})],
                             [(t_, {"size": 11, "color": MEDBLUE})]], after=1, anchor=MSO_ANCHOR.BOTTOM if up else MSO_ANCHOR.TOP)

# ------------------------------------------------------------------ 21 closing
closing = add(5)
pic = closing.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))
pic.left = int((SW - pic.width) / 2); pic.top = int((SH - pic.height) / 2)

save(OUT)
