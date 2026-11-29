# Chinese Web Typography

**一套把中文网页排版做到 Apple 中文官网水准的工具链** — 排版检查器、CSS 基线、Apple 设计 token 层，以及可用的动效物理。以 [Hermes Agent](https://hermes-agent.nousresearch.com/docs) Skill 形式分发，也可以脱离 Hermes 单独使用。

[![CI](https://github.com/baiiiii521/chinese-web-typography/actions/workflows/ci.yml/badge.svg)](https://github.com/baiiiii521/chinese-web-typography/actions/workflows/ci.yml)
![version](https://img.shields.io/badge/version-1.2.0-0071e3)
![license](https://img.shields.io/badge/license-MIT-1d1d1f)
![tests](https://img.shields.io/badge/tests-27%20passing-34c759)
![verified](https://img.shields.io/badge/verified-Chrome%20142%20%C2%B7%20apple.com.cn-1d1d1f)

![Apple 风格中文落地页](preview.png)

---

## 目录

- [解决什么问题](#解决什么问题)
- [特性](#特性)
- [安装](#安装)
- [快速开始](#快速开始)
- [排版检查器](#排版检查器-audit_cjkpy)
- [CSS 基线](#css-基线-cjk-web-typographycss)
- [Apple 设计层](#apple-设计层)
- [动效层](#动效层-apple-motionjs)
- [文件结构](#文件结构)
- [实测数据](#实测数据)
- [浏览器兼容](#浏览器兼容)
- [常见问题](#常见问题)
- [English](#english)
- [许可证与致谢](#许可证与致谢)

---

## 解决什么问题

中文页面"说不上哪里丑"，几乎总是六层里某一层没做。按视觉收益排序，从高到低修：

| # | 层 | 症状 | 处理 |
|---|---|---|---|
| 1 | 字体 | 西文比汉字看起来大／小 | 用自带西文设计的 CJK 字族（Source Han / Noto CJK），或 Apple 字体栈 |
| 2 | 行高节奏 | 文字挤成一堵墙 | 正文 1.7–1.75，展示标题 1.08–1.15，正文内小标题 1.3–1.4，行长 34–40 字 |
| 3 | 中西间距 | `中文English` 粘在一起 | 文案里加空格 + `text-autospace` 兜底 |
| 4 | 标点 | 全角标点漏大缝，半角标点像外文 | `text-spacing-trim`；slogan 可用 `halt` |
| 5 | 断行 | 末行只剩一个字；产品名被拆开 | `text-wrap: pretty`、`.cjk-nowrap`、响应式 `<br>` |
| 6 | 视觉对齐 | 居中标题看着偏左 | `padding-inline-start: .5em` 或 `punct-hang` span |

这六层之上还有一层次要但高频的问题：**动效**。做得对，界面"活"；做得错，页面像 PPT。所以本仓库额外提供 Apple 的手势物理实现。

---

## 特性

- **零依赖检查器**：纯 Python 标准库，能识别 HTML 标签、`<script>`、`<pre>`、Markdown 代码块，不会把代码里的英文当成排版错误。
- **安全自动修复**：只做复制层的可逆修改，幂等，最多迭代 3 轮收敛。
- **可解释的规则**：每条规则都有实测依据，不靠"我觉得"。
- **CSS 基线可直接拖进项目**：字体、行高、自动间距、断行保护、视觉居中，一个文件。
- **Apple token 层**：颜色、字阶、间距、圆角、阴影、组件；关键数值对齐 apple.com.cn 现场实测，其余沿用上游 DESIGN.md 分析。
- **动效物理**：动量投影、Apple 参数弹簧、橡皮筋边界、1:1 拖动，约 150 行、无依赖。
- **可验证**：27 条自动化测试 + CI，所有关键数字都有测量记录。

---

## 安装

### 作为 Hermes Skill（推荐）

```bash
git clone https://github.com/baiiiii521/chinese-web-typography.git \
  ~/.hermes/skills/design/chinese-web-typography
```

Hermes 下一次会话会自动索引，`skill_view(name='chinese-web-typography')` 即可加载。也可以只拷贝目录到 `~/.hermes/skills/design/`，效果相同。

### 作为普通前端工具

不需要安装任何依赖：

```bash
git clone https://github.com/baiiiii521/chinese-web-typography.git
cd chinese-web-typography

# 检查器（Python 3.9+，无第三方依赖）
python3 scripts/audit_cjk.py path/to/page.html
```

```html
<!-- CSS 直接引用 -->
<link rel="stylesheet" href="templates/cjk-web-typography.css">
```

---

## 快速开始

**60 秒跑通全流程：**

```bash
# 1. 体检
python3 scripts/audit_cjk.py index.html

# 2. 自动修（幂等，可重复执行）
python3 scripts/audit_cjk.py index.html --fix

# 3. 复查，必须为 0
python3 scripts/audit_cjk.py index.html
```

输出示例：

```text
index.html
  12:8   space       中英文之间缺少空格              …这是一个iPhone手机，售价5…
  12:21  punct       中文语境应使用全角「，」         …5000元,而且很A股。…
  15:3   width       全角字母/数字应改为半角          …全角字母ＡＢＣ和数字１２３。…

1 file(s), 3 issue(s): space 1, punct 1, width 1
```

接入页面：

```html
<!doctype html>
<html lang="zh-CN">   <!-- 必须：所有 CSS 都挂在 :lang(zh) 上 -->
<head>
  <link rel="stylesheet" href="cjk-web-typography.css">
  <link rel="stylesheet" href="apple-style.css">     <!-- 需要 Apple 风格时再加 -->
</head>
<body class="ap-page">
  <h1 class="ap-display">轻一点，快一点<span class="punct-hang">。</span></h1>
</body>
</html>
```

---

## 排版检查器 `audit_cjk.py`

### 规则

| 规则 | 含义 | 可自动修复 |
|---|---|---|
| `space` | 中文与英文之间缺少空格 | 是 |
| `punct` | 中文语境里的半角标点（`, ; : ! ? ( )`） | 是 |
| `space-punct` | 全角标点前多了空格 | 是 |
| `repeat` | 重复标点（`！！`、`。。`） | 是 |
| `width` | 全角字母／数字（`ＡＢＣ１２３`） | 是 |
| `ellipsis` | 中文里的 `...` 应为 `……` | 是 |

**自动跳过**：`<script>`、`<style>`、`<pre>`、`<code>`、`<textarea>`、`<kbd>`、`<samp>`，Markdown 的代码围栏、行内代码、链接 URL 与 frontmatter。**英文主导的句子不套用中文标点规则**（`The term 中文排版 (Chinese typography)` 不会被改）。

### 命令参考

```text
用法: audit_cjk.py 目标 [...] [选项]

目标            文件或目录（目录递归，跳过 .git/node_modules/dist/build）
--fix           写回安全修复（默认只报告）
--json          机器可读输出，适合 CI
--level         relaxed（默认，只查中英）| strict（额外查中文与数字）
--include       参与检查的扩展名，默认 .html,.htm,.md,.markdown,.mdx,.txt,.vue,.svelte
--exclude       正则排除路径，可重复
--allow         追加"不可拆分"的词，例如 --allow 微信App
--no-fail       即使有问题也返回 0
```

退出码：`0` 干净 · `1` 发现问题（含 `--fix` 跑完仍有残留，避免"假通过"）· `2` 参数或路径错误。

非 UTF-8 文件（GBK 等）会被**跳过并警告**，不会写回——用 `errors="replace"` 解码再保存会把 `�` 永久写进文件。

### 数字规则为什么默认不查

`--level strict` 才检查中文与数字之间的空格，而且把「数字 + 量词」当作**不可分割的整体**：

```text
在2026年，售价5000元，等7x24小时    → 保持不动（不会改成"在 2026年"这种半截效果）
版本18发布                          → 版本 18 发布
```

Apple 的写法是 `2026 年`、`5000 元`；本工具刻意不强制，因为简体中文网页里绝大多数是 `2026年`。要 Apple 那种效果就在文案里人工加——这比让工具输出半对半错更可控。

### 忽略误报

```html
<!-- cjk-lint-disable -->
<p>在iPhone上不加空格（这是反面教材）</p>
<!-- cjk-lint-enable -->
```

或单行：

```html
<p>在iPhone上 <!-- cjk-lint-disable-line --></p>
```

### CI 集成

```yaml
- name: Chinese typography
  run: python3 scripts/audit_cjk.py src/
```

有问题时返回非 0，流水线直接失败。仓库自带的 [`.github/workflows/ci.yml`](.github/workflows/ci.yml) 就是这么用的。

---

## CSS 基线 `cjk-web-typography.css`

一个文件，按层注释，可直接使用：

| 类／选择器 | 作用 |
|---|---|
| `:lang(zh)` | 字体栈、1.75 行高、`text-autospace: normal`、`line-break: strict` |
| `.cjk-prose` | 正文容器：36em 行长、`text-wrap: pretty`、可选两端对齐 |
| `.cjk-prose--ragged` | 改为左对齐（Web 阅读更稳） |
| `.cjk-nowrap` | 保护不可拆分的词（产品名、末尾词+标点） |
| `br.only-sm` / `br.only-lg` | 响应式换行：意图写在 HTML，断点写在 CSS |
| `.cjk-center-nudge` | 单行居中标题的视觉补偿（左内边距 .5em） |
| `.punct-hang` | 多行安全的方案：让行末标点不再占宽度 |
| `.cjk-halt-punct` | 用 OpenType `halt` 把标点压到半宽（仅 slogan） |
| `.cjk-nums` | 表格数字等宽（`tabular-nums`） |

```html
<h2 class="cjk-center-nudge">支付，由 Apple 支招。</h2>

<!-- 或者，换行也安全 -->
<h2 class="cjk-center">支付，由 Apple 支招<span class="punct-hang">。</span></h2>
```

---

## Apple 设计层

`templates/apple-style.css` 把 apple.com.cn 的设计语言做成 token + 组件，中文修正写在 `:lang(zh)` 下。所有数值于 **2026-11-29 现场实测**：

| Token | 实测值 | 用途 |
|---|---|---|
| 强调色（填充） | `#0071e3` | 主按钮背景 |
| 强调色（链接） | `#0066cc` | 文字链接、描边按钮文字 |
| 深色区链接 | `#2997ff` | 深底上的链接 |
| 正文墨色 | `#1d1d1f` | 浅底文字 |
| 羊皮纸底 | `#f5f5f7` | Hero 与页脚 |
| 深色 tile | `#272729` | 深色区块 |
| 标题 | 48px / 600 / 52px（1.083） | 产品 tile 大标题 |
| 副标题 | 19px / 400 / 26px（1.37） | 卖点一句话 |
| 按钮 | 17px / 400 / 11×21 / 44px 高 / 980px 圆角 | 胶囊 CTA |
| 导航 | 48px，`rgba(251,251,253,.8)` + `blur(20px)` | 全局导航 |

来源：以上为 apple.com.cn 2026-11-29 现场实测。深色 tile 色值（`#272729` 等）与部分圆角沿用上游 [DESIGN.md](references/apple-DESIGN-source.md) 的分析，未逐项实测；表格里不带引号的值都可复现。

**中文必须改的五处**（模板已处理）：

1. 负字距归零 — `-0.374px` 会把汉字挤进彼此的格子
2. 标题行高保持 1.08 — 实测 Apple 中文站就是 48/52，不要擅自放宽到 1.16
3. 长正文用 1.7–1.75 — Apple 的 1.47 是给单行营销文案的
4. 按钮不加宽 — 中文和西文用同一个 11×21 盒子
5. 字重梯度只有 300/400/600/700 — 没有 500

**不能复制的部分**：SF Pro / SF Pro SC 字体文件（不可再分发）、Apple 的产品摄影与渲染图、页面文案。非 Apple 平台可用 [Inter](https://github.com/rsms/inter)（OFL）替代。

组件一览：`.ap-nav`、`.ap-subnav`、`.ap-tile`（hero / parchment / dark）、`.ap-display`、`.ap-lead`、`.ap-btn`（默认 / `--ghost` / `--utility`）、`.ap-grid`、`.ap-card`、`.ap-footer`、`.ap-wrap`。

---

## 动效层 `apple-motion.js`

实现 Apple WWDC《Designing Fluid Interfaces》翻译到 Web 的那套数学。规则整理在 [`references/apple-motion.md`](references/apple-motion.md)，可直接运行的示例是 [`templates/apple-sheet-demo.html`](templates/apple-sheet-demo.html)。

![可拖拽抽屉](preview-sheet.png)

```js
import { spring, trackDrag, rubberband, project } from './apple-motion.js';

const sheet = document.querySelector('.sheet');
const H = () => sheet.getBoundingClientRect().height;
let y = 0;
let grabY = 0;

const paint = (v) => { y = v; sheet.style.transform = `translateY(${v}px)`; };

trackDrag(sheet, {
  axis: 'y',
  onMove(delta) {
    const raw = grabY + delta;
    // 下拖 = 关闭方向，必须 1:1 跟手；上拖越过顶边才需要阻尼
    paint(raw < 0 ? -rubberband(-raw, H()) : raw);
  },
  onEnd({ velocity }) {
    // 用投影落点决定去留，而不是松手位置
    const dismiss = y + project(velocity) > H() * 0.5;
    spring({
      from: y, to: dismiss ? H() : 0, velocity,
      response: 0.32, dampingRatio: dismiss ? 1 : 0.8,
      onUpdate: paint,
    });
  },
});

// 打断动画时以当前值为基准，避免跳回顶部
sheet.addEventListener('pointerdown', () => { grabY = y; }, { passive: true });
```

### API

| 导出 | 签名 | 说明 |
|---|---|---|
| `project` | `(velocity, deceleration = 0.998) → px` | 动量投影：轻扔之后会停在哪 |
| `rubberband` | `(overshoot, dimension, constant = 0.55) → px` | 边界渐进阻尼，越拖越沉 |
| `spring` | `({ from, to, velocity, response, dampingRatio, onUpdate, onRest }) → { setTarget, stop, value }` | 可打断、带初速度的弹簧 |
| `trackDrag` | `(el, { axis, onMove, onEnd, canStart }) → cleanup` | 指针捕获 + 速度历史 + 抓取偏移 |

### 参数

| 交互 | dampingRatio | response |
|---|---|---|
| 移动／重排 | 1.0 | 0.4 |
| 旋转 | 0.8 | 0.4 |
| 抽屉／sheet | 0.8 | 0.3 |

- `1.0` = 临界阻尼，不过冲；`<1.0` 才回弹。
- **只有手势本身带有动量时才给回弹**。淡入的菜单不该弹，甩出去的卡片才该弹。
- 弹簧内部用 **1ms 定步长积分**，30Hz 和 120Hz 屏幕上阻尼比表现一致（用整帧步长会被数值阻尼吃掉，实测 0.8 的阻尼比会退化成不过冲）。

---

## 文件结构

```text
.
├── SKILL.md                        六层诊断、流程、9 条实测坑（Hermes 入口）
├── README.md
├── LICENSE
├── preview.png / preview-sheet.png
├── scripts/
│   ├── audit_cjk.py                检查/修复（纯标准库）
│   ├── test_audit_cjk.py           13 条排版规则测试
│   └── test_motion.mjs             5 条动效数学测试
├── templates/
│   ├── cjk-web-typography.css      中文排版基线
│   ├── apple-style.css             Apple token 层 + 组件
│   ├── apple-motion.js             动效数学（零依赖）
│   ├── apple-landing.html          Apple 风格中文落地页
│   ├── apple-sheet-demo.html       可拖拽抽屉
│   └── demo.html                   排版探针页
├── references/
│   ├── apple-design-system.md      token 表、中文修正、不可复制清单
│   ├── apple-DESIGN-source.md      上游 Apple DESIGN.md 原文（MIT）
│   ├── apple-motion.md             材质、手势物理、无障碍
│   ├── css-recipes.md              每个模式的代码与实测数字
│   ├── copy-rules.md               文案规则、例外、禁则与孤行
│   ├── apple-case-notes.md         少数派 Apple 排版拆解
│   └── tools.md                    pangu.js / AutoCorrect / Han.css 取舍
└── .github/workflows/ci.yml        自动跑两套测试 + 自检
```

---

## 实测数据

Chrome 142 / macOS 27 / PingFang SC，2026-11-29：

| 结论 | 证据 |
|---|---|
| `text-autospace` 每个边界只有 1/8 em | 40px 字号，两个边界 384.77 → 394.77px |
| `text-spacing-trim` 只合并相邻标点 | `，。` 80 → 60px；孤立行末 `。` 176px 不变 |
| `halt` 能把标点压到半宽 | `，。` 80 → 40px |
| `hanging-punctuation` 只有 Safari 支持 | Chrome `CSS.supports(...) → false` |
| 标题居中补偿把偏差从 13px 降到 2px | 截图逐像素测墨迹中心 |
| `text-wrap: pretty` 对中文孤字只是缓解 | 480px 宽下末行 2 字 → 3 字 |
| Apple CN 标题 48px / 52px = 1.083 | 现场量 apple.com.cn |
| 按钮 11×21、44px、填充 `#0071e3` | 同上 |
| 弹簧阻尼比 0.8 超调 1.41% | `node scripts/test_motion.mjs` |
| 0.3 阻尼比超调 36.36% | 同上（理论值 37.2%） |

```bash
python3 scripts/test_audit_cjk.py   # 21 passed
node scripts/test_motion.mjs        # 6 passed
```

---

## 浏览器兼容

| 特性 | 状态 | 说明 |
|---|---|---|
| `text-autospace` | Baseline 2025，主流全支持 | Chrome 每个边界 1/8 em |
| `text-spacing-trim` | 部分支持（Chrome / Safari） | Firefox 需开启；Chrome 只合并相邻标点 |
| `hanging-punctuation` | 仅 Safari | 当彩蛋用，不要依赖 |
| `text-wrap: balance / pretty` | Baseline 2024 | 标题用 balance，正文用 pretty |
| `corner-shape: squircle` | Chrome 139+ | 渐进增强，用 `@supports` 包裹 |
| `backdrop-filter` | 主流支持 | 需同时写 `-webkit-` 前缀 |

原则：**特性检测优先，不要嗅探 UA**。

```js
CSS.supports('text-autospace', 'normal');
CSS.supports('text-spacing-trim', 'space-first');
CSS.supports('hanging-punctuation', 'allow-end');
```

---

## 常见问题

**Q：`text-autospace` 能代替人工空格吗？**
不能。它每个边界只加 1/8 em，Apple 的人工空格约 1/4 em。标题文案保留空格，把 `text-autospace` 当兜底（动态内容、UGC、CMS）。

**Q：为什么中文标题加了 `letter-spacing: -0.02em` 就糊了？**
负字距是给拉丁字母设计的。汉字是满格方块，压缩会直接侵入字形。中文一律 `0`。

**Q：`text-spacing-trim` 能让行末句号变窄吗？**
Chrome 里不能。实测孤立行末 `。` 宽度不变（176px），它只合并相邻标点。要做窄标点用 `font-feature-settings: "halt" 1`，但那只适合 slogan。

**Q：能不能直接跑 pangu.js 处理我的 HTML？**
不要。它会给标签属性、代码、URL 里也插空格。要么渲染时对文本节点处理，要么在仓库里改文案。

**Q：中文正文到底 1.5 还是 1.75？**
短句营销文案 1.4–1.5 可以（Apple 用 1.37）；连续阅读的正文用 1.7–1.75。低于 1.5 的多行中文会明显发闷。

**Q：为什么 `<strong>iPhone</strong>` 这种没被检查出来？**
行内标签会被屏蔽成占位符，`在` 和 `iPhone` 不再相邻，边界检测不到。这是已知盲区：改文案或改结构，不要用运行时脚本补空格。

**Q：这个 skill 会改我的字体文件吗？**
不会，也不包含任何 Apple 字体。它只输出 CSS 与文本修改。

---

## English

A Hermes Agent skill for Chinese (CJK) web typography, distilled from Apple's Chinese site and the W3C `clreq` requirements.

- `scripts/audit_cjk.py` — dependency-free linter/fixer for CJK↔Latin spacing, half-width punctuation, full-width alphanumerics, repeated marks and ASCII ellipses. Masks code blocks, respects English-dominant sentences, supports `cjk-lint-disable` markers, exits non-zero for CI.
- `templates/cjk-web-typography.css` — drop-in baseline: font stack, rhythm, `text-autospace`, line-break guards, optical centering for headings that end in `。`.
- `templates/apple-style.css` — Apple's web tokens measured against apple.com.cn (one accent, 48/52 display, 17px body, 11×21 pill CTAs, 48px frosted nav) with the five adjustments Chinese text needs.
- `templates/apple-motion.js` — momentum projection, damping/response springs, rubber-banding, and 1:1 pointer drag with velocity handoff, from Apple's *Designing Fluid Interfaces* via `emilkowalski/skills`.

Install by cloning into `~/.hermes/skills/design/`, or use the scripts and CSS standalone. MIT.

---

## 许可证与致谢

代码与文档以 MIT 发布，见 [LICENSE](LICENSE)。

参考并致谢：

- [`VoltAgent/awesome-design-md`](https://github.com/VoltAgent/awesome-design-md)（MIT，★129k）— Apple DESIGN.md token 来源
- [`emilkowalski/skills`](https://github.com/emilkowalski/skills/tree/main/skills/apple-design)（MIT，★61k）— 动效物理、材质、尺寸感应字距、八条设计原则
- [中文文案排版指北](https://github.com/sparanoid/chinese-copywriting-guidelines)（CC BY 4.0）— 空格／标点／名词规则
- [W3C clreq 中文排版需求](https://www.w3.org/International/clreq/) — 禁则、挤压、孤行
- [少数派：从苹果官网看排版设计](https://sspai.com/post/115399) — 案例拆解
- [Inter](https://github.com/rsms/inter)（OFL）— 非 Apple 平台的 SF 替代

与 Apple Inc. 无关联。Apple、SF Pro、PingFang 是其各自权利人的商标或字体名称。
