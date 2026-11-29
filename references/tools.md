# Tools & Browser Support

## Which tool when

| Need | Use | Why |
|---|---|---|
| Lint/fix a repo, CI gate | this skill's `scripts/audit_cjk.py` | stdlib, no install, masks code blocks |
| Fix prose in 28+ file types with AST awareness | [AutoCorrect](https://github.com/huacnlee/autocorrect) | Rust, `--lint`/`--fix`, `.autocorrectrc`, VS Code/Zed/CI |
| Space a live page or UGC at render time | [pangu.js](https://github.com/vinta/pangu.js) | `spaceText`/`spaceNode`/`autoSpacePage` |
| Full CJK typesetting framework (ruby, 直排, 着重号) | [Han.css](https://github.com/ethantw/Han) | Sass + JS, heavyweight, opinionated |
| Authoritative rules | [W3C clreq](https://www.w3.org/International/clreq/) | 中文排版需求, cite it in reviews |
| Gesture physics, materials, size-aware type | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/main/skills/apple-design) (MIT, ★61k) | WWDC fluid-interface rules, condensed in `references/apple-motion.md` |

### AutoCorrect (recommended for content repos)

```bash
brew install autocorrect

autocorrect --lint src/              # report
cat .autocorrectrc                   # tune rules
```

Key rules in `.autocorrectrc`: `space-word`, `space-punctuation`, `space-bracket`,
`fullwidth`, `no-space-fullwidth`, `halfwidth-word`, `halfwidth-punctuation`,
`spellcheck`. Use `textRules` for per-phrase overrides, `.autocorrectignore` for paths,
and `autocorrect-disable` comments for generated copy. It understands Markdown/HTML/JS
strings and comments, so it will not touch code — but always review `--fix` output.

Caveat: it applies a house style (spaces before `元`, full-width punctuation). If the
project deviates, encode that in `.autocorrectrc` rather than fighting it per file.

### pangu.js

```bash
npm install pangu --save-exact
```

```js
import pangu from 'pangu/browser';
const text = pangu.spaceText('當你凝視著bug，bug也凝視著你');
// '當你凝視著 bug，bug 也凝視著你'
pangu.spaceNode(document.getElementById('main'));
pangu.autoSpacePage();   // MutationObserver for dynamic content
```

- Do **not** run it on Markdown or HTML **source** — it spaces inside code, URLs and
  attributes. Run it on rendered text nodes, or fix the stored copy instead.
- It inserts a real U+0020 (≈1/4 em), heavier than `text-autospace` (1/8 em). If you
  enable both, do not be surprised by double airiness on boundaries pangu already fixed
  — pangu runs on text, autospace only fills gaps, so they do not stack on the same gap.
- The Chrome extension now has an on-device "AI spacing" mode for ambiguous `+`/`-`
  cases (`18+`, `-273.15`); the library API is still regex-based.

### Han.css

```bash
npm install han-css
```

Provides 标点挤压 (punctuation compression)、中西文混排间距、禁则、注音/ruby、着重号、直排。 It is a full framework from 2016-era tooling and expects semantic classes plus an
optional JS pass. Reach for it only if you need ruby or vertical writing; for a normal
marketing site the CSS in this skill is lighter and has no runtime cost.

## Browser support (verified 2026-11, Chrome 142 / Safari 26 / Firefox 145)

| Feature | Status | Notes |
|---|---|---|
| `text-autospace` | Baseline 2025 (all major) | 1/8 em per boundary in Chrome |
| `text-spacing-trim` | Limited (Chrome, Safari) | Firefox behind flag; only collapses adjacent marks in Chrome |
| `text-autospace-size` | Not supported in Chrome 142 | `CSS.supports` → false |
| `hanging-punctuation` | Safari only | Chrome → false |
| `text-wrap: balance` | Baseline (2024) | ≤6 lines Chromium, ≤10 Firefox |
| `text-wrap: pretty` | Baseline (2024) | mild effect on CJK orphans |
| `font-feature-settings: "halt"` | Font-dependent | PingFang SC verified: halves punctuation advance |

Always feature-detect instead of UA-sniffing:

```js
CSS.supports('text-autospace', 'normal')
CSS.supports('text-spacing-trim', 'space-first')
CSS.supports('hanging-punctuation', 'allow-end')
```

## References worth reading

- W3C clreq — https://www.w3.org/International/clreq/ (6.3.3 中西混排, 6.1 禁则, 孤行)
- 中文文案排版指北 — https://github.com/sparanoid/chinese-copywriting-guidelines
- 少数派 Apple 排版拆解 — https://sspai.com/post/115399
- MDN `text-autospace` — https://developer.mozilla.org/en-US/docs/Web/CSS/text-autospace
- MDN `text-spacing-trim` — https://developer.mozilla.org/en-US/docs/Web/CSS/text-spacing-trim
