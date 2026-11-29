# Wikidot DOM Tree, Parser Quirks & Accessibility Checklist

## 1. Full Wikidot Page DOM Skeleton
```text
body#html-body
  div#skrollr-body
    div#container-wrap-wrap
      div#container-wrap
        div#container
          div#header
            h1 > a > span (site title)
            h2 > span     (site subtitle, if present)
            div#top-bar   (div.top-bar / div.mobile-top-bar > ul > li > ul > li...)
            div#login-status (span.printuser + #account-options)
            div#search-top-box
            div#header-extra-div-1..3 > span
          div#content-wrap
            div#side-bar
              div.side-block (.newcomer, .resources, .admin, .media, .license)
                div.heading
                div.menu-item (img.image + a)
              (iframe interwiki module)
            div#main-content
              div#action-area-top
              div#page-title
              div#breadcrumbs
              div#page-content (ALL user wiki markup renders inside here!)
              div#page-info-break
              div#page-info
              div.page-watch-options
              div.page-tags
              div#page-options-bottom.page-options-bottom
              div#page-options-bottom-2.page-options-bottom.form-actions
              div#action-area (editor, tags, history, files, meta, delete, etc.)
          div#footer > div.options
          div#license-area
  div#extra-div-1..6 > span
  div#odialog-container > div#owindow (.title.modal-header, .content.modal-body, .button-bar.modal-footer)
  div#odialog-shader.odialog-shader + iframe#odialog-shader-iframe
```

## 2. Critical Wikidot Parser & CSS Gotchas
1. **`u-` Prefix on Custom IDs (`沟槽的u-`)**:
   - Writing `[[div id="hero"]]` or `[[span id="badge"]]` in Wikidot markup compiles to `<div id="u-hero">` and `<span id="u-badge">`!
   - Always target `#u-hero` in CSS, OR prefer class selectors (`[[div class="hero"]]` -> `.hero`).
2. **`[[module CSS]]` Constraints**:
   - Empty `[[module CSS]][[/module]]` is NOT compiled into `<style>`.
   - Wikidot does NOT run Sass/SCSS—stick to standard CSS (avoid non-standard `@custom-media` or PostCSS syntax).
   - Avoid `[[` or `]]` inside CSS comments/strings if nested near modules; if nesting inside `[[module ListPages]]`, write `[[%%content{0}%%module CSS]]` ... `[[%%content{0}%%/module]]`, and never write capitalized `[[Module rate]]` inside `ListPages`.
   - Single page limit: 200,000 characters total.
3. **`[[include]]` Parameter Switch Techniques**:
   - **CSS comment toggle (`|opt=*`)**:
     ```wikidot
     [[module CSS]]
     /* {$opt}/
     .enabled-when-opt-is-star { ... }
     /{$opt} */
     [[/module]]
     ```
     *Critical*: CSS comments do NOT nest—never place any `/* ... */` comment inside a `/* {$opt}/ ... /{$opt} */` block, or the first `*/` will silently terminate the guard and activate the optional block unconditionally!
   - **`iftags` toggle (`|opt=a`)**: `[[ift{$opt}gs -版式]] ... [[/ift{$opt}gs]]` (fires when `opt=a` and page lacks tag `版式`; use an unused tag like `-theme-override` if you want it active everywhere!).
   - **Wikidot comment toggle (`|opt=--`)**: `[!-- {$opt}] ... [!{$opt} --]`.
   - **NEVER end an `[[include]]` parameter value with `]]`**, because Wikidot mistakes `]]` for closing `[[include ...]]`! (Add a trailing space or restructure).
   - **Avoid `|` inside parameter values** unless escaped/structured, as `|` splits arguments.
4. **Element-Specific Overrides**:
   - **Header & Sidebar Inline Overrides**: Wikidot `base/css/style.css` sets fixed `#header { height: 140px; }`—always declare `height: auto;` on Flex/Grid `#header` layouts, give `#header h1/h2 span::before` explicit `line-height` (`1.2–1.45`), and on mobile Flex headers assign `order: 5` to `#top-bar` because `#login-status` follows `#top-bar` in DOM order. Always set `#login-status`'s own `z-index` **strictly above** `div#top-bar`'s `z-index` (e.g., `#login-status { z-index: 120; }` > `div#top-bar { z-index: 70; }`), because `#account-options` lives inside `#login-status`'s stacking context—otherwise `#top-bar` (and `backdrop-filter`) slices straight across the open account dropdown! Also use `background-color: ... !important;` on `#side-bar .side-block` because SCP-CN sidebars hardcode inline `style="background-color: #f0fff6;"` on `.newcomer`.
   - **YUI Tabview (`[[tabview]]`)**: `.yui-navset .yui-nav .selected a` inherits Yahoo UI's `sprite.png` background AND `.yui-navset .yui-nav a em` inherits YUI top borders/padding from `tabview-min.css`! Always override `.yui-navset .yui-nav li a em { border: none !important; padding: 0 !important; background: transparent !important; }` alongside `#main-content .yui-navset .yui-nav .selected a { background-image: none !important; }` and style `.yui-nav` with `display: flex; flex-wrap: wrap;` and `.yui-navset.yui-navset-top .yui-nav li { flex-grow: 1; }`.
   - **Blockquotes & Notes**: Style `blockquote, div.blockquote` identically (`[[div class="blockquote"]]` is needed for nested/multi-block quotes). Style `div.wiki-note, div.note` (`[[note]]` compiles to `<div class="wiki-note">`!).
   - **Prose Escaping in `.wikidot` Theme Pages**: Wikidot inline monospace is `{{code}}`, NEVER Markdown backticks `` `code` ``. Literal Wikidot tags in explanatory text MUST be escaped with `@@[[div ...]]@@`, otherwise Wikidot opens a real `[[div]]` and corrupts the page's entire `[[div]]`/`[[/div]]` stack!
   - **Code blocks (`[[code]]`)**: Structure is `div.code > div.hl-main > pre`. Clear extra margins/backgrounds on `.hl-main` and `pre`. In dark mode, Wikidot's `.hl-*` highlight spans have hardcoded dark ink (`#000`, `#009`, `Navy`, `Maroon`)—either apply `filter: invert(1) hue-rotate(180deg);` to `div.code` / `.hl-main` or override `.hl-*` classes explicitly!
   - **Footnotes (`div.hovertip`)**: JS sets inline `left`/`top`/`display: block`/`background: white`/`border: 1px solid black`. Any override requires `!important`. To animate fixed/toast hovertips safely:
     ```css
     div.hovertip { top: initial !important; left: initial !important; position: fixed !important; display: block !important; opacity: 0; pointer-events: none; }
     div.hovertip:is(:hover, [style*="display: block"]) { z-index: 999; opacity: 1; pointer-events: auto; }
     ```
   - **Ordered Lists after Normalize**: Restore `ol li { list-style-type: decimal; }`.
   - **Hide Underscore Tags**: `.page-tags a[href^='/system:page-tags/tag/_'] { display: none; }`.
   - **Float Clear**: After floating `.scp-image-block`, authors use `~~~~`; in CSS ensure container overflow/margins behave cleanly and disable float on narrow mobile (`< 600px`) so text isn't crushed into a 2-char column!
   - **MathJax & Mobile Overflow**: Give `.math-equation { max-width: 100%; overflow-x: auto; overflow-y: hidden; }` so long LaTeX equations scroll locally instead of widening mobile viewports. Also target `#login-status > *:not(#account-options)` for header ink so unread PM counters `(1)` stay readable on dark headers.
   - **Desktop Top-Bar Dropdown Sizing**: Wikidot `base/css/style.css` hardcodes `width: 10em` on `#top-bar ul li ul li a`! Always override `li ul li a` with `width: auto; white-space: nowrap;` and give `#top-bar div.top-bar ul li ul` `width: max-content; min-width: 12.5rem; max-width: min(24rem, 90vw);` so long CN series labels (e.g., `CN系列 V (CN-4000 - CN-4999)`) render on one clean line without truncation, while pairing `overflow-y: auto` (only on `:not(:has(ul))` or leaf `ul li ul li ul` so 3rd-level flyouts aren't clipped) with `overflow-x: hidden; scrollbar-width: thin; scrollbar-gutter: stable;` so Windows' vertical scrollbar never triggers a horizontal scrollbar!
   - **SSL Warning Banner**: `div#extrac-div-3 + div[style*="color: #A00"]` (note Wikidot's typo `extrac-div-3`).

## 3. Action-Area, Modals & JS Safety Rules
- **NEVER force `display: block !important`** on JS-controlled elements:
  - `#action-area` (use `#action-area:not([style*="none"])` if using `display: grid !important`!)
  - `#history-subarea` (use `#history-subarea:not([style*="none"])`)
  - `#file-options-template`, `#rename-option-delete`, `#edit-meta-newtag`, `#preview-message`
- **Action-Area Form Safety**: Keep `<table>` DOM intact when converting `table.form` to grid/flex (style `tbody`/`tr` as `contents` or `grid`, never strip semantics); ensure `a.action-area-close` doesn't overlap `#action-area > h1`; set `#edit-page-textarea { width: 100% !important; min-height: 22rem; }` (overriding inline `width: 95%`); keep `.wd-editor-toolbar-panel li.hseparator` compact and reset `.wd-editor-toolbar-panel ul li a { background-image: none; }` only if replacing icons!
- **Modals (`#odialog-container`, `.owindow`)**: Wikidot defaults `#odialog-container { z-index: 50; }` and `#odialog-shader { z-index: 40; }`! If your header/top-bar/login-status/mobile-sidebar has `z-index >= 40`, you MUST raise `#odialog-shader, #odialog-shader-iframe { z-index: 990 !important; }` and `#odialog-container { z-index: 1000 !important; }`. When centering via Flex, ONLY match `#odialog-container:not([style*="none"])` (so closed state `display: none;` stays hidden), clamp `.owindow { width: min(38rem, 92vw) !important; max-height: 88vh !important; overflow-y: auto !important; left: auto !important; top: auto !important; }`, set `cursor: default;` on `.owindow .title.modal-header`, `background-color: transparent !important;` on `.modal-footer`, and explicitly style `.owindow table.table td.active` (Bootstrap's `.active` light gray breaks dark mode User Info modals!).
- **Dark-Mode Toolbar & Mobile Header/Menu Discipline (Peroxide / Basalt Pattern)**:
  - Keep `#wd-editor-toolbar-panel, #np-editor-panel` on a light pill surface (since Wikidot's stock editor sprite icons are dark `#333` PNGs).
  - Never stack mobile header elements into 4–5 tall rows or render two sidebar buttons (`.open-menu` AND `#side-bar::after`) or float a large pill over content! On `<= 768px`, use a compact 2-row `position: sticky` grid (`top: calc(-1 * banner-height)` so the banner scrolls off and only the `2.75rem` single-line top-bar stays pinned):
    1. Row 1 (`~4.2rem`): single-line clamped title/subtitle (`text-overflow: ellipsis`) + compact magnifying-glass search icon (`#search-top-box-input { display: none; }`) + compact top-right `#login-status` (hide `.login-status-create-account`, its `~ span` "或", and `a#my-account`; set `#login-status { font-size: 0; }` with `#login-status > a { font-size: 0.78rem; }` so only avatar/badge/dropdown/Sign-In show).
    2. Row 2 (`2.75rem`): hide `.open-menu { display: none !important; }` (avoids duplicate button & sites like OZone with `target="_blank"` on `href="#side-bar"`), reserve a `3.05rem` left gutter (`padding-left: 3.05rem` on `#header` and `#top-bar`) for a single fixed `38×38px` `div#side-bar::after` hamburger `≡` button at `top: 0.22rem; left: 0.45rem;`, and put `.mobile-top-bar > ul` items on **one single row** (`flex-wrap: nowrap; justify-content: space-between;`) with `.mobile-top-bar` `position: static` and `> ul > li { position: static }` so dropdown drawers span the full `100%` screen width cleanly!
- **`extrac-div-1..3` vs `extra-div-1..6`**: Both SCP-CN and OZone include `div#extrac-div-1..3 > span` **inside `#container`** (ideal for hero splash screens that scroll naturally with `#container`), whereas `div#extra-div-1..6 > span` live **outside `#container`** under `#container-wrap-wrap` (ideal for fixed ambient overlays). Always use `width: 100%` (not `100vw`) inside `#container` splash layers to avoid Windows scrollbar horizontal overflow!
- **Delayed `Saving Page...` Diagnostic Safeguard (MOX + Non-Blocking Pattern)**: Keep `"Saving page..."` normal for the first 3.5 seconds while making the shader non-blocking, then smoothly fade the shader and reveal a helpful `:(` text-recovery note if Wikidot hangs—and NEVER apply `position: fixed !important` to `#odialog-container *`!
  ```css
  .owindow.owait, .owindow.osuccess { width: auto !important; min-width: 15rem; padding: 0.9rem 1.25rem !important; }
  .owindow.owait .content { background-color: transparent !important; text-align: center; }
  body.wait #odialog-shader-iframe,
  body.wait #odialog-shader { pointer-events: none !important; animation: ho-wait-fade 0.25s forwards 3.5s; }
  body.wait #odialog-container { pointer-events: none !important; }
  @keyframes ho-wait-fade { to { opacity: 0.15; } }
  ```

## 4. Interwiki (`<iframe>`) Styling
The sidebar's language switcher lives in an isolated `<iframe>` (`html#interwiki > body > div.side-block > div.heading + div.menu-item`), so `[[module CSS]]` does NOT reach it. On SCP wikis, provide:
```wikidot
[[include :scp-wiki-cn:component:interwiki-style
| priority=1
| type=sidebar
| theme=<CSS URL or page/code/N>
]]
```
(Set `priority` = base theme priority + 1; Sigma-9 is `0`. Keep Interwiki rules inside a dedicated `[[code type="css"]]` block or standalone CSS file targeting `#interwiki`.)

## 5. WCAG & Responsive Verification Checklist
- **Contrast**: Body text & links (`a`, `a:visited`, `a.newpage`) vs surface `>= 4.5:1`; large headings `>= 3.0:1`; placeholders, borders & dividers clear and legible.
- **Explicit Ink Pairing**: Every block with `background-color` explicitly defines `color`.
- **Keyboard & Focus**: Pair every `:hover` dropdown/drawer trigger (`#top-bar li`, `#side-bar`, `hovertip`) with `:focus-within` / `:focus-visible`, and give `a:focus-visible`, buttons, and inputs an unmistakable focus ring.
- **Equal Vote Weight**: Rate box `+` and `–` buttons share identical dimensions and neutral prominence.
- **Mobile (`<= 768px`)**: Touch targets `>= 44px` where practical, `overflow-wrap: anywhere` on long links/filenames/code, `.wiki-content-table` / `.page-files` / `.page-history` horizontally scrollable (`overflow-x: auto`).
- **Reduced Motion**: Wrap animations/transitions/blur fallback in `@media (prefers-reduced-motion: reduce)`.
- **Print**: Ensure readable light paper ink & hidden fixed overlays under `@media print`.
