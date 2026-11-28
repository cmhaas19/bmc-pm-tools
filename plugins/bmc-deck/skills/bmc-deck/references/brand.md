# Brand reference

The BMC palette, the house finish for cards and chips, and typography. Read it before building, together with the BMC visual language section in SKILL.md.

## Core palette
| Name | Hex | Use |
|---|---|---|
| BMC Orange | `#FF5A4D` | Accents, large text, CTAs. Sparingly, to add emphasis rather than dominate. |
| Midnight | `#052140` | Primary text on light backgrounds, and the primary dark background. Used in place of black. |
| White | `#FFFFFF` | |
| Sky | `#EDFBFF` | Light background, alternate to white. |
| Cloud | `#F7F8FD` | Subtle blue-gray background, alternate to white. |

## House style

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

## Extended palette
Illustration and supporting graphics only.
Plum `#914796` | Medium Blue `#264580` | Electric Blue `#4040D9` (minimal amounts, hairlines and glows) | Lilac `#758CE5` | Orbit `#15232E`

Track `#1B3A63` is the unfilled part of a ring on a dark slide. On a light slide pass `track=CLOUD`.

For charts, build series from Medium Blue, Lilac, Plum and Electric Blue, and reserve BMC Orange for the one value that carries the point.

## Typography
Tenorite is the BMC typeface for PowerPoint and the rest of Microsoft Office, and it installs automatically when a document using it is opened. The template's theme already sets it. Do not override the font on a run unless there is a reason, such as layout 17's invisible text.

Sofia Pro is the primary brand typeface for design work. It is not used in PowerPoint.

Type hierarchy from the brand guide:

- Eyebrow: bold or light, all caps, tracking +25
- Headline: semibold or bold, sentence case, tracking -30
- Subhead: light or extra light, sentence case, tracking -10
- Body: light or regular, left aligned
- At least two weights of difference between headline and body
