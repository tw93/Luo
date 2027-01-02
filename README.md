<p align="center">
  <img src="assets/images/logo.svg" width="108" height="108" alt="Moonlight Kai 明月小楷">
</p>
<h1 align="center">Moonlight Kai 明月小楷</h1>
<p align="center">收住手写楷书的弯软，保留温和起收与清晰骨节，兼顾屏幕阅读与纸面打印。</p>
<p align="center">
  <a href="https://moonlightfont.com"><img src="https://img.shields.io/badge/site-moonlightfont.com-1B365D?style=flat-square" alt="Website"></a>
  <a href="OFL.txt"><img src="https://img.shields.io/badge/license-SIL%20OFL%201.1-1B365D?style=flat-square" alt="License"></a>
  <a href="https://moonlightfont.com/proof/gb2312.html"><img src="https://img.shields.io/badge/GB2312-6763%2F6763-6b6a64?style=flat-square" alt="GB2312 coverage"></a>
</p>

<p align="center">
  <img src="assets/images/specimen.png" alt="Moonlight Kai 明月小楷网页样张截图">
</p>

## 这套字

**Moonlight Kai（明月小楷）** 是 **Moonlight Font（明月字库）** 的首款开源中文阅读与排版字体。它不做古籍碑帖复刻，也不靠手写连笔制造装饰感，而是拉直手写文楷的松软弧度，保留横轻竖重、温和起收与清晰转折骨节，让长文屏幕阅读和 300 / 600 dpi 纸面打印都保持安静整齐的灰度。

- **字集覆盖**：完整覆盖 GB2312 共 6,763 个汉字及常用中文标点，内置连续标点挤压（GPOS `kern`）与全尺寸灰度平滑（`gasp`）。
- **双语安装名**：中文系统与软件显示 **明月小楷**，英文系统、Figma 与 CSS 调用 **`Moonlight Kai`**（PostScript 名 `MoonlightKai-Regular`）。
- **按需分发**：主字体保持纯粹 CJK-only，内置 65 片词频分级 `unicode-range` WOFF2 网页分片与静态站点子集打包器。

## 预览与样张

- 官方网站：[moonlightfont.com](https://moonlightfont.com)
- A4 打印样张：[proof/a4.html](https://moonlightfont.com/proof/a4.html)
- GB2312 常用字校准与反馈：[proof/gb2312.html](https://moonlightfont.com/proof/gb2312.html)
- 风格规范与验收边界：[STYLE.md](STYLE.md)

## 下载与网页接入

桌面排版与本地安装直接下载 `.ttf`，网页自托管可取完整 `.woff2` 或按需分片：

- [dist/MoonlightKai-Regular.ttf](dist/MoonlightKai-Regular.ttf)
- [dist/MoonlightKai-Regular.woff2](dist/MoonlightKai-Regular.woff2)

### 1. 网页按需分片加载（推荐）

浏览器仅根据当前页面实际出现的汉字自动拉取对应 WOFF2 分片（全套 65 片合计约 1.82 MB，常规文章首屏仅拉取数十至两百多 KB）：

```css
@import url("https://moonlightfont.com/dist/slices/moonlight-kai-sliced.css");

body {
  font-family: "Moonlight Kai", Charter, Georgia, "Noto Serif CJK SC", serif;
  font-kerning: normal;
}
```

### 2. 静态站点构建期专属子集

扫描站点 HTML / Markdown / Astro / JSX 源码，生成零缺字单文件 WOFF2 及配套 CSS，完整保留标点挤压 GPOS：

```bash
python3 scripts/pack_subset.py --scan ./src --out-dir ./public/fonts
```

## 参与造字

欢迎在 [常用字校准页](https://moonlightfont.com/proof/gb2312.html) 直接提交单字反馈，或参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [STYLE.md](STYLE.md) 了解本地构建及几何回归测试。

## 授权与致谢

明月小楷采用 [SIL Open Font License 1.1](https://openfontlicense.org) 开源授权，可自由使用、分享、嵌入和商业发布，衍生字体须继续遵循 SIL OFL 1.1。底层基于 [LXGW WenKai Screen](https://github.com/lxgw/LxgwWenKai-Screen) 构建，谨向落霞孤鹜（LXGW）与 Fontworks（Klee One）的开源贡献致谢，完整授权文本见 [OFL.txt](OFL.txt)。
