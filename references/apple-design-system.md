# Apple Design System — tokens and rules

Source: `VoltAgent/awesome-design-md` → `design-md/apple/DESIGN.md` (MIT, ★129k,
checked 2026-11-29). It is a page-by-page teardown of apple.com (homepage, store,
iPhone buy page, environment, accessories). Numbers below are from that file;
anything marked *(ours)* is a decision this skill adds for Chinese text.

Also cross-checked:

- `codedgar/Puppertino` ★1.2k MIT — HIG-flavoured CSS framework (macOS controls)
- `sakofchit/system.css` ★3.9k MIT — retro Apple (System 7), not the modern web language
- `rsms/inter` ★20k OFL — open-source SF substitute

## The five non-negotiables

1. **One accent colour.** Action Blue `#0066cc` is every link, every CTA, every focus
   ring. There is no second brand colour. On dark tiles links switch to `#2997ff`
   because Action Blue disappears there.
2. **Headlines are weight 600, never 700**, with slight negative tracking.
3. **Body is 17px / 400 / 1.47**, not 16px. The extra pixel is the reading pace.
4. **Section rhythm comes from surface colour**, not borders or shadows: white →
   parchment `#f5f5f7` → near-black `#272729` → white. Tiles are full-bleed, radius 0.
5. **Exactly one shadow** in the whole system: `rgba(0,0,0,.22) 3px 5px 30px`, and only
   under product photography. Cards, buttons and text never get shadows.

## Colour

| Token | Hex | Use |
|---|---|---|
| primary | `#0066cc` | every interactive element on light surfaces |
| primary-focus | `#0071e3` | 2px keyboard focus outline |
| primary-on-dark | `#2997ff` | links on dark tiles |
| ink | `#1d1d1f` | all text on light surfaces |
| body-on-dark | `#ffffff` | text on dark tiles |
| body-muted | `#cccccc` | secondary text on dark |
| ink-muted-48 | `#7a7a7a` | disabled, legal fine print |
| canvas | `#ffffff` | default surface |
| parchment | `#f5f5f7` | alternating tile, footer |
| pearl | `#fafafc` | ghost button fill |
| tile-1 / 2 / 3 | `#272729` / `#2a2a2c` / `#252527` | dark tiles, micro-steps apart |
| hairline | `#e0e0e0` | 1px card border |

No gradients anywhere. Depth comes from photography and surface alternation.

## Type ramp

| Token | px | Weight | LH | Tracking | Use |
|---|---|---|---|---|---|
| hero-display | 56 | 600 | 1.07 | -0.28 | hero headline |
| display-lg | 40 | 600 | 1.10 | 0 | tile headline |
| display-md | 34 | 600 | 1.47 | -0.374 | section head |
| lead | 28 | 400 | 1.14 | +0.196 | tile subcopy |
| lead-airy | 24 | 300 | 1.50 | 0 | editorial lead |
| tagline | 21 | 600 | 1.19 | +0.231 | sub-nav category |
| body-strong | 17 | 600 | 1.24 | -0.374 | inline emphasis |
| body | 17 | 400 | 1.47 | -0.374 | paragraph |
| dense-link | 17 | 400 | 2.41 | 0 | footer link stacks |
| caption | 14 | 400 | 1.43 | -0.224 | captions, buttons |
| fine-print | 12 | 400 | 1.00 | -0.12 | footer legal |
| nav-link | 12 | 400 | 1.00 | -0.12 | global nav |

Weight ladder is **300 / 400 / 600 / 700 — 500 is deliberately absent**.

## Space, radius, elevation

- Spacing: 4 / 8 / 12 / 17 / 24 / 32 / 48 / **80 (section)**. Base 8, with 17 as the
  typographic step that keeps body rhythm aligned to the 17px text.
- Radius: 0 (tiles) / 5 / 8 (utility button) / 11 (pearl capsule) / 18 (cards) /
  pill 9999 (CTAs, chips, search). Do not invent radii in between.
- Elevation: flat → 1px hairline → backdrop blur (`saturate(180%) blur(20px)` on
  parchment at 80%) → the single product shadow.

## Two button grammars

| | Primary pill | Utility rect |
|---|---|---|
| Shape | pill | 8px |
| Fill | Action Blue, white text | ink `#1d1d1f`, white text |
| Padding | 11×22 (hero CTA 14×28) | 8×15 |
| Text | 17/400 | 14/400 |
| Active | `scale(.95)` | `scale(.95)` |

Secondary pill = transparent + 1px Action Blue border + blue label (ghost).
The pill radius *is* the action signal — do not use it for passive chips.

## Layout

- Global nav 44px, true black `#000`, 12px links, collapses to hamburger at 834px.
- Sub-nav 52px, parchment at 80% + backdrop blur, category name 21/600, CTA right.
- Product tile: 80px vertical padding, centred stack, full-bleed, radius 0.
- Content locks at 1440px; text-heavy sections at ~980px; utility grids 3–5 columns,
  20–24px gutters.
- Breakpoints that matter: 1440 / 1068 / 834 / 734 / 640 / 480.

## 中文落地：把 Apple 的拉丁规则改成汉字规则

This is where a literal copy of the Latin system breaks. Five adjustments:

1. **Negative tracking must not touch Hanzi.** `-0.374px` on Chinese pulls glyphs into
   each other and destroys the em grid. Set `letter-spacing: 0` under `:lang(zh)`; keep
   negative tracking only for Latin-led display lines.
2. **Leading: match the measurement, don't guess.** Apple CN ships **48px / 52px = 1.083**
   for Chinese tile headlines (measured 2026-11-29), not a loosened 1.15. Keep 1.08 for
   1–2 line heads; go to 1.15+ only for 3+ lines, where the tight leading starts to crowd.
   Subheads run **19px / 26px = 1.37**. For long-form paragraphs use 1.7–1.75 — Apple's
   1.47 is tuned for one-line marketing copy, not for reading.
3. **Font stack swaps, not shrinks.** Start with `system-ui` — measured on macOS
   Chrome it resolves Latin to SF and falls back to PingFang for Hanzi (333.86 px vs
   352.81 px for the same string), which is exactly the pairing apple.com.cn lands on.
   Then `"SF Pro SC"` (Apple's own CN webfont, not redistributable) → `PingFang SC` →
   `Source Han Sans SC / Noto Sans CJK SC` → `Microsoft YaHei`. Off-Apple platforms,
   **Inter** is the closest open substitute (OFL); tighten its display tracking by about
   `-0.01em` and drop body line-height by 0.03 to compensate for its taller x-height
   *(source's suggestion, not verified here)*.
4. **17px body still works** for Chinese — but only with 1.7+ leading. At 15–16px, Chinese
   body needs 1.8. Never go below 14px for Chinese body copy.
5. **Buttons do not need extra padding for Chinese.** Measured on apple.com.cn: `11px 21px`,
   17px label, 44px tall, radius 980px — same box for Chinese and Latin labels. (An earlier
   draft of this skill widened it to 12×24; the live site does not.)

Also: Apple CN's own headline style is weight 600, centred, with a full-width period —
which is exactly the optical-centering case handled by `punct-hang` / `.cjk-center-nudge`
in the parent skill.

## What you cannot copy

- **SF Pro / SF Pro SC font files** — proprietary, not redistributable. Do not download
  or self-host them. Use the system stack, PingFang, Source Han, or Inter.
- **Photography and product renders** — the layout is separable from the assets; do not
  clone Apple imagery for a commercial page.
- **Exact page copy** — the token system is MIT-documented, the words are not.

## Quick audit of an "Apple-style" page

- [ ] One accent colour, used for every interactive element and nothing else
- [ ] Headline weight 600, body 400, no 500 anywhere
- [ ] Body 17px with ≥1.7 leading for Chinese
- [ ] Section breaks by surface colour, not borders/shadows
- [ ] Zero shadows except under product imagery
- [ ] Pills only on actions; 8px radius on utility buttons; 18px on cards
- [ ] `scale(.95)` on press, 2px focus ring
- [ ] No gradients, no decorative borders, no rounded full-bleed tiles
- [ ] Global nav 44px black; sub-nav 52px frosted
- [ ] Chinese headings letter-spacing 0
