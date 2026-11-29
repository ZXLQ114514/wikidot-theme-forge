---
name: Wikidot Theme Forge
description: One-shot wish-to-Wikidot CSS theme creation ("许愿式 wikidot 版式一键成真") for SCP-CN, OZone, and general Wikidot sites—covering base architecture selection (Standalone/Peroxide, Sigma+, Black-Highlighter, Basalt/Bedrock, Parallel), CN-accessible fonts & assets, full Wikidot DOM & action-area styling, Interwiki/component parity, WCAG/parser audits, and complete publish-ready showcase pages.
---

# Wikidot Theme Forge

Turn any user wish (mood, aesthetic metaphor, color prompt, layout preference, or explicit base theme) into a complete, tested, copy-paste or publish-ready Wikidot theme in one shot.

Read supporting references on demand rather than guessing Wikidot selectors or variable names:
- Base frameworks, exact imports, and token APIs: `references/base-themes-api.md`
- Wikidot DOM tree, parser quirks, `u-` prefix, `[[include]]` toggles, action-area, modals, and accessibility traps: `references/wikidot-dom-and-traps.md`
- CN-accessible font/icon CDNs, typography recipes, SVG patterns, syntax sugar, and SCP component parity: `references/design-recipes.md`
- Stress-test theme page scaffold: `templates/showcase-template.wikidot`
- Automated contrast + Wikidot pitfall auditor & safe minifier: `scripts/audit_theme.py`

## Workflow: From Wish to Theme

### 1. Translate the Wish into a Design Spec
Before writing CSS, lock five decisions explicitly:
1. **Visual metaphor & atmosphere**: surface texture (paper, glass, CRT terminal, blueprint, brutalist concrete, lacquer, botanical), edge language (sharp `0px`, technical chamfer, soft `0.5rem`, pill), and a memorable signature detail (CSS gradient/grid texture, inline SVG watermark, stamp border, custom divider, frosted header, etc.—avoid lazy plain-color re-skins).
2. **Luminance mode & palette ramp**: light, dark, or dual (`prefers-color-scheme` / preset parameter). Never use `#000000` + `#ffffff` pure glare in dark mode; anchor dark surfaces around `#13161d`–`#1d222c` with `#e6e9ef` ink.
3. **Typography voice & line length**:
   - `:root` / `html` `font-size >= 15px` (`16px` preferred; never leave Sigma-9's `12px` body!).
   - Body `0.95rem–1.1rem`, line-height `1.65–2.0`, `#main-content` / `#page-content` max-width `38rem–48rem` (35–50 CJK chars/line).
   - Pair a CN-accessible CJK webfont or calibrated fallback chain (`"Sarasa Gothic SC"` / `"Noto Serif CJK"` / `"LXGW WenKai"` / `"PingFang SC"`, `"Microsoft YaHei"`) with matching Latin display/mono fonts (`JetBrains Mono`, `Space Grotesk`, etc.) via China-accessible CDNs (`fontsapi.zeoseven.com`, `cdn.jsdmirror.com`, `fonts.bunny.net`, `cdn.jsdelivr.net`).
4. **Target platform & delivery mode**:
   - **Self-contained single-page (`[[module CSS]]` + optional `[[code type="css"]]`)**: zero external CSS dependency (`wdfiles.com` can fail for China Mobile users); fits comfortably under Wikidot's 200,000-char page limit.
   - **Modular / external CSS (GitHub Pages / jsDelivr + `[[module ThemePreviewer]]` or `@import`)**: ideal for large libraries or multi-site sharing; note `ThemePreviewer` omits custom CSS in Wikidot's print view unless fallback CSS is loaded.
   - **Site/category context check**: e.g., on `oxygennine.wikidot.com`, main pages default to `Peroxide` while `pseudo:` defaults to `Sigma-9`. Use `[[include comp:clear]]` (or `normalize-min.css`) before standalone / BHL / Basalt styles, or `[[include comp:sigma9]]` if building on Sigma+.
   - **Presentation archetype (Article vs Hub/Cinematic Splash)**: For reading-first articles, use a compact header; for hub/author/showcase themes (`theme:starry` style), optionally provide a `90vh` animated hero splash in `#extrac-div-1`/`#extrac-div-2` with a sticky frosted navbar and `|normal-header=*` / `|animation-disabled=*` toggles.

### 2. Choose the Base Architecture

| User Wish Profile | Recommended Base | Why & Key Caveat |
| --- | --- | --- |
| Bespoke look, custom layout/header/sidebar, self-contained single-page, minimal upstream bloat | **Standalone / Peroxide-style** (`comp:clear` or inline `normalize` + `:root` tokens) | Full layout control, crisp hex + `color-mix()` tokens, zero `wdfiles.com` dependency, works identically on any site |
| Classic SCP nostalgic framing, minimal CSS overrides, Sigma-9 compatibility | **Sigma+** (`[[include :scp-wiki-cn:component:sigma-plus]]`) | Variable-izes Sigma-9 (`--sp_*`, `--header-title`) with Grid/Flex upgrades; keep overrides clean |
| Hard-edged tactical/dossier look, diagonal header stripes, bold borders | **Black-Highlighter** (`[[include :scp-wiki-cn:theme:black-highlighter-theme]]`) | Deep `--swatch-*` RGB triplet system + BHL sidebar/header plugins; clear Sigma-9 first on non-BHL sites and fix `hovertip`/heavy animations |
| Sleek editorial/technical wiki, modern hover drawer sidebar, clean action-area | **Basalt / Bedrock** (`[[include :scp-wiki-cn:theme:basalt]]`) | Industrial-strength `--basalt-*` RGB tokens, full `#action-area` & modal styling; high complexity if overridden blindly |
| Modern agency/workbench feel with ready-made `.doc`/`.terminal`/`.notation`/`.box` blocks | **Parallel** (`[[include :scp-wiki-cn:theme:parallel]]`) | Independent of Bedrock (`2.0+`), ships rich block classes + presets (`bedrock`, `redstone`, `deepslate`, etc.) |

### 3. Implement with Full Wikidot Coverage
Never style only `#page-content` and `#header`. Ensure every generated theme covers:
1. **Centralized `:root` tokens** (surfaces, inks, borders, accent light/base/dark, semantic states, radii, shadows, fonts, header/sidebar/content widths). Every element with `background-color` MUST explicitly declare `color`.
2. **Header, Top-Bar & Mobile Top-Bar** (`#header`, `#header h1 a::before` / `span::before` / `span::after`, `#top-bar`, `.mobile-top-bar`, `#login-status`, `#account-options`, `#search-top-box`). Support both `:hover` and `:focus-within` so keyboard Tab opens dropdowns! Keep `#top-bar` above `#main-content` in `z-index`.
3. **Side-Bar** (`#side-bar`, `.side-block`, `.heading`, `.menu-item`): hide or recolor Sigma-9 bitmap icons (`img[src*="sigma9"]` / `.side-block:not(.media) .menu-item img.image { display: none; }`), provide accessible drawer/toggle on mobile (`:hover`, `:focus-within`, and `#side-bar:target` compatibility if `.open-menu` exists).
4. **Core Content & Wikidot Quirks**:
   - `#page-title`, `.meta-title`, `#breadcrumbs`
   - `blockquote` AND `div.blockquote` with identical styling, plus `div.wiki-note, div.note` (`[[note]]`), `hr` (`-----`), `table.wiki-content-table` (mobile horizontal overflow guard)
   - `tt`, `code`, `div.code` (`div.hl-main > pre` margin/padding reset, dark-theme `.hl-*` contrast via `filter: invert(1) hue-rotate(180deg)` or custom `.hl-*` rules)
   - `#main-content a`, `:visited`, `:hover`, `a.newpage`, `a:focus-visible`
   - `ul` / `ol` (`list-style-type: decimal` restored if normalized!), `img.image`, `.image-container`
   - `.yui-navset` Tabview (`display: flex; flex-wrap: wrap;` on `.yui-nav`, `background-image: none;` on `.selected a` to kill Yahoo UI `sprite.png`)
   - `div.hovertip` footnotes (`!important` over inline styles, readable surface/contrast, keyboard/touch-friendly)
   - MathJax `.math-equation`, `.equation-number`
5. **Modules, SCP Components & Syntax Sugar**:
   - `div.page-rate-widget-box` (equal visual weight for `+` and `–`, accessible hit targets) & `.creditRate`
   - `.scp-image-block` / `.image-block` + `.scp-image-caption`
   - `.licensebox`, `.footer-wikiwalk-nav`, `.list-pages-box` / `.pager`, `.alt-block`
   - Hide underscore tags: `.page-tags a[href^='/system:page-tags/tag/_'] { display: none; }`
   - Include 2–5 wish-matched **syntax-sugar block classes** (e.g. `.panel`, `.terminal`, `.stamp`, `.callout`, `span[style="color: accent"]`, plus editorial helpers like `.s-title`, `.shr`, `.s-list`, `.ruby`, `.keycap`, `.three-line` when fitting). Document them in the theme page's usage section.
6. **Footer, Action-Area, Modals & Safeguards**:
   - `#page-options-bottom`, `#page-options-bottom-2`, `#footer`, `#license-area`
   - `#action-area`, `form#edit-page-form`, `.wd-editor-toolbar-panel` (either inherit clean base styling or style safely without `display: block !important` on JS-toggled IDs `#preview-message`, `#history-subarea`, `#file-options-template`, `#rename-option-delete`, `#edit-meta-newtag`)
   - `#odialog-container` / `.owindow` modals + non-blocking `Saving Page` safeguard (`body.wait` / `body[class="wait"]` overlay `pointer-events: none`)
   - Mobile `@media (max-width: 768px)` (`44x44px` touch targets, `overflow-wrap: anywhere`), `@media (prefers-reduced-motion: reduce)`, and `@media print` readability.
7. **Theme Page Packaging**:
   - Wrap usage instructions & stress-test showcase inside `[[iftags +版式]]` (or site's theme tag; optionally omit `[[iftags]]` or use `[[iftags]]` carefully if the page must also serve as a live demo when untagged—note clearly whether `[[iftags]]` hides showcase from `[[include]]`!).
   - Put active `[[module CSS]]` **outside** `[[iftags]]` so `[[include <theme-page>]]` applies the CSS automatically.
   - Provide copy-paste `[[include]]` snippet (plus optional `|option=*` / `|option=a` / `|option=--` preset switches, never ending any parameter value with `]]`) and an `interwiki-style` snippet if used on SCP sites.

### 4. Audit & Verify Before Delivering
Always validate the generated CSS and Wikidot source before handing off or publishing:
1. Run `python "<skill_dir>/scripts/audit_theme.py" <theme.css> [<page.wikidot>]` (optionally `--minify-out <theme.min.css>`). Fix every `[ERROR]` (WCAG contrast failures `< 4.5:1` / `< 3.0:1`, `#id` missing `u-` prefix for `[[div id="..."]]`, `display: block !important` on JS-toggled panels, unclosed comments, `]]` parameter hazards, missing Tabview `sprite.png` reset, `< 14px` root font-size).
2. Review `[WARN]` items (dark-mode code block readability, missing `div.blockquote`, `wdfiles.com` links, missing `prefers-reduced-motion`, page size vs 200k limit).
3. If publishing or previewing in a browser (e.g., `oxygennine.wikidot.com` under `pseudo:` category), inspect live computed styles at desktop (`1440px`) and mobile (`390px`), test Tabs/Collapsibles/Hovertip/Action-Area, and confirm zero horizontal overflow (`scrollWidth <= innerWidth`).
