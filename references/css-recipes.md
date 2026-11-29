# CSS Recipes — every pattern, with markup

All numbers measured in Chrome 142 on macOS 27 with PingFang SC, 2026-11.
Use them to sanity-check your own rendering, not as fixed truths across fonts.

## 1. Font stack

```css
:lang(zh) {
  font-family: "SF Pro SC", "SF Pro Display", "PingFang SC", "Hiragino Sans GB",
               "Source Han Sans SC", "Noto Sans CJK SC", "Microsoft YaHei",
               system-ui, -apple-system, sans-serif;
}
```

Why `SF Pro SC` first: Apple serves a non-public webfont that shrinks Hanzi and narrows
full-width punctuation so the two scripts sit at the same optical size. Without it,
`PingFang SC` + a Latin font makes Hanzi look ~5% larger. If you cannot ship a webfont,
prefer a family that ships both (Source Han Sans / Noto Sans CJK) over pairing two.

Serif equivalent: `"Songti SC", "Source Han Serif SC", "Noto Serif CJK SC", SimSun, serif`.

## 2. Rhythm

```css
:lang(zh) { line-height: 1.75; }
:lang(zh) h1, :lang(zh) h2, :lang(zh) h3 { line-height: 1.35; }
.cjk-prose { max-width: 36em; }   /* 34–40 Hanzi per line */
```

Hanzi are full squares: at 1.5 the columns nearly touch. 1.7–1.8 is the safe body band.
Never letter-space Hanzi (`letter-spacing: 0`); it breaks the em grid and makes text
look "typeset by a machine".

## 3. CJK↔Latin and CJK↔digit spacing

```css
:lang(zh) { text-autospace: normal; }
```

Measured: `在iPhone上…AVObject进行` gained 10 px over two boundaries at 40 px font
= 5 px/boundary = **1/8 em**. A manual space at 17 px is ~4.25 px (1/4 em), so native
autospace is deliberately subtler than Apple's hand-typed spaces.

`normal` = `ideograph-alpha ideograph-numeric` with `insert` semantics: it only fills
gaps that have no space. Safe to stack on copy that already has spaces. `replace` is not.

Fallback for old engines: do nothing at runtime. Ship copy with real spaces.
pangu.js at runtime is a last resort and must run on text nodes only.

```html
<!-- good: spaces live in the copy -->
<p>在 iPhone 上，数据存储围绕 AVObject 进行。</p>
```

## 4. Punctuation width

```css
:lang(zh) { text-spacing-trim: space-first; }
```

Measured effect in Chrome: adjacent `，。` 80 px → 60 px. A lone trailing `。` and a
`「中文」` pair were unchanged (176 px with and without). Treat it as a small win for
punctuation clusters, not as Apple's narrow punctuation.

Apple's actual effect (punctuation advance 0.5–0.6 em) is reproducible with the
OpenType `halt` feature on fonts that have it:

```css
.cjk-halt-punct { font-feature-settings: "halt" 1; }
```

Measured: `，。` 80 px → 40 px. It halves **every** mark in the run, including quotes
and brackets, so scope it to slogans and short headings, never body copy.

## 5. Line-break guards

```css
.cjk-nowrap { white-space: nowrap; }          /* protect a term */
.cjk-prose  { text-wrap: pretty; }            /* reduce short last lines */
:lang(zh) h1, :lang(zh) h2 { text-wrap: balance; }
```

`pretty` is a nudge, not a guarantee: at 480 px it turned a 2-character last line into
3 characters, and did nothing at 420/540 px. When a one-character orphan must die, edit
the copy or protect the tail:

```html
<p>…来抵消剩余的<span class="cjk-nowrap">碳排放。</span></p>
```

Wrap the tail word **plus its punctuation**, otherwise the mark can be pushed to its own
line by 禁则 (kinsoku) rules.

Responsive breaks — markup states intent, CSS owns the breakpoint:

```html
<h2>想升级<span class="s-p">，</span><br class="only-sm"><span class="cjk-nowrap">时机正正好。</span></h2>
```
```css
br.only-sm { display: none; }
@media (max-width: 734px) { br.only-sm { display: inline; } }
```

## 6. Optical centering for headings ending in 。，、；：

A full-width `。` advances 1 em but inks only its left half. Centering the advance box
puts the ink 0.25 em left of true center — obvious at 40 px and above, invisible at 17 px.

**Option A — nudge (single-line headings).**

```css
.cjk-center-nudge { text-align: center; padding-inline-start: .5em; text-wrap: balance; }
```

Measured: at 44 px the advance-box center moved +10.99 px = 0.25 em, which is exactly the
missing half of the punctuation. Do not "fix" it back to 0.

**Option B — hanging span (wraps safely).**

```html
<h2 class="cjk-center">支付，由 Apple 支招<span class="punct-hang">。</span></h2>
```
```css
.cjk-center { text-align: center; text-wrap: balance; }
.punct-hang { display: inline-block; margin-right: -.5em; }
```

An inline-block's negative margin does reduce its advance (plain inline margins do not).
Measured shift: +10.99 px at 44 px — same as option A, but works per line.

**Option C — zero-width shim** when JavaScript appends the punctuation:

```css
.cjk-center-shim { display: inline-block; width: 0; margin-right: -.5em; }
```

With `halt` applied, halve the compensation (`.25em` padding, `-.25em` margin).

## 7. Hanging punctuation (Safari bonus)

```css
.cjk-prose p { hanging-punctuation: allow-end; }
```

Chrome reports `CSS.supports('hanging-punctuation','allow-end') === false`. It hangs
marks outside the line box in Safari; it does not re-center a heading. Never a dependency.

## 8. Justification

```css
.cjk-prose p {
  text-align: justify;
  text-justify: inter-ideograph;   /* legacy alias, harmless */
  overflow-wrap: break-word;
}
```

CJK justification adjusts inter-character space, so it does not create Latin-style word
gaps — but a long URL or product name still blows it up. Use `.cjk-prose--ragged`
(`text-align: start`) for web UI; reserve justify for long-form reading views.

## 9. Numbers in tables

```css
.cjk-nums { font-variant-numeric: tabular-nums; }
```

Hanzi are monospaced by nature; proportional digits next to them read as noise. Tabular
figures also make columns align without `text-align: right` hacks.
