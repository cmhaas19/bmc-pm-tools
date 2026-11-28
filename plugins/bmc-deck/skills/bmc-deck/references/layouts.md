# Layout catalog

Index is the position in `prs.slide_masters[0].slide_layouts`. Character budgets are estimates from box geometry at the layout's own type size - treat them as a warning line, and let the render decide.

## 14 - CoverSlide_option5
The older title slide, for a deck that has to carry the BMC Confidential badge. Otherwise open with the `cover` pattern. Carries the BMC logo, the BMC Confidential badge and the background art.
`0` title (set with `fit()`) | `10` subtitle (20pt) | `11` presenter name (20pt) | `12` date or venue (20pt)

The title box is narrow and the type is large, so at 60pt even a short title runs past the box. Set the title size by length with `fit()` rather than leaving it at 60pt. Fill `0` and `10` only, so the name and date placeholders are removed.

## Dividers - 12, 4, 8, 11
Same placeholder map, different background art. Pick by topic.
`0` title (set with `fit()`) | `10` summary paragraph (16pt, ~300 chars) | `11` eyebrow, all caps (18pt, ~30 chars)

Divider titles overflow the same way the cover does. Run them through `fit()` too.

- `12` **1_DividerSlide_AI** - orbital line art. AI, platform, architecture.
- `4` **6_DividerSlide_Growth** - concentric rings, title sits higher on the slide. Growth, business, market.
- `8` **5_DividerSlide_DataTrend** - bar chart art. Metrics, results, financials.
- `11` **10_DividerSlide_Visibility** - prism art. Observability, operations, visibility. Renders slowly.

## 9 - prefered layout _ dark
The workhorse for a dark built slide. `dark()` creates it and runs `topblock()`, because the layout puts the title block too low.
`15` eyebrow, all caps (18pt) | `0` title (40pt, **one line**, ~45 chars) | `14` subhead (20pt, 2 lines, ~170 chars) | `11` body content (14pt, 3.24" tall) | `12` source or footnote (7pt) | `3` footer

Leave `11` out and build shapes in the content band instead.

## 19 - Title and Content - White
The workhorse for a light built slide: diagrams, tables, charts, anything that needs to be read closely. `light()` creates it.
`0` title (40pt, ~45 chars per line) | `11` content (18pt, 5.08" tall)

For a Cloud or Sky ground, pass `bg=CLOUD` or `bg=SKY` to `light()`.

For a native table, fill `11` with an empty string so `add()` keeps it, `pin()` it, read `left`, `top` and `width`, remove it, and build the table at that geometry with `shapes.add_table`. Style the cells rather than relying on the default table style: Midnight fill with white bold text on the header row, and White and Cloud alternating underneath with Midnight text. A table drawn from rules and text, as on slide 18 of the reference, usually looks better.

## 6 - 3_Title and 3 boxes
Three parallel items of equal weight when the content is short.
`0` title (36pt, 2 lines, ~96 chars) | `12` `13` `14` the three boxes | `3` footer

Each box has two levels: level 1 is the 18pt heading and level 2 is the 12pt body. Pass a list of `(text, level)` pairs. The boxes sit high with space beneath them, so a built slide usually looks better.

## 17 - BigStats_1
Three headline metrics with no supporting sentence. `stat-row-4` is the better slide when each figure needs a line of context.
`0` title (40pt, ~58 chars) | `16` `17` `18` the numbers (80pt, **4 characters each**) | `13` `14` `15` the label under each number (15pt, ~64 chars)

At 80pt in a 3.31" box, five characters already wrap. "$4.2M" breaks to a second line. Round to "$4M", or move the precision into the label.

The title and the three labels inherit a text color that lands dark on the dark background, so they come out invisible while the numbers show. Force them after filling: `force(s, 0, size=40, color=WHITE, bold=True)` and `force(s, i, size=15, color=TINT)` for 13, 14 and 15.

## 18 - BigQuote_slide_Dark
One quote or one big idea. The right slide for evidence in somebody else's words.
`0` quote (58pt, **~90 chars**) | `1` attribution (20pt)

The quote box is 0.44" wider than the slide, so a long line runs off the right edge and is cut. Check the render.

## 2 - Specialty - 15 Hero - Big Image Statement
A statement over a full-bleed image. Customer-facing decks only.
`13` picture, full bleed | `0` title (40pt, 3 lines, ~63 chars) | `12` supporting text (15pt, ~250 chars) | `3` footer

## 20 - 2_Slide layout with photography
Content on the left, photo down the right side. Customer-facing decks only. `stats-photo` is this layout already filled in.
`0` title (40pt, ~58 chars) | `12` body (15pt, ~250 chars) | `10` picture (6.38" wide, right edge) | `3` footer

## 1 - Core - 12 Image - Full Bleed
`10` picture, nothing else.

## 13 - 3_Customer_Story_light
Customer story with challenge, solution and three results. `customer-story` is this layout already filled in, and starting from the pattern is easier than filling fourteen placeholders.
`25` customer logo | `0` title (20pt) | `23` challenge (14pt) | `24` solution (14pt) | `21` customer quote (24pt) | `22` name and role (12pt) | `16` `18` `20` result numbers (60pt, ~5 chars each) | `13` `17` `19` result labels (14pt) | `26` disclaimer | `3` footer

## 5 - Logo_Only
A logo closing slide, only when the user asks for one, since a deck ends on its last content slide by default. The layout is empty despite the name, so it gives a plain Midnight slide and nothing else. Add the logo:

```python
closing = add(5)
pic = closing.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))
pic.left = int((SW - pic.width) / 2); pic.top = int((SH - pic.height) / 2)
```

## Layouts used by the patterns
0 `Core - 05 Dark Content`, 7 `1_Standard_Layout_Dark` and 22 `27_Custom Layout` carry patterns and are worth knowing, but build new slides on 9 or 19.

27 to 34 are the CAB deck's own layouts, brought in with the CAB patterns and named with a `CAB ` prefix: 27 `Standard_Layout_Normal`, 28 `1_dark_layout_1`, 29 `2_Standard_Layout_Normal`, 30 `4_Standard_Layout`, 31 `2_no-eyebrow_Layout_Dark`, 32 `prefered layout _ dark`, 33 `1_Standard_Layout_Normal`, 34 `1_Logo_Only`, which carries the cover's wave art. They exist so the CAB patterns keep their own title position and footer. Build new slides on 9 or 19.

## Layouts to avoid
3, 15, 16, 21, 23, 24, 25, 26 are near-duplicates of 9 and 19 or Google Slides import leftovers. Layout 10 crashes LibreOffice, so it cannot be render-verified. Use 11 instead, which is the same layout with the same art.
