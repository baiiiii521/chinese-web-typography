# Chinese Web Typography

![Apple 风格中文落地页预览](preview.png)

一个 Hermes Agent skill：把中文网页排版做到 Apple 中文官网那个水准——中英混排间距、标点宽度、断行与孤字、居中标题的视觉校正、以及一套来自 apple.com 的可用设计 token。

附带一个**零依赖的排版检查/修复工具**和一个**可直接落地的 CSS 基线**。

## 它解决什么

大部分中文页面"说不上哪里丑"，通常是六层里某一层没做：

| 层 | 症状 | 处理 |
|---|---|---|
| 字体 | 西文比汉字看起来大/小 | 用自带西文设计的 CJK 字族（Source Han / Noto CJK）或 Apple 字体栈 |
| 行高 | 文字挤成一堵墙 | 正文 1.7–1.8，标题 1.3–1.45，行长 34–40 字 |
| 中西间距 | `中文English` 粘在一起 | 文案里加空格 + `text-autospace` 兜底 |
| 标点 | 全角标点漏大缝，半角标点像外文 | `text-spacing-trim`，slogan 可用 `halt` |
| 断行 | 末行只剩一个字；产品名被拆开 | `text-wrap: pretty`、`.cjk-nowrap`、响应式 `<br>` |
| 视觉对齐 | 居中标题看着偏左 | `padding-inline-start: .5em` 或 `punct-hang` span |

## 安装

```bash
git clone https://github.com/baiiiii521/chinese-web-typography.git \
  ~/.hermes/skills/design/chinese-web-typography
```

或者只把目录拷进 `~/.hermes/skills/design/`，Hermes 下次会话会自动索引。

## 快速使用

```bash
# 体检（默认：中英空格、半角标点、全角字母数字、重复标点、省略号）
python3 scripts/audit_cjk.py page.html

# 连中文与数字的间距一起查（会跳过 2026年 / 5000元 / 7x24小时 这类整体）
python3 scripts/audit_cjk.py src/ --level strict

# 自动修（幂等，最多 3 轮，修完再查必为 0）
python3 scripts/audit_cjk.py src/ --fix

# CI：返回码 1 表示有问题
python3 scripts/audit_cjk.py src/ --json --no-fail
```

样式直接用：

```html
<link rel="stylesheet" href="cjk-web-typography.css">
<!-- 需要 Apple 风格时再加 -->
<link rel="stylesheet" href="apple-style.css">
```

要忽略故意写错的示例：

```html
<!-- cjk-lint-disable -->
在iPhone上不加空格（反面教材）
<!-- cjk-lint-enable -->
```

## 目录

```
SKILL.md                         六层诊断、流程、9 条实测坑
scripts/audit_cjk.py             检查/修复（纯标准库，自动跳过 <script>/<style>/<pre>/<code> 与 Markdown 代码块）
scripts/test_audit_cjk.py        13 条回归测试
templates/cjk-web-typography.css 中文排版基线（字体/行高/自动间距/断行/视觉居中）
templates/apple-style.css        Apple 网页 token 层 + 组件（含 :lang(zh) 修正）
templates/apple-motion.js        动效数学：动量投影、弹簧、橡皮筋、1:1 拖动（零依赖）
templates/apple-sheet-demo.html  可拖拽抽屉示例（下扔关闭、上扔回弹、背景缩放）
templates/apple-landing.html     Apple 风格中文落地页参考实现
templates/demo.html              排版探针页
references/apple-motion.md       材质、尺寸感应字距、手势物理、无障碍
references/apple-design-system.md Apple token 表、中文落地五处修正、不可复制清单
references/apple-DESIGN-source.md  Apple DESIGN.md 原文（MIT，逐字存档）
references/css-recipes.md        每个排版模式的代码与实测数字
references/copy-rules.md         中文文案排版规则、例外、禁则与孤行
references/apple-case-notes.md   少数派 Apple 排版拆解笔记
references/tools.md              pangu.js / AutoCorrect / Han.css / 浏览器兼容性
```

## 这些数字是实测的

Chrome 142 / PingFang SC / macOS：

| 结论 | 数据 |
|---|---|
| `text-autospace` 每个边界只有 1/8 em | 40px 字号，两边界 384.77 → 394.77px |
| `text-spacing-trim` 只合并相邻标点 | `，。` 80 → 60px；孤立行末 `。` 176px 不变 |
| `halt` 能把标点压到半宽 | `，。` 80 → 40px |
| `hanging-punctuation` 只有 Safari 支持 | Chrome `CSS.supports` → false |
| 标题居中补偿把偏差从 13px 降到 2px | 截图逐像素测墨迹中心 |
| `text-wrap: pretty` 对中文孤字只是缓解 | 480px 宽下末行 2 字 → 3 字 |
| Apple CN 标题 48px / 行高 52px = 1.083 | 现场量 apple.com.cn（2026-11-29） |
| 按钮 11×21、44px 高、填充 `#0071e3` | 同上；文字链接才是 `#0066cc` |
| 弹簧阻尼比 0.8 超调 1.41% | `node scripts/test_motion.mjs` |

回归测试：`python3 scripts/test_audit_cjk.py` → 13 passed；`node scripts/test_motion.mjs` → 5 passed。

## Apple 层的边界

`templates/apple-style.css` 复制的是**结构**：单一强调蓝 `#0066cc`、600 字重标题、17px/400 正文、胶囊 CTA、按底色切换的全宽 section、全站唯一的一层产品阴影。

**不包含也不应复制**：SF Pro / SF Pro SC 字体文件（不可再分发）、Apple 的产品摄影与渲染图、apple.com 的文案。非 Apple 平台可用 Inter（OFL）替代。

中文落地必须改五处：负字距归零、标题行高 1.07→1.16、正文 1.47→1.75、胶囊按钮内边距 11×22→12×24、字重梯度不含 500。模板已在 `:lang(zh)` 下处理好。

## 来源与许可

本仓库代码与文档以 MIT 发布（见 `LICENSE`）。

参考并致谢：

- [`VoltAgent/awesome-design-md`](https://github.com/VoltAgent/awesome-design-md)（MIT，★129k）— Apple DESIGN.md token 与规则来源
- [中文文案排版指北](https://github.com/sparanoid/chinese-copywriting-guidelines)（CC BY 4.0）— 空格/标点/名词规则
- [`emilkowalski/skills`](https://github.com/emilkowalski/skills/tree/main/skills/apple-design)（MIT，★61k）— 动效物理、材质、尺寸感应字距、八条设计原则
- [W3C clreq 中文排版需求](https://www.w3.org/International/clreq/)
- [少数派：从苹果官网看排版设计](https://sspai.com/post/115399) — 案例拆解
- `codedgar/Puppertino`、`sakofchit/system.css`、`rsms/inter` — 交叉参考

与 Apple Inc. 无关联。Apple、SF Pro、PingFang 是其各自权利人的商标或字体名称。
