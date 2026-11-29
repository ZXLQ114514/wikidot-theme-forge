# Wikidot Design Recipes: Typography, CDNs, SVG Assets & SCP Components

## 1. Verified Typography Presets (Base `16px`)
Aim for **35–50 CJK characters per line** (`max-width: 38rem–48rem`):
- **Modern Sans (Clean Technical / UI-Forward)**:
  - Font: `"Sarasa Gothic SC", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif`
  - Size `0.95rem–1rem`, line-height `1.75–1.85`, letter-spacing `0`, weight `400`, `#page-content` max-width `44rem`
- **Editorial Warm Sans (Spacious Reading)**:
  - Size `1.05rem`, line-height `1.8`, letter-spacing `0.015rem`, paragraph margin `0.9rem 0`, max-width `46rem`
- **Literary Serif (Journal / Chronicle / Classic Archive)**:
  - Font: `"Noto Serif CJK", "Source Han Serif SC", "Songti SC", "SimSun", serif`
  - Size `1.0625rem–1.1rem`, line-height `1.95–2.1`, letter-spacing `0.04rem`, optional `text-indent: 2em`, max-width `36rem–40rem`
- **Monospace Pairing**:
  - `"JetBrains Mono", "Sarasa Mono SC", "zsft-hk", Consolas, monospace`

## 2. CN-Accessible Font & Icon CDNs
Prefer these over `wdfiles.com` (blocked/slow on some CN mobile networks) and direct `fonts.googleapis.com` where mainland accessibility matters:
- **ZSFT Chinese Webfont CDN**: `https://fonts.zeoseven.com/search/`
  - Sarasa Gothic SC: `@import url("https://fontsapi.zeoseven.com/161/main/result.css");`
  - Noto Serif CJK: `@import url("https://fontsapi.zeoseven.com/285/main/result.css");`
  - Swei Gothic: `@import url("https://fontsapi.zeoseven.com/709/main/result.css");`
- **Google Fonts Mirror (jsdmirror)**: `https://cdn.jsdmirror.com/fonts/<font>/<file>`
- **Bunny Fonts (privacy/fast global mirror)**: `https://fonts.bunny.net/css?family=...`
- **Font Awesome 4.7 (Sigma-9/CN classic icons)**:
  - `https://cdn.jsdelivr.net/npm/font-awesome@4.7.0/css/font-awesome.min.css`
  - `https://cdn.staticfile.org/font-awesome/4.7.0/css/font-awesome.css`
- **Font Awesome 6/7 (cdnjs)**: `https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css`
- **Lineicons / IcoFont**: `https://cdn.jsdelivr.net/npm/icofont@1.0.2/icofont.min.css`

*Tip*: Always define resilient local CJK fallbacks after webfont names (`"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "WenQuanYi Micro Hei", sans-serif`) so rendering stays crisp even if any font CDN fails!

## 3. Zero-External-Asset SVG & Texture Techniques
Embed lightweight inline SVG data URIs (`url("data:image/svg+xml,...")` with `%23` for `#`, or `utf8`) so icons, header emblems, and textures **never** fail to load:
- **CSS Mask Colorable Logo / Icons** (changes color automatically with `background-color`!):
  ```css
  #header h1 a::before {
    content: "";
    background-color: var(--ink-header);
    -webkit-mask: var(--logo-svg) center / contain no-repeat;
    mask: var(--logo-svg) center / contain no-repeat;
  }
  ```
- **Pure-CSS Textures**:
  - Technical graph paper: `repeating-linear-gradient` 20px/100px hairline grid (`rgba(..., 0.04)`).
  - Tactical diagonal stripes: `repeating-linear-gradient(45deg, transparent 0 8px, rgba(..., 0.06) 8px 10px)`.
  - Corner-bracket dossier frame (`.doc` pattern from Parallel): 8 layered `linear-gradient` stops in `::after` with `pointer-events: none`.
  - Subtle noise/grain or halftone dots: small `<svg>` `radial-gradient` or `<circle>` pattern data URI.

## 4. Wikidot Syntax-Sugar Recipes
Give themes signature inline & block markup without JavaScript:
- **Semantic Inline Color Tags** (`##accent|强调文本##`, `##muted|注释##`, `##warn|警告##`):
  ```css
  #page-content span[style*="color: accent"] { color: var(--accent) !important; font-weight: 600; }
  #page-content span[style*="color: muted"]  { color: var(--ink-muted) !important; }
  #page-content span[style*="color: warn"]   { color: var(--danger) !important; font-weight: 600; }
  ```
- **Styled Document Blocks** (`[[div class="callout"]]`, `[[div class="dossier"]]`, `[[div class="terminal"]]`, `[[div class="paper"]]`):
  - Ensure `> *:first-child { margin-top: 0; }` and `> *:last-child { margin-bottom: 0; }` inside custom cards so Wikidot's auto-`<p>` wrappers don't add awkward top/bottom gaps!
  - Support `.nopara p { display: contents; }` for custom flex/grid card builders.
- **Cinematic Splash Hero (`theme:starry` Pattern via `#extrac-div-1` / `#extrac-div-2`)**:
  - Reserve splash room on `#container { position: relative; padding-top: calc(90vh - var(--nav-h)); }` (prefer `padding-top` over `margin-top` so it works reliably under both `display: block` and `display: grid`).
  - Place `div#extrac-div-2` (scrolling SVG/gradient starfield `@keyframes`) and `div#extrac-div-1` (center emblem + choreographed `span::before`/`span::after` `@keyframes` letter-spacing reveal) at `position: absolute; top: 0; left: 0; width: 100%; height: 90vh; overflow: hidden;` (use `100%`, NEVER `100vw`, to avoid horizontal scrollbars!).
  - Make `div#header` `position: sticky; top: 0;` with frosted glass (`backdrop-filter: blur(8px)`) so the splash scrolls off cleanly into a slim pinned navbar. Always offer `|normal-header=*` and `|animation-disabled=*` switches plus `@media (prefers-reduced-motion: reduce)`.
- **Editorial & Academic Display Sugar (`theme:starry` / `theme:mox` Patterns)**:
  - **Justified Display Lockup (`.s-title` / `.s-title-line`)**: `display: block; text-align: justify; text-align-last: justify;` stretches subtitles cleanly under bold display titles (`clamp()` font sizes for mobile safety!), separated by `box-shadow: 0 -0.25rem currentColor`.
  - **Emblem Rule Divider (`.shr`)**: `.shr p { display: flex; align-items: center; gap: 0.75rem; }` + `.shr p::before, .shr p::after { content: ""; flex: 1; height: 1px; background: currentColor; }` around a centered glyph (`★` / `✦`).
  - **Editorial Quote Index (`.s-list`)**: `blockquote` with oversized decorative `::before` quotation mark (`font-size: 3.5rem; position: absolute; transform: translate(-2.6rem, -0.2rem);`) and luminous hover links.
  - **Ruby / Pinyin (`span.ruby` / `span.rt`)**: `display: inline-table; vertical-align: text-bottom;` with `.rt { display: table-header-group; font-size: 0.6em; text-align: center; }`.
  - **Tactile Keycaps (`.keycap`)**: `border: 1px solid ...; border-bottom-width: 3px; border-radius: 4px; font-family: var(--mono);`
  - **Academic Three-Line Table (`.three-line`)**: `border-top: 2px solid; border-bottom: 2px solid;` on `table`, `border-bottom: 1px solid;` on `thead`/`th`, and `border: none;` on body cells.

## 5. Essential SCP & Wikidot Component Selectors
Ensure seamless harmony when users include popular components:
- **Image Block**: `.scp-image-block`, `.image-block`, `.block-left`, `.block-right`, `.block-center`, `.scp-image-caption`, `.image-caption`
- **Rate & Credit**: `.page-rate-widget-box` (`.rate-points`, `.rateup`, `.ratedown`, `.cancel`), `.creditRate`, `.rate-box-with-credit-button`, `.creditButton`, `.creditButtonStandalone`, `.modalbox`
- **License & Nav**: `.licensebox` (`a.collapsible-block-link`, `blockquote`), `.footer-wikiwalk-nav`, `.list-pages-box`, `.pager` (`.pager .current`, `.pager a`)
- **Info / Warning**: `.info-container`, `.content-warning`, `.alt-block` (never hide or break `.alt-block` or adult content warnings!)
- **Editor Icons Reset**: `@import url('https://scp-wiki-cn.wikidot.com/component:editor-icons/code/1');` (or style `.wd-editor-toolbar-panel ul li a` cleanly).
