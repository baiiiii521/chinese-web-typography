---
name: chinese-web-typography
description: "Fix Chinese web typography: spacing, breaks, punctuation."
version: 1.2.0
author: Barry Bai (baiiiii521), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [typography, cjk, chinese, css, design-review]
    related_skills: [frontend-design-pass, landing-page-design]
---

# Chinese Web Typography

Make Chinese pages read like Apple's: correct font stack, real gaps between Hanzi and Latin, punctuation that does not gape, line breaks that never orphan one character, and centered headlines that look centered. Ships a linter/fixer, a drop-in stylesheet, an optional Apple design-token layer, and the rules behind them. It does not translate copy and does not license fonts.

Source: https://github.com/baiiiii521/chinese-web-typography (MIT).

## When to Use

- A Chinese page "feels off" but nobody can name why
- Before shipping a Chinese landing page, docs site, WeChat article or deck
- Mixed 中文/English copy needs normalizing (spacing, punctuation, full-width marks)
- Design review: headings look off-center, body reads like a wall, product names split across lines
- Building or critiquing an "Apple-style" landing page — see the Apple-style layer below

Don't use for: pure Latin pages, font subsetting/licensing, translation quality, or WeChat editor inline-style quirks (separate pipeline).

## Diagnose in This Order

Highest visual payoff first. Fixing #5 before #1 wastes effort.

| # | Layer | Symptom | Lever |
|---|---|---|---|
| 1 | 字体 font | Latin looks bigger than Hanzi, or vice versa | Use a CJK family whose Latin is already scaled (Source Han/Noto CJK), or Apple's stack |
| 2 | 行高 rhythm | Text reads like a wall; lines collide | body 1.7–1.75; display heads 1.08–1.15; in-prose h3 1.3–1.4; measure 34–40 Hanzi |
| 3 | 中西间距 | `中文English` glued together | manual spaces in copy + `text-autospace: normal` as safety net |
| 4 | 标点 punctuation | Full-width marks leave big holes; half-width marks look foreign | `text-spacing-trim`, opt-in `halt` for slogans |
| 5 | 断行 breaking | One-character last line; “iPhone 18 Pro Max” split | `text-wrap: pretty`, `.cjk-nowrap`, responsive `<br>` |
| 6 | 视觉对齐 alignment | Centered heading reads left of center | `padding-inline-start: .5em` or a `punct-hang` span |

## Procedure

1. **Tag the language.** `<html lang="zh-CN">` (or `lang="zh-Hans"`). All CSS below keys off `:lang(zh)`. Completion: `document.documentElement.lang` starts with `zh`.
2. **Lint before touching CSS.** `terminal(command="python3 <skill>/scripts/audit_cjk.py <path> --level relaxed")`. Completion: you can state the issue count per rule.
3. **Fix the copy, not just the layout.** Re-run with `--fix` (safe fixes only: insert spaces, remove space before 全角标点, collapse repeated marks, half-width alphanumerics, `...`→`……`). It runs up to 3 passes because half-width→half-width conversion can expose new space boundaries. Completion: re-lint reports `0 issue(s)`.
4. **Apply the stylesheet.** Copy `templates/cjk-web-typography.css` in, adjust `--cjk-sans` to the project's font stack. Completion: `getComputedStyle(p).lineHeight` equals your ratio × font-size (computed as px), and `textAutospace` is `normal`.
5. **Guard the line breaks.** Wrap product names (`iPhone 18 Pro Max`) in `.cjk-nowrap`; use `<br class="only-sm">` for intentional responsive breaks; add `text-wrap: balance` to headings. Completion: no single-character last line at 375/768/1440 px.
6. **Correct optical centering** for any centered heading ending in `。，、；：`. Use `.cjk-center-nudge` (single line) or a `<span class="punct-hang">。</span>` (wraps safely). Completion: measured advance center sits ~0.25em right of the box center (that offset is correct — the empty half of the punctuation is now outside the visual mass).
7. **Verify in a real browser**, not by reading CSS. Screenshot at 375/768/1440 and check with `vision_analyze`.

## Apple-Style Layer (optional)

When the brief is "make it feel like apple.com", do not improvise from screenshots.
`templates/apple-style.css` encodes Apple's documented web tokens, and
`references/apple-design-system.md` holds the tables plus the five adjustments Chinese
text needs.

Copy the parts that are structural, not the parts that are proprietary:

| Copy | Do not copy |
|---|---|
| One accent family: links `#0066cc`, button fills `#0071e3` | SF Pro / SF Pro SC font files (not redistributable) |
| Headline 600, body 400, weight 500 absent | Apple photography or product renders |
| 17px body, 1.7+ leading in Chinese | Exact page copy |
| Section rhythm by surface colour, full-bleed, radius 0 | The negative tracking — set `letter-spacing: 0` for Hanzi |
| One shadow, only under product imagery | Gradients; borders on full-bleed sections (hairlines on utility cards are Apple's own pattern) |

Two things a literal port gets wrong in Chinese: `-0.374px` tracking on Hanzi (set `0`),
and 1.47 body leading for paragraphs (use 1.7+). Everything else matches the live site —
Apple CN ships 48px/52px = **1.083** for Chinese tile heads and **11×21** pill padding,
both verified against apple.com.cn on 2026-11-29.

### Motion & materials

`templates/apple-motion.js` implements the gesture maths from
[`emilkowalski/skills`](https://github.com/emilkowalski/skills/tree/main/skills/apple-design)
(MIT, ★61k) — Apple's WWDC *Designing Fluid Interfaces* translated to the web:
momentum projection, springs in Apple's damping/response vocabulary, rubber-banding, and
1:1 pointer drag with velocity handoff. `references/apple-motion.md` holds the rules;
`templates/apple-sheet-demo.html` is a working sheet.

Rules that survive on a static page: translucent chrome with content scrolling under it,
`prefers-reduced-motion` **and** `prefers-reduced-transparency` and `prefers-contrast`,
press feedback on pointer-down, size-aware tracking. Rules that need a gesture: springs,
projection, rubber-band, interruptibility. Do not bolt a drag onto a marketing page to
"add Apple feel" — it reads as a demo, not a product.

Then run the checklist at the end of `references/apple-design-system.md` — one accent,
no UI shadows, pills only on actions, `scale(.95)` on press.

## Quick Reference

```bash
python3 scripts/audit_cjk.py page.html              # report only
python3 scripts/audit_cjk.py src/ --level strict    # also CJK<->digits
python3 scripts/audit_cjk.py src/ --fix             # safe rewrite, up to 3 passes
python3 scripts/audit_cjk.py src/ --json --no-fail  # CI mode
```

Rules reported, one line each:

- `space` — 中英之间缺少空格
- `punct` — 中文里的半角标点
- `space-punct` — 全角标点前的空格
- `repeat` — 重复标点
- `width` — 全角字母数字
- `ellipsis` — `...` 应为 `……`

Suppress intentional examples with `<!-- cjk-lint-disable -->` … `<!-- cjk-lint-enable -->`, or `cjk-lint-disable-line` in a comment on the same line.

`--level strict` adds CJK↔digit spacing but treats a numeral + unit/measure as one inseparable token (`2026年`, `5000元`, `7x24小时`, `第3代`, `11月29日`): both sides are left alone so the fixer never emits a half-spaced `在 2026年`. Apple writes `2026 年`; if you want that, edit the copy by hand. The exceptions are why strict is not the default.

## Copy Rules That Carry Most of the Quality

<!-- cjk-lint-disable — the right-hand column is wrong on purpose -->
| Rule | Correct | Wrong |
|---|---|---|
| 中英文之间加空格 | 在 iPhone 上 | 在iPhone上 |
| 中文与数字之间 | 售价 5000 元 | 售价5000元 |
| 数字与单位之间 | 10 Gbps | 10Gbps |
| 全角标点前后不加空格 | iPhone，好开心！ | iPhone ，好开心 |
| 不重复标点 | 真的吗？ | 真的吗？？ |
| 中文用全角标点 | 中文（English） | 中文(English) |
| 专有名词大小写 | GitHub、iOS | github、IOS |
<!-- cjk-lint-enable -->

The 数字/单位 rows are **not** enforced by `audit_cjk.py` at its default level: that is exactly where a linter produces the most false positives. Fix them by hand, or opt into `--level strict` (which still leaves `2026年`-style tokens alone).

Exceptions that must NOT be spaced: percentages and degrees (`15%`, `90°`), lexicalised compounds (`A股`, `T恤`, `U盘`, `X光`, `卡拉OK`), and official product forms (`豆瓣FM`). Extend the list with `--allow 微信App`.

## Pitfalls (Measured, Not Guessed)

1. **`text-autospace` is not a substitute for manual spaces.** Chrome 142 inserts 1/8 em per boundary (measured: 384.77 → 394.77 px for two boundaries at 40 px). Apple's airy look comes from real U+0020 spaces (~1/4 em). Keep spaces in headline copy; let autospace rescue UGC and CMS content.
2. **`normal` is safe with existing spaces** (`insert` only fills gaps). Never set `replace` on copy that already has spaces — it will rewrite them to the autospace width.
3. **`text-spacing-trim` does less than the spec suggests.** Chrome 142 collapsed an adjacent pair `，。` from 80 px to 60 px, but left a lone trailing `。` and `「中文」` untouched (176 px either way). Do not rely on it for optical centering.
4. **`font-feature-settings: "halt" 1` halves every punctuation mark in the run** (80 px → 40 px for `，。`) — that is Apple's narrow-punctuation effect, but with it you need only `padding-inline-start: .25em`, not `.5em`. Use it for slogans, never for body text full of quotes and brackets.
5. **`hanging-punctuation` is Safari-only.** Chrome reports `CSS.supports('hanging-punctuation','allow-end') === false`. Treat it as a bonus, not a fix.
6. **Never run pangu.js on Markdown or HTML source.** It spaces inside code, URLs and attributes. Space at render time on text nodes, or fix the copy in the repository.
7. **`letter-spacing` on Hanzi breaks the em grid.** Keep it at `0`; if a headline feels tight use 0.02em at most.
8. **A `.punct-hang` span only fixes the line that ends with it.** That is fine — CJK kinsoku keeps the mark attached to its preceding character — but do not put it mid-sentence.
9. **`text-align: justify` plus long Latin tokens creates rivers.** Pair it with `overflow-wrap: break-word`, or use `.cjk-prose--ragged`.
10. **Inline tags hide the boundary.** `<p>在<strong>iPhone</strong>上</p>` is not flagged: the tag is masked, so 在 and iPhone are no longer adjacent. Changing the markup or the copy is the fix; do not add a runtime spacer to compensate.
11. **Non-UTF-8 files are skipped, never rewritten.** `--fix` on a GBK file prints a warning and leaves the bytes untouched — decoding with `errors="replace"` would bake U+FFFD into the file.

## Verification

- `python3 scripts/audit_cjk.py <path> --json` returns 0 issues.
- In the browser console: `getComputedStyle(document.body).textAutospace` → `normal`; `CSS.supports('text-spacing-trim','space-first')` → log the result, do not assume.
- Optical centering: a Range over the heading should have its center ~0.25em (advance box) right of the container center after the nudge; visually the ink must look centered.
- Screenshot 375 / 768 / 1440 and inspect with `vision_analyze` — 1/8 em spacing is invisible at thumbnail size, so zoom into the crop you care about.

## Files

- `scripts/audit_cjk.py` — linter/fixer (stdlib only, masks `<script>/<style>/<pre>/<code>` and Markdown fences).
- `scripts/test_audit_cjk.py` — regression suite, `python3 scripts/test_audit_cjk.py` (21 cases).
- `templates/cjk-web-typography.css` — drop-in baseline, commented per layer.
- `templates/demo.html` — visual probe for the centering and spacing fixes.
- `templates/apple-style.css` — Apple web token layer (colour, type ramp, nav, tiles, pill CTAs, cards, footer) with `:lang(zh)` overrides.
- `templates/apple-landing.html` — reference landing page built on it; verified at 1440 and 390 px.
- `templates/apple-motion.js` — momentum projection, springs (damping/response), rubber-band, 1:1 drag with velocity handoff. Zero deps.
- `templates/apple-sheet-demo.html` — working draggable sheet (drag, flick-to-dismiss, re-open, scale-back).
- `references/apple-motion.md` — materials, size-aware type, gesture physics, reduced-motion rules.
- `scripts/test_motion.mjs` — 5 maths assertions, `node scripts/test_motion.mjs`.
- `references/apple-design-system.md` — token tables, the five Chinese adjustments, what not to copy, audit checklist.
- `references/apple-DESIGN-source.md` — the full Apple DESIGN.md this condenses (MIT, verbatim, for exact component specs).
- `references/css-recipes.md` — every pattern with markup and expected numbers.
- `references/copy-rules.md` — the full 文案 rules, exceptions, and 禁则/孤行 handling.
- `references/apple-case-notes.md` — what Apple actually does, from the 少数派 teardown.
- `references/tools.md` — pangu.js vs AutoCorrect vs Han.css, and browser support.
