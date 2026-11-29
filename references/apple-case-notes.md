# Apple 中文官网排版拆解（案例笔记）

Source: 少数派 / SkyWT《中英文之间一定要加空格吗？从苹果官网看看排版设计》
https://sspai.com/post/115399 · https://mp.weixin.qq.com/s/Z46bRKv6Rc4hzwHkUAtNhg

What is worth stealing, and what is not reproducible.

## 1. 定制字体 SF Pro SC

Apple 简体中文站的字体栈：

```css
font-family: SF Pro SC, SF Pro Display, SF Pro Icons, PingFang SC,
             Helvetica Neue, Helvetica, Arial, sans-serif;
```

`SF Pro SC` 是 Apple 为 Web 定制、未公开分发的字体（iOS/macOS 都不内置）。它只含汉字
和部分标点，字型与 PingFang SC 相同但做了两处调整：

1. **汉字字型缩小**——单独设计的中西文字体直接混排时，汉字视觉上比西文大；缩小后两者
   光学尺寸一致。
2. **全角标点宽度压到字宽的 0.5–0.6 倍**——保证「在 Apple 购买 Mac，好处多多。」这类
   带标语的 slogan 不会在标点处裂开一道大缝。

有价值的结论：**排版问题可以下沉到字体层解决**。我们用不了 SF Pro SC，但可以做两件事：
选自带西文设计的 CJK 字体（Source Han / Noto CJK），或用 `halt` 复现标点变窄。

## 2. 断行控制（最值得抄的部分）

### 避免孤行

段末最后一个词用 `nowrap` span 包住，防止「放。」单独成行：

```html
…来抵消剩余的<span class="nowrap">碳排放。</span>
```

注意是「词 + 标点」一起包——只包词，标点仍可能被禁则推到下一行。

### 保护会被换行打断的词

教育页那段文案里，Apple 对「伙伴。」「教育。」「创造。」「每个人」「发挥」「自身潜能。」
分别加了 nowrap。原因不是随机的：那段文字是居中的，容器有 860 / 600 / 330 px 三档固定
宽度，作者逐档推演过换行位置，把每一档下会被切断的词都保护了。

> 可复用的方法：不要凭感觉加 nowrap。在 3 个断点下渲染，找出真正被切断的词，只包它们。

### 响应式换行

```html
<h2>想升级<span class="s-p">，</span><br class="small"><span class="nowrap">时机正正好<span class="l-p">。</span></span></h2>
```

`<br class="small">` 只在小屏生效：中大屏一行，小屏两行。断点写在 CSS，意图写在 HTML。

### 产品名用不换行空格

`iPhone 18 Pro Max` 在源码里是 `iPhone&nbsp;18&nbsp;Pro&nbsp;Max`（文章写作 ` `），
避免产品名被拆到两行。

## 3. 标题居中的视觉校正

中文全角标点主体在左下角，其余是空白。居中标题以标点结尾时，视觉重心偏左；字号越大
越明显。Apple 用了至少三种办法：

1. **行末标点包 `position: absolute` 的 span**（Apple Pay 页）——标点不占宽度。
2. **整个标题左侧加 0.5em padding**（隐私页）——整块右移，视觉居中。
3. **标点后加 `margin-right: -0.6rem` 的不可见 span**（iPhone Duo 页）。

本 skill 的 `.cjk-center-nudge`（方案 2）和 `.punct-hang`（方案 3 的 inline-block 版）
分别对应其中两种；实测 44 px 字号下两种都产生 +0.25 em 的位移，与文章结论一致。

## 4. 中西文空距

W3C《中文排版需求》6.3.3：汉字与西文字母、数字之间使用不多于 1/4 汉字宽的字距或空白；
西文在行首/行尾时无须加。

Apple 的做法是**人工在文案里加空格**（偶尔漏一两个，说明是人工的）。现在浏览器原生
`text-autospace: normal` 能自动加，但实测只有 1/8 em，比人工空格克制——两者可以叠加。

## 5. 文案本地化

iPhone 18 Pro 发售日恰逢 9 月 18 日，Apple 中国官网把「9 月 18 日发售」全部改成
「本月 18 日发售」，其他日期不动；据传经销商物料也做了同样处理。

这不是排版问题，但它是同一套「职业态度」的一部分：**先看内容会不会出事，再谈字距。**

## 不可直接复制的部分

- SF Pro SC 字体文件：未公开分发，不要找下载源，也不要嵌入。
- 逐档推演的 nowrap：依赖具体文案与容器宽度，必须针对自己的页面重跑。
- 0.5–0.6 倍标点：只有自制字体或 `halt` 能做到；`text-spacing-trim` 在 Chrome 里
  只合并相邻标点，不会把单个行末句号压窄（实测 176 px 不变）。
