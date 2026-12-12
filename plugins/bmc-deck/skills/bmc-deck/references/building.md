# Building

How a build script is written, the helpers in `bmc.py`, and where titles and content sit on the slide. Read it before writing `build.py`.

A build script imports the helpers and holds nothing but slides:

```python
import sys, os, math, datetime as dt
sys.path.insert(0, "<skill>/scripts")   # the absolute path of this skill's scripts folder
from bmc import *

OUT = os.path.join(os.getcwd(), "deck.pptx")

cover = use("cover")
cover_title(cover, "Product process and release planning")   # subtitle handle: references/patterns.md

s = dark("HOW WE DECIDE WHAT TO BUILD", [[("Themes are where ", None), ("strategy meets evidence", ORANGE)]], size=36)
orb(s, I(6.7), I(4.3), I(6), color=PLUM, strength=40)
band = R(s, 3.15, 4.7, 7.05, 0.62, fill=MIDNIGHT, line=ORANGE, lw=2.0)
label(band, [[("Themes", {"bold": True, "size": 18, "color": ORANGE})]], align=PP_ALIGN.LEFT, m=0.22)
arrowhead(H(s, 2.75, 2.55, 2.75, 4.95, color=ORANGE, w=2.0))

s = light([[("Features rank on ", None), ("value against effort", ORANGE)]], bg=CLOUD)
q = R(s, 1.5, 1.95, 3.0, 1.95, fill=WHITE, line=ORANGE, lw=2.5)
label(q, [[("Ranks first", {"bold": True, "size": 22, "color": ORANGE})],
          [("High value, low effort", {"size": 13, "color": MEDBLUE})]], after=3)

# the deck ends on its last content slide, so no logo closing slide unless asked

save(OUT)
```

Read `<skill>/assets/examples/eng_leaders_v2_build.py` for the full range: it builds every composition in the reference deck from these same calls.

## The helpers in bmc.py

Positions in the short helpers are plain inches. The long-form helpers take EMU, so wrap inches in `I()`.

Slides and structure:
- `dark(eyebrow, title, sub=None, size=None)` - a layout 9 slide with the title block at the top. `title` is a string or `headline()` runs.
- `light(title, sub=None, bg=None, size=None, subw=11.8)` - a layout 19 slide with an optional one-line standfirst. `bg=CLOUD` or `SKY` for a tinted ground.
- `add(layout, fills)`, `use(pattern)`, `save(path)` - the underlying calls. `save()` drops unclaimed patterns, prunes orphaned animation steps and lints.
- `headline(s, lines, size=None)` - a title with colored runs: `[[("Plain ", None), ("orange point", ORANGE)]]`.
- `top_title(s, l, t, w, h)` - move the title and anchor it to the top.
- `place(s, idx, l, t, w, h)`, `pin(s, idx)`, `topblock(s)`, `center(s, top, bottom, shapes=None)` - placeholder geometry.
- `chip(s, text, x=10.35, y=0.55, w=2.3)` - a status pill.
- `eyebrow(s, I(l), I(t), I(w), text, color=ORANGE)` - small tracked caps inside the content, in EMU.

Shapes and text, in inches:
- `T(s, x, y, w, h, paras, size=14, color=WHITE, bold=False, align, anchor, spacing, after)` - a free text box. `paras` is a string or a list of paragraphs, each a string or a list of `(text, {"color", "bold", "size", "spc"})` runs.
- `R(s, x, y, w, h, fill=None, line=None, lw=0.75, kind=MSO_SHAPE.RECTANGLE, alpha=None)` - any shape.
- `dot(s, cx, cy, d, fill=None, line=None)` - a circle by its centre.
- `H(s, x1, y1, x2, y2, color=LILAC, w=0.75, alpha=None)` - a hairline. Wrap it in `arrowhead()` or `dashed()`.
- `label(shape, paras, size, color, bold, align=CENTER, anchor=MIDDLE, m=0.05, after)` - write text inside a shape, centred both ways. Use it for every circle, pill, bar and band that carries text.
- `outline(s, cx, cy, d, color=LILAC, lw, alpha)` - an unfilled ring, for repetition around a hub.
- `figure(s, l, t, w, h, num, unit, size=96, color=ORANGE)` - a big number with a raised unit.
- `ring(s, cx, cy, d, pct)` - a progress ring. `arcseg(s, cx, cy, d, a0, a1, color)` - one donut segment, 270 being twelve o'clock.
- `orb(s, cx, cy, d, color=ELECTRIC, strength=60)` - a radial glow. Add it before what sits on it.
- `svg_art(s, svg, x, y, w, h)` - hand-drawn SVG markup placed as one picture, for hero art: layered glows, ring fields, gradient strokes, exact arcs. It stores the SVG for current PowerPoint and a PNG at twice the placed size for anything that cannot draw it, and returns the picture. Give the SVG a `viewBox` in the same proportion as `w` by `h`. One per slide, no words inside, as Custom SVG art in SKILL.md describes. Needs `cairosvg`.
- `gradient(shape, stops, angle)`, `veil(s, l, t, w, h, stops, angle)`, `wash(shape)`, `rim(shape)` - fills.
- `box(s, l, t, w, h, text, style="panel"|"chip"|"light"|"solid")` - the house card, chip or panel.
- `bar_chart(s, l, t, w, h, cats, vals, highlight=i, ink=WHITE)` - a one-point chart.
- `adjust(shape, **vals)` - preset geometry: angles in degrees times 60000, ratios times 100000.
- `photo()`, `back()`, `lift()` - images and lifted parts, for the rare deck that needs them.
- Pattern fields: `find()`, `findall()`, `retext()`, `setruns()`, `trim()`, `statfields()`, `cover_title()`, `fit()`, `force()`.

Motion, following the Motion section of SKILL.md:
- `build(s, steps, effect="fade")` - reveal parts of a slide one click at a time. `steps` is a list whose items are a shape or a list of shapes that appear together on one click, such as a circle and its label. `effect="wipe"` wipes in from the left, for bars and timelines. Shapes left out of `steps` are on the slide from the start. Call it after the slide is fully built. At most 4 clicks, on at most 3 slides.
- `pair(shape, key)` - name a shape so Morph matches it with the shape of the same key on the other slide of the pair. Returns the shape, so `bar = pair(R(s, ...), "expansion")` works.
- `morph(s)` - Morph into this slide from the one before. Paired shapes move, resize and change color between the two slides, and the rest fade. At most 2 per deck.
- `transition(s, kind)` - set one slide's transition by hand. Rarely needed, because `save()` gives every slide the Fade.
- `save(path, motion=False)` writes the deck with no transitions or animations, for a pre-read or a printout. `save(path, more_motion=True)` lifts the budget, only when the user asked for more.

A Morph pair, plan then forecast:

```python
a = light("Expansion plan", bg=CLOUD)
pair(R(a, 1.0, 3.5, 4.0, 0.8, fill=MEDBLUE), "expansion")
b = light("Expansion is forecast at half its plan", bg=CLOUD)
pair(R(b, 1.0, 3.5, 2.0, 0.8, fill=ORANGE), "expansion")
morph(b)
```

A process revealed one step per click, each circle with its label inside it:

```python
steps = [label(dot(s, 2.2 + i * 4.2, 4.3, 1.6, fill=MIDNIGHT, line=LILAC), name) for i, name in enumerate(names)]
build(s, steps)
```

A glow and ring field behind a hub. The art is one SVG, and the hub's ring, its label and the connectors stay native, so they can be edited and revealed with `build()`:

```python
ART = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1333 750">
<defs><radialGradient id="s4-glow"><stop offset="0" stop-color="#4040D9" stop-opacity=".6"/>
<stop offset="1" stop-color="#4040D9" stop-opacity="0"/></radialGradient></defs>
<circle cx="667" cy="430" r="330" fill="url(#s4-glow)"/>
<g fill="none" stroke="#758CE5" stroke-width="1.5">
<circle cx="667" cy="430" r="120" opacity=".45"/><circle cx="667" cy="430" r="170" opacity=".3"/>
<circle cx="667" cy="430" r="225" opacity=".18"/><circle cx="667" cy="430" r="285" opacity=".1"/></g>
</svg>"""
svg_art(s, ART, 0, 0, 13.333, 7.5)          # first, so everything else sits on it
hub = label(dot(s, 6.67, 4.3, 1.7, fill=MIDNIGHT, line=ORANGE, lw=2.0), [[("Backlog", {"bold": True, "size": 18})]])
for x, y, name in sources:                   # native text and connectors around the hub
    H(s, x, y, 6.67, 4.3, alpha=45)
    T(s, x - 1.2, y - 0.45, 2.4, 0.4, name, bold=True)
```

A viewBox of `0 0 1333 750` covers the whole slide at 100 units to the inch, so a point at 6.67in, 4.3in is `667, 430` in the SVG and the art lines up with the native shapes.

Colors: `MIDNIGHT`, `WHITE`, `ORANGE`, `CLOUD`, `SKY`, `TINT` (body text on dark), `MUTED`, `MEDBLUE`, `LILAC`, `PLUM`, `ELECTRIC`, `TRACK`, `PALE`, `CARD`. Slide size `SW`, `SH`, and `LOGO` for a logo closing slide when the user asks for one.

Notes that save rework:

- Draw the glow first, then the shapes on it, then the text. Shapes stack in the order they are added.
- Build a schedule from dates, not hand-placed inches: a function that maps a date or a week to x, as the reference does on slides 8, 15, 16 and 20, keeps every bar, tick and milestone aligned and makes a date change a one-line edit.
- When labels crowd, alternate them above and below the line and narrow the crowded side.
- `ph.insert_picture(path)` only works on a PICTURE placeholder.
- A pattern you claim with `use()` loses the animations it came with when you save, unless you call `build()` on it. Its transition becomes the deck's Fade.
- To fix a slide, edit `build.py` and re-run. Never patch the saved pptx by hand, because the next build overwrites it.

## Titles and placement

The layouts drop the title block into the middle of the slide, so a dark slide on layout 9 goes through `topblock()`, which moves the eyebrow, title and subhead to `0.60"`, `1.06"` and `1.73"`. `dark()` does this for you. Content then runs from about `2.4"` to `6.5"`, with the footer rule at about `6.95"`. On layout 19 the title stays at `0.38"` and a one-line standfirst sits at `1.15"`, which `light()` places, and content runs from about `1.8"` to `6.7"`.

- A title is one line. At the default 40pt that is about 40 characters, and at `size=36` about 45, fewer when it has many capitals or wide letters. Layout 9's title box is anchored to its bottom edge, so a second line grows upward over the eyebrow and any chip. Layout 19's grows downward over the standfirst. `save()` measures every title built with `dark()`, `light()` or `add(9)` / `add(19)` and stops the build when one will not fit on one line, naming the slide. Shorten the title before reaching for a smaller size, and never go below 34pt. `bmc.title_width(text, size)` gives the estimate in inches while you write, against about 11.8in of room.
- A title that has to sit somewhere else, such as a statement in the middle of the slide or a title over the left half, goes through `top_title()`, which moves it with `place()` and anchors it to the top so extra lines grow downward. It stays a placeholder, so PowerPoint's outline and accessibility still see it.
- A standfirst on a light slide is one line. Keep it under about 95 characters, or under about 70 when a chip sits beside it.
- Status chips such as "Product position", "Proposed" or "Illustrative" sit top right. On a dark slide `chip()` puts them at `y=0.55`, on the eyebrow line. On a light slide, or under any title long enough to reach them, put them at `y=1.17` and pass `subw=` to `light()` so the standfirst stops short of the chip.

`place()` copies the layout's geometry onto a placeholder only when it has none of its own, then moves it. Any placeholder moved without it is written as an offset with no size, which PowerPoint draws as a zero-width box running one character per line down the left edge while the render shows it correctly. `save()` lints for exactly that.
