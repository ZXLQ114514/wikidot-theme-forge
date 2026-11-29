# Wikidot Theme Forge

> 「许愿式 Wikidot 版式一键成真」OpenCode Skill 与实测主题示例库  
> *Wish-to-Wikidot CSS Theme Engineering Skill for OpenCode V2 + Showcase Theme (`Hydrogen Orbit`)*

[![Wikidot Demo](https://img.shields.io/badge/Wikidot%20Live%20Demo-pseudo%3Ahydrogen--orbit-1857c7)](https://oxygennine.wikidot.com/pseudo:hydrogen-orbit)

## 目录结构 / Structure

```text
wikidot-theme-forge/
├── skill/
│   └── wikidot-theme-forge/          # OpenCode V2 全局 Skill（可直接复制到 ~/.config/opencode/skills/）
│       ├── SKILL.md
│       ├── references/
│       │   ├── base-themes-api.md    # Peroxide / Sigma+ / Black-Highlighter / Basalt / Parallel 变量 API
│       │   ├── wikidot-dom-and-traps.md # DOM 树、#u- 前缀、div.wiki-note、Tabview、Action-Area、Saving Page 护栏
│       │   └── design-recipes.md     # 中文可读排版、国内可用字体/图标 CDN、SVG 遮罩、语法糖配方
│       ├── scripts/
│       │   └── audit_theme.py        # 零依赖 WCAG 对比度审计 + Wikidot 语法陷阱检测 + 安全 CSS 压缩器
│       └── templates/
│           └── showcase-template.wikidot
└── themes/
    ├── hydrogen-orbit/               # 示例版式一：「氢轨道 · Hydrogen Orbit」
    │   ├── hydrogen-orbit.css        # 完整可读版样式表
    │   ├── hydrogen-orbit.min.css    # 压缩版样式表（audit_theme.py 单遍安全压缩）
    │   ├── hydrogen-orbit-night.css  # Deep Orbital 暗色模式覆盖层
    │   └── pseudo-hydrogen-orbit.wikidot # 单页自包含 Wikidot 版式源码
    └── site-cn-74/                   # 示例版式二：「Site-CN-74 · 晴晨校舍」
        ├── site-cn-74.css            # 完整可读版样式表（Morning Bell 亮色基底）
        ├── site-cn-74.min.css        # 压缩版样式表
        ├── site-cn-74-night.css      # Coastal Nightwatch 暗色覆盖层
        ├── interwiki-site-cn-74.css  # 跨维基侧栏样式
        ├── theme-site-cn-74.wikidot  # SCP-CN / 沙盒站单页自包含版式源码
        └── pseudo-site-cn-74.wikidot # OZone pseudo: 分类展示页源码
```

## 快速安装 Skill / Install the OpenCode Skill

将 `skill/wikidot-theme-forge` 复制到你的 OpenCode 全局技能目录（或项目 `.opencode/skills/`）：

```powershell
# Windows PowerShell
Copy-Item -Recurse ".\skill\wikidot-theme-forge" "$HOME\.config\opencode\skills\wikidot-theme-forge"
```

```bash
# macOS / Linux
cp -r ./skill/wikidot-theme-forge ~/.config/opencode/skills/wikidot-theme-forge
```

安装后即可在 OpenCode 中直接对模型许愿，例如：
- *“使用 wikidot-theme-forge，帮我做一个复古绿屏 CRT 终端风的 Wikidot 版式，配可折叠侧栏与自定义档案块。”*
- *“基于 Peroxide / Basalt 风格做一个冷色调学术期刊版式，要求中文阅读宽度适中、隐藏 Saving Page 遮罩并带完整展示页。”*

## 运行自动化版式审计 / Theme Audit & Minify

```bash
# 仅审计独立 CSS
python skill/wikidot-theme-forge/scripts/audit_theme.py themes/hydrogen-orbit/hydrogen-orbit.css

# 提取 Wikidot 页面内 [[module CSS]] 并联动检查标签平衡、#u- ID、WCAG 对比度与压缩输出
python skill/wikidot-theme-forge/scripts/audit_theme.py --extract-css themes/hydrogen-orbit/pseudo-hydrogen-orbit.wikidot --minify-out themes/hydrogen-orbit/hydrogen-orbit.min.css
```

## 示例版式：氢轨道 · Hydrogen Orbit

- **在线预览 / Live Showcase**：[`https://oxygennine.wikidot.com/pseudo:hydrogen-orbit`](https://oxygennine.wikidot.com/pseudo:hydrogen-orbit)
- **在 Wikidot 页面直接引用（单页自包含，不依赖 `wdfiles.com`）**：

```wikidot
[[include :oxygennine:pseudo:hydrogen-orbit]]

[!-- 开启 Deep Orbital 暗色模式 --]
[[include :oxygennine:pseudo:hydrogen-orbit |night=*]]
```

- **或通过 jsDelivr 引入独立样式表**（适用于非 Sigma-9 基底或配合 `comp:clear` / `normalize`）：

```wikidot
[[include comp:clear]]
[[module CSS]]
@import url("https://cdn.jsdelivr.net/gh/ZXLQ114514/wikidot-theme-forge@main/themes/hydrogen-orbit/hydrogen-orbit.min.css");
[[/module]]
```

## 示例版式二：Site-CN-74 · 晴晨校舍（Dawn Campus 74）

结合 Site-CN-74（广东省观测与教育综合性设施 / 兆勋希望小学与福利院 / 琳昭雪博士与 `Gento.aic`）设定与既有站标视觉设计的专用版式：

- **在线预览 / Live Showcase**：[`https://oxygennine.wikidot.com/pseudo:site-cn-74`](https://oxygennine.wikidot.com/pseudo:site-cn-74)
- **在 OZone 站引用**：`[[include :oxygennine:pseudo:site-cn-74]]`（传参 `|night=*` 可开启「观测夜哨」暗色模式）
- **在 SCP-CN / 中文沙盒站通过 jsDelivr 引用**：

```wikidot
[[module CSS]]
@import url("https://cdn.jsdelivr.net/gh/ZXLQ114514/wikidot-theme-forge@main/themes/site-cn-74/site-cn-74.min.css");
[[/module]]
```

## 致谢与许可 / Credits & License

- 知识体系参考自 [Wikidot 版式技术参考](https://oxygennine.wikidot.com/collab:wikidot-theme-tech)、[Wikidot 模块技术参考](https://scp-wiki-cn.wikidot.com/wikidot-module-tech) 及开源基础版式项目 **Peroxide**、**Sigma+**、**Black-Highlighter**、**Basalt/Bedrock**、**Parallel**。
- 本仓库内容依据 **CC BY-SA 4.0 International** 协议开放（详见 `LICENSE`）。
