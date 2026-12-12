---
name: "bmc-deck"
description: "Build a BMC-branded PowerPoint deck from the corporate template. Use for any BMC work deck - exec or QBR review, roadmap, customer briefing, enablement - or when asked for BMC slides or a BMC pptx."
---

# BMC deck builder

The baseline for every deck is `BMC_CorporateOverviewDeck_2026`. Its master, layouts, theme palette, Tenorite typography, footers and background art come through the template shell, and the BMC brand guide sets the rules for color, type, graphics and data visualization. Inside those rules the layout and the visual of each slide are open. Design every slide from scratch for its own content, and make it the best slide that content can be, as a designer at BMC's agency would.

## The bar

`<skill>/assets/examples/eng_leaders_v2.png` is the contact sheet of a 21-slide internal deck that sets the level of design and professionalism every deck should reach. `<skill>/assets/examples/eng_leaders_v2_build.py` is the script that built it. Look at the contact sheet before designing any deck, and hold every slide to it: a strong hero on every slide, large confident type, glows, gradients, rings, arcs and thin line work on Midnight, crisp diagrams on Cloud and White, orange used only for the point, and no two neighbouring slides built the same way. When a slide in a new deck has the same shape of content as one in the reference, read how the reference built it and reuse the approach. Follow its design, not its ending: it closes on a logo slide, which is no longer the default. See The deck's spine.

Most decks this skill builds are for an internal audience: managers, the ELT, engineering leaders, product leaders. Unless the user says the deck is for customers or the field, three rules follow:

- **No photography.** Depth comes from brand graphics, not stock photos of people, buildings or landscapes, which read as marketing. Use photos only when the user asks for them or the deck is for customers or the field.
- **Nothing that reads as an agenda.** A numbered list of headings down the left of a slide, especially over a picture, reads as filler. When content really is a list, give it structure that means something: tie each item to its point on a timeline, split it by who brings it, plot it, or rank it with a status.
- **Text sits inside its shape.** A label in a circle, a pill or a bar is written into that shape with `label()`, so it stays centred both ways. A text box laid on top of a shape drifts off centre in PowerPoint.

The shell also carries 27 finished slides from the corporate deck and the 2026 Control-M CAB, the patterns. They are a reference library and a parts bin, documented in the Pattern library at the end of this file. They are not a menu. A deck built by picking the nearest pattern for each slide, or by filling a grid of the same rounded cards on every slide, is the failure this skill exists to prevent.

Decks are visual. A slide makes its point with one strong visual idea, and the words are what the picture cannot say. A slide that is a title over four sentences, or a title over a grid of text boxes, is a failure of the build, not a style preference.

## Assets

Everything the skill needs ships in this skill's own folder, called `<skill>` below: the folder this SKILL.md is in. Find its absolute path once at the start and use it everywhere.

- `<skill>/assets/BMC_Template_Shell.pptx` - the corporate template built from the overview deck, carrying its master, 35 layouts and the 27 pattern slides. 16MB. Every deck starts from a fresh copy, which importing `bmc.py` opens for you.
- `<skill>/scripts/bmc.py` - every build helper, as one module. Build scripts import it and hold nothing but slides.
- `<skill>/scripts/render.sh` - builds a deck and renders a contact sheet in one command.
- `<skill>/assets/examples/` - the reference deck's contact sheet and build script. See The bar.
- `<skill>/assets/logos/` - the BMC logo in standard, reversed and all-midnight versions, as png and svg. `bmc.py` exposes the reversed one as `LOGO`, for a logo closing slide when the user asks for one.
- `<skill>/assets/BMC_Layout_Probe.pptx` - one slide per layout with placeholder indices labeled.
- `<skill>/references/building.md` - how a build script is written, every helper in `bmc.py`, and where titles and content sit. Read it before writing `build.py`.
- `<skill>/references/layouts.md` - the layout catalog: which layout to use, its placeholders and their limits. Read it before writing `build.py`.
- `<skill>/references/brand.md` - the BMC palette, the house finish for cards and chips, and typography. Read it before writing `build.py`.
- `<skill>/references/writing-style.md` - the default writing style for slide text. Read it before writing any slide text. See Slide text.
- `<skill>/references/patterns.md` - the handles and trim geometry for the pattern slides. Read it only when claiming a pattern. See Pattern library.

The full corporate overview deck is not bundled. If the user needs a photo or a whole slide from it, ask them for the file. The BMC brand guides are kept with the repo's maintainer files, not in the skill, and the visual language section below captures what matters for slides.

If `assets/BMC_Template_Shell.pptx` is missing, the skill was installed without its assets. Say so and ask the user to install the bmc-deck zip, rather than rebuilding the template from scratch.

## Where the work happens

Build and render wherever you can run code. In the Claude app, that is your own workspace, which has python-pptx, LibreOffice and pdftoppm, and a full 21-slide build and render takes about 15 seconds. In Claude Code, it is the user's machine, which needs `python-pptx`, `Pillow`, `cairosvg`, LibreOffice and poppler. If any are missing, tell the user what to install (`pip3 install python-pptx Pillow cairosvg`, `brew install --cask libreoffice`, `brew install poppler`) before building. `cairosvg` draws the picture behind `svg_art()` and needs the cairo library, which poppler brings with it on a Mac. When it is missing in the Claude app, install it there with `pip install cairosvg`.

Work in a folder of your own, such as a scratchpad or a new folder the user names, never inside `<skill>`. Copy `render.sh` into it or call it by its full path.

Tenorite is often not installed where the render runs, so renders substitute a wider stand-in font. A title near its limit wraps in the render and fits in PowerPoint. PowerPoint's own metrics differ too, so size every title, statement and hero figure box with about 10% spare width beyond what the render shows. A tight fit in the render is not proof that it fits. Renders catch overflow, collisions, empty placeholders, invisible text and broken layouts, and the final look is whatever PowerPoint shows. LibreOffice is also more forgiving than PowerPoint about incomplete geometry and broken animations, which is why `save()` lints every build.

## Workflow

1. **Gather.** Find `<skill>` and read the source material, then ask the intake questions below.
2. **Outline.** Start with the deck's one idea and its motif, as described under The deck's spine. Then one line per slide: dark or light, the hero and the composition in your own words, where the motif appears, and the title. Never a pattern name. Read it top to bottom as a designer would and fix runs on one ground, neighbours with the same composition and stretches of boxes. When the deck redesigns or extends existing material, put the outline in chat and start building in the same turn, so the user can redirect without waiting on an approval round. When the content is new and the direction is unclear, get the outline approved first.
3. **Build.** Read `references/building.md`, `references/layouts.md` and `references/brand.md` first. Then write one script, `build.py`, that imports `bmc.py` and builds every slide in order. A rerun always starts clean from the shell.
4. **Verify.** `bash render.sh build.py` builds, lints and writes `sheet.png`. Read it, then render the slides you want to inspect closely at a larger size with `bash render.sh build.py 4 9`. Fix, re-run, repeat until the checks in Verifying come back clean. Expect two or three rounds.
5. **Take a fresh look.** When a subagent is available, give it only the rendered slide images, the reference contact sheet (`<skill>/assets/examples/eng_leaders_v2.png`) and the deck's one idea, and not `build.py`. Ask it to judge each slide as a designer would against the reference, with the defect checks in Verifying second, and to name the weakest slides and why. Fix what it finds and re-render. When no subagent is available, do the same review yourself from the images alone, before rereading any code.
6. **Deliver.** Give the user the `.pptx` and show its final contact sheet, and nothing else. See Delivering.

### Intake questions

Before outlining, settle three things. A question is answered only when the user's request or material states the answer outright, such as "for my leadership team", "under 10 slides" or "to get the headcount approved". A guess from the material, however likely, does not answer it.

Ask every question left unanswered, all together in one message, before reading the references or writing an outline. Use a multiple-choice question tool when you have one, and otherwise ask in your reply and end your turn there. Give each question its default so the user can skip it. Use a default only when the user skips that question or tells you to go ahead, and then say which defaults you used when you share the outline. When the request answers all three, do not ask anything and go straight on.

1. **Who is the deck for?** Your leadership or the ELT · Engineering or product leaders · Customers or the field · An enablement or training session. Default: your leadership. This picks the deck arc below and the rules that go with it: only a customer or field deck uses photography, and a leadership deck leads with the answer and puts detail in an appendix.
2. **How long?** Under 10 slides · 10 to 20 slides · Fit a time slot, such as "30 minutes", at about two minutes a slide. Default: what the content needs, at most 15 slides. Hold the main deck to that budget, counting the cover. Detail that does not fit goes in an appendix after the last content slide, and never into smaller type.
3. **What should the room do afterward?** Approve an ask · Agree on a direction · Be informed. Default: approve an ask when the material contains one, otherwise be informed. This sets both ends of the deck: the answer on the slide after the cover, and the last slide. For an ask, the last slide is the asks, as Deck arcs describes. For a direction, it is the recommendation and what it commits the team to. For being informed, it is the one takeaway the audience should leave with. The deck never ends on next steps, on questions or on a logo.

Every slide makes one point, and the title states that point as a sentence rather than naming a topic. "Renewals hold at 94%" beats "Renewals."

## The deck's spine

Four things hold a deck together. Settle them at the start of the outline, before any slide.

- **One idea.** Name the single idea the deck exists to land, as a short phrase someone could repeat in a meeting without explaining it, in the form "[what changed] pays for itself" or "[the metric] moves with [the driver]". Write it from the user's material. It is one idea, never two or three. If the material will not reduce to one, the request is two decks, so say so. Use the same phrase, word for word, on the slide after the cover, the last slide, and the slide where the argument turns. Do not paraphrase it.
- **The answer first.** The slide after the cover states the one idea as a claim, with the evidence that carries it, as the answer to what the room is there for. It never previews the deck: no "By the end, you'll see…", "Today we'll cover…", "In this deck…" or "What you'll learn". A topic title like "Where [the metric] comes from" over "By the end, you'll see why…" becomes the claim itself: "[The metric] grows when [the driver]."
- **The same idea last.** The last slide returns to the one idea in the same words and carries the asks, the recommendation or the takeaway. It is the slide that stays on screen while people respond.
- One motif. Name one recurring brand element at the outline stage: concentric rings, a node-and-hairline system, the brandmark line art or a glow treatment. Draw it with `svg_art()`, as Custom SVG art describes, and carry it through the cover, the answer slide, the slide where the argument turns and the last slide, varied in scale and position rather than copied, with lighter echoes elsewhere. It is not a color bar or a stripe.

Between the two ends, every slide is evidence for the one idea. A slide that does not is cut or moved to the appendix.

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

### Custom SVG art

`svg_art(s, svg, x, y, w, h)` places SVG markup you write by hand as one picture. It gives a slide what native shapes struggle to match: layered radial glows, arcs at exact angles, gradient strokes, concentric rings with falling opacity, and curves drawn to true scale. Current PowerPoint and current LibreOffice draw the vector, and older versions of both draw the PNG that `svg_art()` renders alongside it. `references/building.md` has an example.

- One `svg_art()` per slide at most, and it is hero art only: the glow field behind a statement, the motif rings, a curve or a scale drawn to true proportion, a dense pattern of line work. Nothing decorative that competes with the hero.
- No words inside the SVG. Titles, labels, figures and anything a presenter might change or read aloud stay native text on top, set with `T()`, `label()` or the placeholders, so they stay editable, searchable and in the template's fonts.
- Diagrams whose parts a build reveals one click at a time, or whose nodes and connectors a presenter may want to move, stay native shapes. An SVG is one picture, so `build()` cannot reveal its parts and PowerPoint cannot edit them. SVG is for the art behind or around such a diagram.
- Draw it for this slide's content and geometry, in the brand hex values from `references/brand.md`. Orange marks only the point. Two colors at most per gradient.
- Make every gradient id unique within the deck. Round coordinates, and embed no raster images or fonts. Keep to gradients, opacity, strokes and dashes, and leave out filters, masks and blend modes, which the renderers draw differently.

Recipes:

- A radial glow: a `radialGradient` from Electric Blue `#4040D9` or Plum `#914796` to the same color at `stop-opacity="0"`, filling a circle.
- Concentric rings: three to five unfilled circles stroked in Lilac `#758CE5`, with opacity falling outward: .45, .3, .18, .1.
- A gradient stroke: a `linearGradient` from Lilac `#758CE5` to Plum `#914796` as the `stroke` of a curve.
- An arc: a circle with `stroke-dasharray` set to the arc's length and the rest of the circumference, rotated so it starts where the arc starts.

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

## Motion

Motion is quiet and rare, and every piece of it has a job: reveal points in the order the presenter makes them, show one thing changing, or bring the eye to the point. Nothing moves for decoration. `bmc.py` holds the motion helpers, documented in `references/building.md`.

- **Every slide fades in.** `save()` gives every slide the same short Fade, and replaces any other transition a pattern brought with it. Never use another transition style.
- **Builds, on at most 3 slides.** `build()` reveals parts of a slide one click at a time, at most 4 clicks per slide. Use it only where the presenter walks through a sequence: steps in a process, milestones on a timeline, items in a ranked list, or the asks. Each click reveals the next part of the visual and its label together. Titles, subheads and paragraphs never animate, and nothing exits, spins, bounces or flies in.
- **Morph, on at most 2 slides.** `morph()` moves matching shapes from the slide before to this one, so a change is seen rather than described: plan then forecast, today then proposed, the whole diagram then the part that matters. Build the two slides as a pair with the same layout, and give each shape that changes the same `pair()` key on both.
- **The deck reads with motion off.** A build only reveals, so each slide's final state is complete, and the printed deck and the contact sheet show every slide whole. Never hide anything behind a click that the slide needs.
- **No motion when it will not be presented.** When the user says the deck is a pre-read, a handout or only for printing, call `save(path, motion=False)`.

`save()` stops the build when motion goes over the budget. Pass `more_motion=True` only when the user asked for more.

## Slide text

Every word, name and number on a slide comes from the user's request or material. The quoted examples in this skill and its references show form only, so never reuse their wording, products or figures in a deck.

Slide text follows the writing style in `<skill>/references/writing-style.md`. It is a default, not a brand rule. When the user gives their own writing rules, asks for a different tone, or shares a document whose voice the deck should match, theirs win. The brand rules in this file and in `references/brand.md`, for color, type, layout and graphics, do not change with the user's writing style.

## Deck defaults

- Dark and light together. Midnight `#052140` and the light grounds (White, Cloud, Sky) are both part of the house look, and moving between them changes the feel of the deck, which matters most in a long one. Choose the ground slide by slide, for what the content needs and for how the deck flows. There is no default ratio.
- Light suits dense tables and charts, anything read closely, a screenshot of a light UI, a working-session slide and a change of pace after a run of dark slides. Dark suits statements, big figures, glows, gradients, diagrams and every pattern.
- A switch of ground can mark a new section on its own, so a light run between dark ones can stand in for a divider. In a long deck, avoid more than four or five slides in a row on one ground, and avoid flipping on every slide.
- The cover and the dividers stay dark.
- Every deck opens with the `cover` pattern. It holds the title and the subtitle only.
- No logo closing slide. A deck ends on its last content slide, because that is the slide on screen while people respond. A slide with only the BMC logo, "Thank you", or a list of contributors is the same mistake as a questions slide. Add the logo closing slide only when the user asks for one, as described in `references/layouts.md` under layout 5. An appendix, when there is one, follows the last content slide behind a divider.
- The `cover` carries no "BMC Confidential" badge. When a deck has to carry the badge, open with layout 14 instead, which adds it automatically, and leave its presenter name and date placeholders unfilled so they are removed.
- Status chips, such as "Product position", "Proposed" or "Illustrative", mark where a slide stands. Use `chip()`, one per slide at most.
- Footers and slide numbers come from the layouts. Leave them alone.
- Speaker notes only when asked.
- Assume the deck is presented live, which means few words per slide and the argument carried by the visuals. When the user says it is a pre-read or a handout, allow fuller sentences on each slide and call `save(path, motion=False)`, as Motion describes.
- No questions slides. A deck never ends on, or includes, a slide of questions: not "Open questions", "What we are testing", "N questions the plan has to answer", "Questions?" or "Discussion". When the material leaves something open, settle it where it comes up: state the answer, or turn it into one of the asks, naming the decision needed. Build a questions slide only when the user asks for one.

## Deck arcs

Starting points for the order of a deck, not for its look. Every arc opens with the cover and the answer and ends on the same idea, as The deck's spine describes. The arcs list what goes between. Each slide in these arcs still goes through the design pass. Add light slides wherever the content and the pacing call for them, and cut anything the meeting does not need.

**Exec or QBR review.** Cover, where things landed and what is being asked for, the numbers that matter, a divider into results, a slide per program, risks and what is needed to clear them, the asks. Lead with the answer and the ask. Detail goes in the appendix after the asks.

End on the ask rather than on next steps. Name the number of asks in the title, give each one a heading in first person plural and a sentence saying what it means in practice, and leave the internal to-do list out or put it in the appendix. Two asks on one slide is better than an awareness slide followed by a four-row next-steps slide.

**Roadmap and strategy.** Cover, the problem worth solving, the numbers behind it, a divider into the plan, the investment themes, a slide per horizon or theme, what ships when, the investment ask.

**Product or customer advisory session.** Cover, the answer, the platform position, where the product has come from, who it serves, a slide per capability, any integration flow, what ships when, what we want from the room.

**Customer or field-facing.** Cover, the opening position, what the product does, how it fits together, a customer proof point, a quote, what we propose the customer does next, stated as the ask. Heavier on photography and full-bleed images than an internal deck.

**Internal enablement.** Cover, what the audience will be able to do afterward, a divider per module, anything dense enough to need reading on light slides, what the audience can now do.

**A business case or a working session.** Cover, the shape of the thing as an org or flow diagram, the numbers, who carries what today, a quote if the evidence is somebody else's words, today against the proposal, the scope, the in-and-out-of-scope boundary, the asks.

## Verifying

`bash render.sh build.py` builds, lints, converts and writes `sheet.png`, three slides across. `bash render.sh build.py 11 20` renders just those slides at a larger size. Read the whole sheet, then read the slides that need a closer look at the larger size, since small text problems hide at contact-sheet scale. `save()` stops the build on a placeholder with no size or an animation step pointing at a missing shape, the two faults PowerPoint reports as a damaged file and LibreOffice never shows.

Check every slide for:

- A title wrapping to a second line, or crowding the eyebrow or a chip. `save()` stops on a title too long for a `dark()` or `light()` slide. Check pattern and `top_title()` titles by eye, because the render's wider font can hide or invent a wrap.
- Text running past its box, overlapping a neighbour, or clipped at the slide edge.
- Text inside a circle or pill breaking mid-word or sitting off centre, which means it was laid on top instead of written in with `label()`.
- A headline that leaves one word alone on its last line, a word broken mid-word, or a figure separated from its unit or currency sign. Check hero figures and statement titles first, since the eye lands on them first. When a statement title must take two lines, break it on purpose at a phrase boundary.
- Prompt text like "Click to edit" that survived.
- Words inside an SVG, or more than one `svg_art()` on a slide.
- Text in a color that disappears on its ground: TINT, Cloud or muted text on a light slide, Midnight on a dark one.
- Body text under 13pt or labels under 11pt.
- A pattern slide still carrying its original corporate text.

Then look at it as a designer, against the reference sheet:

- Does each slide have a clear hero? Does it look as finished as the reference?
- A hero that could be drawn and is not: a bare list where a hub, a scale or a timeline would carry the point.
- An SVG standing in for a diagram that a build or an edit needs.
- Card grids on more than a quarter of the slides, or a slide that would look the same with different content poured into it.
- Anything that reads as an agenda: a numbered list of headings with nothing else to say about them.
- A slide of questions, or a title phrased as a question, unless the user asked for one.
- A deck that ends on a logo, "Thank you" or next steps instead of the one idea and the asks or takeaway, unless the user asked for a logo closing slide.
- A slide that previews the deck instead of stating its point: "By the end…", "Today we'll…", "You'll see…", or a topic title in the form "Where [the metric] comes from".
- No single idea you can point to, or the idea phrased differently on the second slide and the last slide.
- The motif missing from the cover, the answer slide, the slide where the argument turns or the last slide, copied at the same scale and position each time, or standing in as a color bar or a stripe.
- A photo in an internal deck.
- Orange on more than one or two things on a slide, or covering a large area.
- Two neighbouring slides with the same composition, a long run on one ground, or a deck that flips ground on every slide.
- The same composition used twice anywhere in the deck, such as two rows of big numbers or two slides of identical rings, unless the repetition carries meaning.
- A chart with a value axis, gridlines or tick labels. Charts label their values directly, as Visual vocabulary describes.
- Three or more identical shapes in a row, such as rings or gauges, carrying numbers that one chart would compare better.
- A slide that could merge with a neighbour: two slides about the same numbers, or a slide whose content is one small element, such as a short table or a single statement over decoration, that belongs on another slide. Merge them into one composition.
- Empty bands where the content bunched at the top or bottom of the slide.
- Motion without a job: a build on a slide that is not a sequence, a build whose clicks do not follow the order the presenter speaks, or a Morph between slides that do not show the same thing changing.

Last, compare the slides with each other, not each slide with itself:

- Titles and eyebrows at a different position, size or weight on slides of the same type.
- Chart labels, figure styles or card finishes that change from slide to slide, unless the one that differs is the point.
- Spacing between blocks that varies from slide to slide.

## Delivering

The user gets one file: the deck, saved under its name, such as `Q3 roadmap review.pptx`. Never deliver the PDF, `build.py`, `deck.pptx`, the per-slide PNGs or anything else the build and render leave behind. They stay in your working folder.

Show the contact sheet from the final render with the deck, so the user sees the whole deck without opening PowerPoint. Re-run `render.sh` after the last fix so the sheet matches the deck, and name it after the deck, such as `Q3 roadmap review - slides.png`.

- In the Claude app, copy exactly two files to `/mnt/user-data/outputs/`: the `.pptx` and the contact sheet. The contact sheet shows as a picture in the reply, and the `.pptx` is the one file to download.
- In Claude Code, save the `.pptx` in the folder the user is working in, or the one they name, and the contact sheet beside it, and give the path to the deck.

Tell the user the deck's file name in plain language, and invite them to name any slide by its number on the sheet to change it.

If the deck is open in PowerPoint, say so, because the copy on disk is replaced while the version in memory is not, and saving from PowerPoint puts the old one back.

For a revision, edit `build.py` in your working folder and rebuild. When the build script is gone, because the session that made it ended, rebuild from the delivered deck's content in a new script or edit the delivered file directly, whichever is less work. Deliver the PDF or the build script only when the user asks for it.

## Pattern library

The shell's 27 pattern slides are a reference library and a parts bin. Look at them after the design pass, never before it, for three things: proportions and spacing to borrow, parts to lift with `lift()` such as icons and art, and the rare case where a pattern already is the slide you designed. Claim one whole only when its composition is what the design pass arrived at independently and the content fills it without a point being split, merged, padded or cut short. Two or three claimed patterns in a deck is plenty, apart from the cover, which every deck uses.

All 27 are dark, so every light slide is built. Claim one with `use("name")`, rewrite its text, and `save()` deletes every pattern left unclaimed. Patterns are addressed by the words their fields currently carry, not by shape index, and some trim to fewer units. Before claiming a pattern, read `<skill>/references/patterns.md`, which lists every pattern, the handle for each of its fields, which ones trim, and their geometry.

When a pattern has fewer slots than you have content, build the slide. Never shrink type to fit or merge two points into one slot.

Pattern names: `hero-three-statements`, `stat-row-4`, `layer-stack`, `two-columns-icons`, `card-row-4-icons`, `flow-three-panels`, `two-panels-nested`, `card-row-4-numbered`, `customer-story`, `stats-photo`, `card-row-5-numbered`, `topic-bubbles`, `hub-wheel`, `persona-rows`, `outcomes-callout`, `icon-flow-4`, `timeline-4`, `three-orbs`, `icon-list-graphic`, `venn-3`, `feature-screenshot`, `persona-columns`, `evolution-arc`, `step-row-5-chips`, `two-panels-chips`, `stat-bubbles`, `cover`.
