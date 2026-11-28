---
name: "bmc-deck"
description: "Build a BMC-branded PowerPoint deck from the corporate template. Use for any BMC work deck - exec or QBR review, roadmap, customer briefing, enablement - or when asked for BMC slides or a BMC pptx."
---

# BMC deck builder

The baseline for every deck is `BMC_CorporateOverviewDeck_2026`. Its master, layouts, theme palette, Tenorite typography, footers and background art come through the template shell, and the BMC brand guide sets the rules for color, type, graphics and data visualization. Inside those rules the layout and the visual of each slide are open. Design every slide from scratch for its own content, and make it the best slide that content can be, as a designer at BMC's agency would.

## The bar

`<skill>/assets/examples/eng_leaders_v2.png` is the contact sheet of a 21-slide internal deck that sets the level of design and professionalism every deck should reach. `<skill>/assets/examples/eng_leaders_v2_build.py` is the script that built it. Look at the contact sheet before designing any deck, and hold every slide to it: a strong hero on every slide, large confident type, glows, gradients, rings, arcs and thin line work on Midnight, crisp diagrams on Cloud and White, orange used only for the point, and no two neighbouring slides built the same way. When a slide in a new deck has the same shape of content as one in the reference, read how the reference built it and reuse the approach.

Most decks this skill builds are for an internal audience: managers, the ELT, engineering leaders, product leaders. Unless the user says the deck is for customers or the field, three rules follow:

- **No photography.** Depth comes from brand graphics, not stock photos of people, buildings or landscapes, which read as marketing. Use photos only when the user asks for them or the deck is for customers or the field.
- **Nothing that reads as an agenda.** A numbered list of headings down the left of a slide, especially over a picture, reads as filler. When content really is a list, give it structure that means something: tie each item to its point on a timeline, split it by who brings it, plot it, or rank it with a status.
- **Text sits inside its shape.** A label in a circle, a pill or a bar is written into that shape with `label()`, so it stays centred both ways. A text box laid on top of a shape drifts off centre in PowerPoint.

The shell also carries 27 finished slides from the corporate deck and the 2026 Control-M CAB, the patterns. They are a reference library and a parts bin, documented in the Pattern library at the end of this file. They are not a menu. A deck built by picking the nearest pattern for each slide, or by filling a grid of the same rounded cards on every slide, is the failure this skill exists to prevent.

Decks are visual. A slide makes its point with one strong visual idea, and the words are what the picture cannot say. A slide that is a title over four sentences, or a title over a grid of text boxes, is a failure of the build, not a style preference.

## Assets

Everything the skill needs ships in this skill's own folder, called `<skill>` below: the folder this SKILL.md is in. Find its absolute path once at the start and use it everywhere.

- `<skill>/assets/BMC_Template_Shell.pptx` - the corporate template built from the overview deck, carrying its master, 35 layouts and the 27 pattern slides. 16MB. Every deck starts from a fresh copy, which importing `bmc.py` opens for you.
- `<skill>/scripts/bmc.py` - every build helper, as one module. Build scripts import it and hold nothing but slides. See Building.
- `<skill>/scripts/render.sh` - builds a deck and renders a contact sheet in one command.
- `<skill>/assets/examples/` - the reference deck's contact sheet and build script. See The bar.
- `<skill>/assets/logos/` - the BMC logo in standard, reversed and all-midnight versions, as png and svg. The closing slide uses `BMC Logo_reversed.png`, which `bmc.py` exposes as `LOGO`.
- `<skill>/assets/BMC_Layout_Probe.pptx` - one slide per layout with placeholder indices labeled.
- `<skill>/references/patterns.md` - the handles and trim geometry for the pattern slides. Read it only when claiming a pattern. See Pattern library.

The full corporate overview deck is not bundled. If the user needs a photo or a whole slide from it, ask them for the file. The BMC brand guides are kept with the repo's maintainer files, not in the skill, and the visual language section below captures what matters for slides.

If `assets/BMC_Template_Shell.pptx` is missing, the skill was installed without its assets. Say so and ask the user to install the bmc-deck zip, rather than rebuilding the template from scratch.

## Where the work happens

Build and render wherever you can run code. In the Claude app, that is your own workspace, which has python-pptx, LibreOffice and pdftoppm, and a full 21-slide build and render takes about 15 seconds. In Claude Code, it is the user's machine, which needs `python-pptx`, `Pillow`, LibreOffice and poppler. If any are missing, tell the user what to install (`pip3 install python-pptx Pillow`, `brew install --cask libreoffice`, `brew install poppler`) before building.

Work in a folder of your own, such as a scratchpad or a new folder the user names, never inside `<skill>`. Copy `render.sh` into it or call it by its full path.

Tenorite is often not installed where the render runs, so renders substitute a wider font. A title near its limit wraps in the render and fits in PowerPoint. Renders catch overflow, collisions, empty placeholders, invisible text and broken layouts, and the final look is whatever PowerPoint shows. LibreOffice is also more forgiving than PowerPoint about incomplete geometry and broken animations, which is why `save()` lints every build.

## Workflow

1. **Gather.** Find `<skill>` and read the source material. Ask for the audience and the decision the deck drives toward only when neither the request nor the material makes them clear.
2. **Outline.** One line per slide: dark or light, the hero and the composition in your own words, and the title. Never a pattern name. Read it top to bottom as a designer would and fix runs on one ground, neighbours with the same composition and stretches of boxes. When the deck redesigns or extends existing material, put the outline in chat and start building in the same turn, so the user can redirect without waiting on an approval round. When the content is new and the direction is unclear, get the outline approved first.
3. **Build.** One script, `build.py`, that imports `bmc.py` and builds every slide in order. A rerun always starts clean from the shell.
4. **Verify.** `bash render.sh build.py` builds, lints and writes `sheet.png`. Read it, then render the slides you want to inspect closely at a larger size with `bash render.sh build.py 4 9`. Fix, re-run, repeat until the checks in Verifying come back clean. Expect two or three rounds.
5. **Deliver.** Save `deck.pptx` under the deck's name where the user can open it. See Delivering.

Every slide makes one point, and the title states that point as a sentence rather than naming a topic. "Renewals hold at 94%" beats "Renewals."

## Designing each slide

### The design pass

Do this for every slide, before thinking about how to build it, and without looking at the patterns:

1. **The point.** One sentence, which usually becomes the title.
2. **The shape of the content.** A single number, a few numbers, a comparison, a before and after, a sequence, a cycle, a hierarchy, layers, a part of a whole, a ranking, a trend over time, a dependency, a set of equals, a quote, a schedule, a matrix. Name it, because the shape decides the form.
3. **The hero.** The one element the eye lands on first, and it should carry the point on its own. Every slide has exactly one, and it is clearly bigger, brighter or more isolated than everything else on the slide.
4. **Two concepts.** Sketch at least two compositions that differ in kind, not in detail, and pick the one that makes the point faster and looks less like a template. The obvious first idea, three or four equal cards in a row, is allowed only when the content really is a set of equals and nothing else shows it better.
5. **The ground.** Dark or light, for what the content needs and for the deck's pacing.

### Compositions the reference deck proved

Each of these is in `<skill>/assets/examples/eng_leaders_v2_build.py` under the slide number given, built entirely from `bmc.py` helpers.

- **Mapping one set onto another** (slide 2): the first set as a text column with a dot on each row, the second as ringed circles with their detail beside them, joined by hairlines, dashed and orange for the exceptions that touch everything.
- **Top-down meets bottom-up** (3): stacked bands with owners right-aligned inside, an orange arrow down one side and a lilac arrow up the other, and the band where they meet outlined in orange over a plum glow.
- **Inputs around a decision** (4): a hub ring on a glow with faint repeated rings, and four text blocks in the corners joined to it by hairlines.
- **Sources feeding one place** (5): a dashed ellipse with points around a solid hub, labels outside, and an arrow out to a statement.
- **Tiers or levels** (6): huge numerals, gradient bars whose length is the measure, and a washed panel for the checklist that goes with them.
- **A 2x2** (7): four quadrants on drawn axes, the good one outlined in orange and the bad one filled Midnight, with the scales that feed it to the right.
- **A schedule** (8, 9, 16, 20): a phase band drawn to scale, week or month ticks under it, diamonds on stems for milestones above and reviews below, and labels alternating above and below an axis when dates crowd.
- **Steps with a test at each** (10): big week labels on a line with nodes, the work under each, and a Midnight exit-test strip at the foot of each column.
- **Inputs becoming a ranked list** (11, 12): an inputs column, a list of washed rows with colored tags, a scatter of the items on value and effort, bars sized to effort, and a dashed orange cut line.
- **A process with rules** (13): numbered nodes on a line with the last step orange and its link dashed, and the standing rules underneath as headed columns on top rules.
- **A meeting** (14): the when as a ring on a glow, and what is covered split by who brings it, in two colors.
- **Who does what, when** (15): a swimlane grid of rows against weeks, phase shading, a dot per occurrence colored by owner, and what each produces in a right column.
- **Two systems** (17): two washed panels with their lists, an orange arrow for the flow that works and a dashed lilac arrow for the one that does not.
- **A ranked list with statuses** (18): a donut of the status counts with the open count in the centre, beside a ruled table with status pills.
- **A comparison table** (19): row labels with large numbers, three columns, and a washed band behind the column that is ours.

### Visual vocabulary

These are forms to draw from and combine, not slots. A slide can invent something that is on none of them.

- **One figure, huge.** 96 to 140pt in orange or white, a short label, lots of empty space. Optionally inside a progress `ring()`.
- **A figure set on hairlines.** Two to four figures stacked or in a row, divided by thin `hairline()` rules rather than boxed in cards.
- **A chart that makes one point.** `bar_chart()` columns or bars in Medium Blue with the one value that matters in orange, no gridlines, no value axis, direct labels. A donut built from `arcseg()` for a share or a status count.
- **Scale comparison.** Two circles or bars drawn to true proportion, so the gap is felt before it is read.
- **Split slide.** The slide cut into a dark half and a light half for a before and after or a today and proposed.
- **Flow on a line.** Numbered nodes on a hairline or a gradient band, steps rising along an arc, chevrons only when direction is the point.
- **Timeline.** A phase band drawn to scale with ticks, milestones as diamonds on stems, and a TODAY marker when it helps.
- **Concentric rings.** Core to edge for scope, layers, or who is affected first.
- **Hub and satellites.** A centre node with items around it, joined by hairlines.
- **Matrix.** A 2x2 drawn as axes and quadrants with items plotted as dots.
- **Bands and stacks.** Horizontal bands for layers, a funnel for narrowing.
- **Network.** Nodes and labelled connectors for dependencies and handoffs.
- **Statement.** One sentence at 44 to 60pt with an orange phrase, alone on the slide or set against a glow.
- **Quote.** Large quote with attribution.
- **Annotated screenshot.** The product screen large, with two or three callout lines to short labels.
- **Cards.** Equal cards for a true set of equals. Vary them when used: one wide card and two narrow, a large orange number as each card's hero.
- **Table.** For content that has to be read closely: ruled rows, bold labels, status pills, never a default table style.

### Composition

- Use the whole slide. Asymmetric compositions look designed. A centred grid of equal boxes looks generated.
- Scale contrast does the work. The hero is at least two and a half times the size of the body text. Body text is 13 to 14pt or larger, labels and table text no smaller than 11pt. When content does not fit at those sizes, split the slide or move the detail to the appendix, and never shrink the type.
- Leave space. A slide that is 40% empty with one strong element beats a slide that is full.
- Keep a grid. Align left edges at 0.7" and right edges at 12.65", and keep the title block where the deck keeps it.
- Vary from slide to slide. When two slides in a row come out with the same composition, change one of them unless the repetition carries meaning.
- Keep the word count low. A heading is two to four words, a body is one sentence, a label is a short phrase, and the argument lives in the arrangement.

Bullets in a body placeholder are the last resort. When a deck comes out with more than two bullet slides, rebuild them. When a deck comes out with card grids, three or more equal boxes, on more than a quarter of its slides, redesign the extras.

### BMC visual language

Captured from the brand guide. This is what keeps a freely designed slide on brand.

- **Color balance.** Midnight carries most of the area on a dark slide, and White, Cloud or Sky on a light one. Orange is the accent for the one thing that matters, a figure, a phrase in a headline, a highlighted bar, a step number, a milestone or an open status, and it never fills a large area. Use no more than three brand colors in one composition. Electric Blue only in small amounts, as hairlines and glows.
- **Headline with an orange phrase.** A headline in White or Midnight with the key phrase in orange: "Themes are where **strategy meets evidence**." `headline()` sets it. The reference deck uses it on most titles, and it works because the phrase is the point.
- **Big numbers.** Figures set large with the unit smaller and raised. `figure()` sets it.
- **Graphic toolkit.** Simple geometry: circles, squares, triangles, diamonds. Thin line work at 0.75 to 2pt. Repetition, such as concentric rings or parallel lines, for rhythm and depth. Arcs and curves for motion. Plenty of space around everything.
- **Gradients and glows.** Two colors at most: a brand color into Midnight, or one color fading to transparent. A soft radial glow, `orb()`, in Electric Blue or Plum behind a hero gives a dark slide its depth. The house card wash, clear at the top and plum at the bottom, is one of these.
- **Data visualization.** Simple shapes on a neutral ground, color used to show the one difference that matters, never decoration.
- **Icons.** Line icons, one color, small and supporting a label. Never the hero.
- **Imagery.** Internal decks use none. A customer or field-facing deck can use the overview deck's photography full bleed or half bleed, never as small framed thumbnails.

## Slide copy style

Slide text is prose the user will present, so it follows these writing rules:

- Sentence case headings. No bold labels on bullets. No emoji, no arrows.
- No em-dashes, no semicolons.
- Plain words: use not utilize, because not due to the fact that. Is, are, has - not serves as, represents, features.
- State the ask, not the diagnosis. "We need two additional heads," not "the shortfall is two hires."
- Identify roles by function, never by req number.
- First person plural for commitments: "We'll size the ask."
- Frame a conditional as a decision not yet made: "If we decide to move forward with the pilot."
- No not-X-but-Y. No triads for rhythm. No closing line that restates the slide.
- Bullets carry facts, not fragments of one sentence chopped up. Three to five bullets per slide, one line each where possible.
- End the sentence at the last new fact and cut the clause that draws out the consequence. "Aha already has a separate internal RFE workspace next to the customer portal" and not that plus "so there is no tool to buy."
- No three-beat fragments for rhythm. "No visibility into whether the idea was received or how it was actioned" and not "No status. No record. No reason to send a second one."
- A title names the thing, and a label in front of it is fine. "Solution: the internal Aha! RFE workspace" beats "The channel exists, it needs finishing," which only lands once the slide has been read.
- Abbreviate to fit a tight box. "PM sets status and rationale" inside a 2.72" card.
- Label every connector in a diagram with the channel or handoff it carries, using the same words the subhead uses.

## Deck defaults

- Dark and light together. Midnight `#052140` and the light grounds (White, Cloud, Sky) are both part of the house look, and moving between them changes the feel of the deck, which matters most in a long one. Choose the ground slide by slide, for what the content needs and for how the deck flows. There is no default ratio.
- Light suits dense tables and charts, anything read closely, a screenshot of a light UI, a working-session slide and a change of pace after a run of dark slides. Dark suits statements, big figures, glows, gradients, diagrams and every pattern.
- A switch of ground can mark a new section on its own, so a light run between dark ones can stand in for a divider. In a long deck, avoid more than four or five slides in a row on one ground, and avoid flipping on every slide.
- The cover, the dividers and the closing slide stay dark.
- Every deck opens with the `cover` pattern. It holds the title and the subtitle only.
- The `cover` carries no "BMC Confidential" badge. When a deck has to carry the badge, open with layout 14 instead, which adds it automatically, and leave its presenter name and date placeholders unfilled so they are removed.
- Status chips, such as "Product position", "Proposed" or "Illustrative", mark where a slide stands. Use `chip()`, one per slide at most.
- Footers and slide numbers come from the layouts. Leave them alone.
- Speaker notes only when asked.
- No questions slides. A deck never ends on, or includes, a slide of questions: not "Open questions", "What we are testing", "N questions the plan has to answer", "Questions?" or "Discussion". When the material leaves something open, settle it where it comes up: state the answer, or turn it into one of the asks, naming the decision needed. Build a questions slide only when the user asks for one.

## Titles and placement

The layouts drop the title block into the middle of the slide, so a dark slide on layout 9 goes through `topblock()`, which moves the eyebrow, title and subhead to `0.60"`, `1.06"` and `1.73"`. `dark()` does this for you. Content then runs from about `2.4"` to `6.5"`, with the footer rule at about `6.95"`. On layout 19 the title stays at `0.38"` and a one-line standfirst sits at `1.15"`, which `light()` places, and content runs from about `1.8"` to `6.7"`.

- A title is one line. At the default 40pt that is about 36 characters in the render, and at `size=36` about 42. Layout 9's title box is anchored to its bottom edge, so a second line grows upward into the eyebrow. Shorten the title before reaching for a smaller size, and never go below 34pt.
- A title that has to sit somewhere else, such as a statement in the middle of the slide or a title over the left half, goes through `top_title()`, which moves it with `place()` and anchors it to the top so extra lines grow downward. It stays a placeholder, so PowerPoint's outline and accessibility still see it.
- A standfirst on a light slide is one line. Keep it under about 95 characters, or under about 70 when a chip sits beside it.
- Status chips such as "Product position", "Proposed" or "Illustrative" sit top right. On a dark slide `chip()` puts them at `y=0.55`, on the eyebrow line. On a light slide, or under any title long enough to reach them, put them at `y=1.17` and pass `subw=` to `light()` so the standfirst stops short of the chip.

`place()` copies the layout's geometry onto a placeholder only when it has none of its own, then moves it. Any placeholder moved without it is written as an offset with no size, which PowerPoint draws as a zero-width box running one character per line down the left edge while the render shows it correctly. `save()` lints for exactly that.

## Deck arcs

Starting points for the order of a deck, not for its look. Each slide in these arcs still goes through the design pass. Add light slides wherever the content and the pacing call for them, and cut anything the meeting does not need.

**Exec or QBR review.** Cover, where things landed and what is being asked for, the numbers that matter, a divider into results, a slide per program, risks and what is needed to clear them, closing. Lead with the answer and the ask. Detail goes in the appendix after the closing slide.

End on the ask rather than on next steps. Name the number of asks in the title, give each one a heading in first person plural and a sentence saying what it means in practice, and leave the internal to-do list out or put it in the appendix. Two asks on one slide is better than an awareness slide followed by a four-row next-steps slide.

**Roadmap and strategy.** Cover, the problem worth solving, the numbers behind it, a divider into the plan, the investment themes, a slide per horizon or theme, what ships when, the investment ask, closing.

**Product or customer advisory session.** Cover, the agenda, the platform position, where the product has come from, who it serves, a slide per capability, any integration flow, what ships when, closing.

**Customer or field-facing.** Cover, the opening position, what the product does, how it fits together, a customer proof point, a quote, next steps, closing. Heavier on photography and full-bleed images than an internal deck.

**Internal enablement.** Cover, what the audience will be able to do afterward, a divider per module, anything dense enough to need reading on light slides, closing.

**A business case or a working session.** Cover, the shape of the thing as an org or flow diagram, the numbers, who carries what today, a quote if the evidence is somebody else's words, today against the proposal, the scope, the in-and-out-of-scope boundary, the asks, closing.

## Layout catalog

Index is the position in `prs.slide_masters[0].slide_layouts`. Character budgets are estimates from box geometry at the layout's own type size - treat them as a warning line, and let the render decide.

### 14 - CoverSlide_option5
The older title slide, for a deck that has to carry the BMC Confidential badge. Otherwise open with the `cover` pattern. Carries the BMC logo, the BMC Confidential badge and the background art.
`0` title (set with `fit()`) | `10` subtitle (20pt) | `11` presenter name (20pt) | `12` date or venue (20pt)

The title box is narrow and the type is large, so at 60pt even a short title runs past the box. Set the title size by length with `fit()` rather than leaving it at 60pt. Fill `0` and `10` only, so the name and date placeholders are removed.

### Dividers - 12, 4, 8, 11
Same placeholder map, different background art. Pick by topic.
`0` title (set with `fit()`) | `10` summary paragraph (16pt, ~300 chars) | `11` eyebrow, all caps (18pt, ~30 chars)

Divider titles overflow the same way the cover does. Run them through `fit()` too.

- `12` **1_DividerSlide_AI** - orbital line art. AI, platform, architecture.
- `4` **6_DividerSlide_Growth** - concentric rings, title sits higher on the slide. Growth, business, market.
- `8` **5_DividerSlide_DataTrend** - bar chart art. Metrics, results, financials.
- `11` **10_DividerSlide_Visibility** - prism art. Observability, operations, visibility. Renders slowly.

### 9 - prefered layout _ dark
The workhorse for a dark built slide. `dark()` creates it and runs `topblock()`, because the layout puts the title block too low.
`15` eyebrow, all caps (18pt) | `0` title (40pt, **one line**, ~45 chars) | `14` subhead (20pt, 2 lines, ~170 chars) | `11` body content (14pt, 3.24" tall) | `12` source or footnote (7pt) | `3` footer

Leave `11` out and build shapes in the content band instead.

### 19 - Title and Content - White
The workhorse for a light built slide: diagrams, tables, charts, anything that needs to be read closely. `light()` creates it.
`0` title (40pt, ~45 chars per line) | `11` content (18pt, 5.08" tall)

For a Cloud or Sky ground, pass `bg=CLOUD` or `bg=SKY` to `light()`.

For a native table, fill `11` with an empty string so `add()` keeps it, `pin()` it, read `left`, `top` and `width`, remove it, and build the table at that geometry with `shapes.add_table`. Style the cells rather than relying on the default table style: Midnight fill with white bold text on the header row, and White and Cloud alternating underneath with Midnight text. A table drawn from rules and text, as on slide 18 of the reference, usually looks better.

### 6 - 3_Title and 3 boxes
Three parallel items of equal weight when the content is short.
`0` title (36pt, 2 lines, ~96 chars) | `12` `13` `14` the three boxes | `3` footer

Each box has two levels: level 1 is the 18pt heading and level 2 is the 12pt body. Pass a list of `(text, level)` pairs. The boxes sit high with space beneath them, so a built slide usually looks better.

### 17 - BigStats_1
Three headline metrics with no supporting sentence. `stat-row-4` is the better slide when each figure needs a line of context.
`0` title (40pt, ~58 chars) | `16` `17` `18` the numbers (80pt, **4 characters each**) | `13` `14` `15` the label under each number (15pt, ~64 chars)

At 80pt in a 3.31" box, five characters already wrap. "$4.2M" breaks to a second line. Round to "$4M", or move the precision into the label.

The title and the three labels inherit a text color that lands dark on the dark background, so they come out invisible while the numbers show. Force them after filling: `force(s, 0, size=40, color=WHITE, bold=True)` and `force(s, i, size=15, color=TINT)` for 13, 14 and 15.

### 18 - BigQuote_slide_Dark
One quote or one big idea. The right slide for evidence in somebody else's words.
`0` quote (58pt, **~90 chars**) | `1` attribution (20pt)

The quote box is 0.44" wider than the slide, so a long line runs off the right edge and is cut. Check the render.

### 2 - Specialty - 15 Hero - Big Image Statement
A statement over a full-bleed image. Customer-facing decks only.
`13` picture, full bleed | `0` title (40pt, 3 lines, ~63 chars) | `12` supporting text (15pt, ~250 chars) | `3` footer

### 20 - 2_Slide layout with photography
Content on the left, photo down the right side. Customer-facing decks only. `stats-photo` is this layout already filled in.
`0` title (40pt, ~58 chars) | `12` body (15pt, ~250 chars) | `10` picture (6.38" wide, right edge) | `3` footer

### 1 - Core - 12 Image - Full Bleed
`10` picture, nothing else.

### 13 - 3_Customer_Story_light
Customer story with challenge, solution and three results. `customer-story` is this layout already filled in, and starting from the pattern is easier than filling fourteen placeholders.
`25` customer logo | `0` title (20pt) | `23` challenge (14pt) | `24` solution (14pt) | `21` customer quote (24pt) | `22` name and role (12pt) | `16` `18` `20` result numbers (60pt, ~5 chars each) | `13` `17` `19` result labels (14pt) | `26` disclaimer | `3` footer

### 5 - Logo_Only
Closing slide. The layout is empty despite the name, so it gives a plain Midnight slide and nothing else. Add the logo:

```python
closing = add(5)
pic = closing.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))
pic.left = int((SW - pic.width) / 2); pic.top = int((SH - pic.height) / 2)
```

### Layouts used by the patterns
0 `Core - 05 Dark Content`, 7 `1_Standard_Layout_Dark` and 22 `27_Custom Layout` carry patterns and are worth knowing, but build new slides on 9 or 19.

27 to 34 are the CAB deck's own layouts, brought in with the CAB patterns and named with a `CAB ` prefix: 27 `Standard_Layout_Normal`, 28 `1_dark_layout_1`, 29 `2_Standard_Layout_Normal`, 30 `4_Standard_Layout`, 31 `2_no-eyebrow_Layout_Dark`, 32 `prefered layout _ dark`, 33 `1_Standard_Layout_Normal`, 34 `1_Logo_Only`, which carries the cover's wave art. They exist so the CAB patterns keep their own title position and footer. Build new slides on 9 or 19.

### Layouts to avoid
3, 15, 16, 21, 23, 24, 25, 26 are near-duplicates of 9 and 19 or Google Slides import leftovers. Layout 10 crashes LibreOffice, so it cannot be render-verified. Use 11 instead, which is the same layout with the same art.

## Brand reference

### Core palette
| Name | Hex | Use |
|---|---|---|
| BMC Orange | `#FF5A4D` | Accents, large text, CTAs. Sparingly, to add emphasis rather than dominate. |
| Midnight | `#052140` | Primary text on light backgrounds, and the primary dark background. Used in place of black. |
| White | `#FFFFFF` | |
| Sky | `#EDFBFF` | Light background, alternate to white. |
| Cloud | `#F7F8FD` | Subtle blue-gray background, alternate to white. |

### House style

The card and chip look below is the house finish for a card, a panel or a chip when a slide uses one. It is a finish, not a layout, and it does not mean a slide should be made of cards. On a dark slide:

- Panels and cards: a wash that is clear at the top and plum at the bottom, `accent3` at 0% alpha to `accent6` (Plum `#914796`) at 34%. `wash()` applies it.
- Outlines on cards, panels and chips: a 0.75pt gradient from indigo `#443598` to rose `#A5455B`. `rim()` applies it. Chips have no fill, so the wash behind them shows through.
- Card headings and eyebrows inside cards: Lilac `#758CE5`. Body text: Cloud `#F7F8FD` or tint `#D6E2EE`.
- Orange `#FF5A4D` for numbers, step numbers, line icons, the slide eyebrow, a phrase in a headline, a milestone and a highlighted value, and nowhere else.
- No flat navy cards, no solid orange or blue outlines on cards, no glows on cards. A glow belongs behind the hero, drawn with `orb()`.

`box()` produces this by default, as `style="panel"` for a card and `style="chip"` for a pill. `style="solid"` brings back the flat fill for the one element on a slide that has to stand apart.

On a light slide the rim carries the family resemblance and the wash does not travel:

- Cards and panels: a flat Cloud fill on a White ground, or White on a Cloud or Sky ground. `box(..., style="light")` applies it, and `fill=` picks the card color.
- Titles and body text Midnight. Headings Medium Blue `#264580`. Orange for numbers, step numbers and line icons, as on dark.
- Never the plum wash, which turns pale pink on white, and never Cloud, tint or muted text, which disappears. `T()` and `box()` default to White text, so pass `color=` on every light slide.

### Extended palette
Illustration and supporting graphics only.
Plum `#914796` | Medium Blue `#264580` | Electric Blue `#4040D9` (minimal amounts, hairlines and glows) | Lilac `#758CE5` | Orbit `#15232E`

Track `#1B3A63` is the unfilled part of a ring on a dark slide. On a light slide pass `track=CLOUD`.

For charts, build series from Medium Blue, Lilac, Plum and Electric Blue, and reserve BMC Orange for the one value that carries the point.

### Typography
Tenorite is the BMC typeface for PowerPoint and the rest of Microsoft Office, and it installs automatically when a document using it is opened. The template's theme already sets it. Do not override the font on a run unless there is a reason, such as layout 17's invisible text.

Sofia Pro is the primary brand typeface for design work. It is not used in PowerPoint.

Type hierarchy from the brand guide:

- Eyebrow: bold or light, all caps, tracking +25
- Headline: semibold or bold, sentence case, tracking -30
- Subhead: light or extra light, sentence case, tracking -10
- Body: light or regular, left aligned
- At least two weights of difference between headline and body

## Building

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

closing = add(5)
pic = closing.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))
pic.left = int((SW - pic.width) / 2); pic.top = int((SH - pic.height) / 2)

save(OUT)
```

Read `<skill>/assets/examples/eng_leaders_v2_build.py` for the full range: it builds every composition in the reference deck from these same calls.

### The helpers in bmc.py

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
- `gradient(shape, stops, angle)`, `veil(s, l, t, w, h, stops, angle)`, `wash(shape)`, `rim(shape)` - fills.
- `box(s, l, t, w, h, text, style="panel"|"chip"|"light"|"solid")` - the house card, chip or panel.
- `bar_chart(s, l, t, w, h, cats, vals, highlight=i, ink=WHITE)` - a one-point chart.
- `adjust(shape, **vals)` - preset geometry: angles in degrees times 60000, ratios times 100000.
- `photo()`, `back()`, `lift()` - images and lifted parts, for the rare deck that needs them.
- Pattern fields: `find()`, `findall()`, `retext()`, `setruns()`, `trim()`, `statfields()`, `cover_title()`, `fit()`, `force()`.

Colors: `MIDNIGHT`, `WHITE`, `ORANGE`, `CLOUD`, `SKY`, `TINT` (body text on dark), `MUTED`, `MEDBLUE`, `LILAC`, `PLUM`, `ELECTRIC`, `TRACK`, `PALE`, `CARD`. Slide size `SW`, `SH`, and `LOGO` for the closing slide.

Notes that save rework:

- Draw the glow first, then the shapes on it, then the text. Shapes stack in the order they are added.
- Build a schedule from dates, not hand-placed inches: a function that maps a date or a week to x, as the reference does on slides 8, 15, 16 and 20, keeps every bar, tick and milestone aligned and makes a date change a one-line edit.
- When labels crowd, alternate them above and below the line and narrow the crowded side.
- `ph.insert_picture(path)` only works on a PICTURE placeholder.
- A pattern you claim with `use()` keeps its own animations. `save()` prunes any step that lost its shape when you deleted or trimmed one.
- To fix a slide, edit `build.py` and re-run. Never patch the saved pptx by hand, because the next build overwrites it.

## Verifying

`bash render.sh build.py` builds, lints, converts and writes `sheet.png`, three slides across. `bash render.sh build.py 11 20` renders just those slides at a larger size. Read the whole sheet, then read the slides that need a closer look at the larger size, since small text problems hide at contact-sheet scale. `save()` stops the build on a placeholder with no size or an animation step pointing at a missing shape, the two faults PowerPoint reports as a damaged file and LibreOffice never shows.

Check every slide for:

- A title wrapping to a second line, or crowding the eyebrow or a chip.
- Text running past its box, overlapping a neighbour, or clipped at the slide edge.
- Text inside a circle or pill breaking mid-word or sitting off centre, which means it was laid on top instead of written in with `label()`.
- Prompt text like "Click to edit" that survived.
- Text in a color that disappears on its ground: TINT, Cloud or muted text on a light slide, Midnight on a dark one.
- Body text under 13pt or labels under 11pt.
- A pattern slide still carrying its original corporate text.

Then look at it as a designer, against the reference sheet:

- Does each slide have a clear hero? Does it look as finished as the reference?
- Card grids on more than a quarter of the slides, or a slide that would look the same with different content poured into it.
- Anything that reads as an agenda: a numbered list of headings with nothing else to say about them.
- A slide of questions, or a title phrased as a question, unless the user asked for one.
- A photo in an internal deck.
- Orange on more than one or two things on a slide, or covering a large area.
- Two neighbouring slides with the same composition, a long run on one ground, or a deck that flips ground on every slide.
- Empty bands where the content bunched at the top or bottom of the slide.

## Delivering

Save the deck under its name, such as `Q3 roadmap review.pptx`. In the Claude app, copy it to `/mnt/user-data/outputs/` so the user can download it. In Claude Code, save it in the folder the user is working in, or the one they name. Tell the user the file name in plain language.

If the deck is open in PowerPoint, say so, because the copy on disk is replaced while the version in memory is not, and saving from PowerPoint puts the old one back.

For a revision, edit `build.py` and rebuild. When the build script is gone, because the session that made it ended, either rebuild from the delivered deck's content in a new script or edit the delivered file directly, whichever is less work. Keep `build.py` next to the deck until the user is done with it, and offer it to them so a later session can pick up the revision.

## Pattern library

The shell's 27 pattern slides are a reference library and a parts bin. Look at them after the design pass, never before it, for three things: proportions and spacing to borrow, parts to lift with `lift()` such as icons and art, and the rare case where a pattern already is the slide you designed. Claim one whole only when its composition is what the design pass arrived at independently and the content fills it without a point being split, merged, padded or cut short. Two or three claimed patterns in a deck is plenty, apart from the cover, which every deck uses.

All 27 are dark, so every light slide is built. Claim one with `use("name")`, rewrite its text, and `save()` deletes every pattern left unclaimed. Patterns are addressed by the words their fields currently carry, not by shape index, and some trim to fewer units. Before claiming a pattern, read `<skill>/references/patterns.md`, which lists every pattern, the handle for each of its fields, which ones trim, and their geometry.

When a pattern has fewer slots than you have content, build the slide. Never shrink type to fit or merge two points into one slot.

Pattern names: `hero-three-statements`, `stat-row-4`, `layer-stack`, `two-columns-icons`, `card-row-4-icons`, `flow-three-panels`, `two-panels-nested`, `card-row-4-numbered`, `customer-story`, `stats-photo`, `card-row-5-numbered`, `topic-bubbles`, `hub-wheel`, `persona-rows`, `outcomes-callout`, `icon-flow-4`, `timeline-4`, `three-orbs`, `icon-list-graphic`, `venn-3`, `feature-screenshot`, `persona-columns`, `evolution-arc`, `step-row-5-chips`, `two-panels-chips`, `stat-bubbles`, `cover`.
