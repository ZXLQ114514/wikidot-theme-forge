# Base Wikidot Themes & Token APIs

Reference guide for choosing, resetting, and extending the five foundational CN/EN Wikidot theme architectures.

## 0. Clearing / Resetting Site Defaults
Before applying a **Standalone**, **Black-Highlighter**, or **Basalt/Bedrock** theme on a site that defaults to Sigma-9 (e.g., `scp-wiki-cn.wikidot.com`, `oxygennine.wikidot.com/pseudo:*`) or Peroxide (`oxygennine.wikidot.com` default):
- **On `oxygennine.wikidot.com`**: insert `[[include comp:clear]]` (resets theme to bare Wikidot `base/css/style.css`) or `[[include comp:sigma9]]` (resets to CN Sigma-9).
- **In CSS (`@import`)**: import Nu-SCP/Basalt's unset layer at the very top:
  ```css
  @import url('https://cdn.scpwiki.com/theme/en/basalt/normalize-min.css');
  ```
- **Via `[[module ThemePreviewer]]`** (single-URL CSS override, skips default theme without extra includes):
  ```wikidot
  [[module ThemePreviewer noUi="true" theme_url="https://example.github.io/theme/main.css"]]
  ```
  *Caveat*: Wikidot's "Print" view ignores `ThemePreviewer` and renders only the site default theme, and `ThemePreviewer` does not support multi-part segmented includes.

---

## 1. Peroxide (Standalone Modern Minimalist Framework)
- **Author / Repo**: OxygenNine (`https://oxygennine.github.io/Peroxide/peroxide.css` or `peroxide.min.css`)
- **Include on SCP-CN**: `[[include :scp-wiki-cn:theme:peroxide]]`
- **Character**: Subtle shadows, small border-radius (`0.25rem` / `0.5rem`), hex color ramp + CSS `color-mix()`, built-in compatibility bridge for `--mox-*`, `--basalt-*`, `--accent-color`, `--linkColour`.

### Core `:root` Variables
```css
:root {
  /* 8-step neutral ramp (invert step 0<->7 to flip dark/light) */
  --p-gray-0: #ffffff;
  --p-gray-1: #fafafa;
  --p-gray-2: #e8e8e8;
  --p-gray-3: #707070;
  --p-gray-4: #414141;
  --p-gray-5: #1e1e1e;
  --p-gray-6: #171717;
  --p-gray-7: #000000;

  /* Accent trio (+ auto-derived --p-theme-color-w10..w90 & -b10..b90 via color-mix) */
  --p-theme-color-light: #3b69e4;
  --p-theme-color: #3d5cab;
  --p-theme-color-dark: #354f96;

  /* Header & branding */
  --p-header-logo-background: url('https://oxygennine.github.io/Peroxide/Images/scp-logo-line-black.svg');
  --p-header-logo-invert: 0; /* set 1 for dark header */
  --p-main-content-max-width: 45rem;
  --p-sidebar-width: 20rem;
}
:root:lang(cn), :root:lang(zh), :root:lang(zh-cn) {
  --p-header-title-content: 'SCP基金会';
  --p-header-slogan-content: '控制 / 收容 / 保护';
}
```
### Built-in Include Parameters & Official Modules
```wikidot
[[include :scp-wiki-cn:theme:peroxide
|custom=*
|title='站点标题'
|slogan='副标题'
|logo=url('...')
|colorLight=#3b69e4
|colorNormal=#3d5cab
|colorDark=#354f96
|logoInvert=
]]
[[include :oxygennine:peroxide:layout-classic-header]]       <!-- or layout-header-center / layout-sidebar-nearby / layout-header-sidebar / layout-page-content-grid -->
[[include :oxygennine:peroxide:palette-dark]]                 <!-- or blue / red / green / candy / lime / black -->
```

---

## 2. Sigma+ (`component:sigma-plus`)
- **Include**: `[[include :scp-wiki-cn:component:sigma-plus]]` (on Sigma-9 base; use `[[include comp:sigma9]]` first if site isn't Sigma-9)
- **Character**: Re-implements Sigma-9 layout with Grid/Flex and CSS variables while keeping classic Sigma-9 visuals intact. Ideal for retro SCP themes and lightweight overrides.

### Key `:root` Variables (`:where(:root)`)
```css
:where(:root) {
  --header-title: "SCP基金会版式部门";
  --header-subtitle: "Hello World";
  --sp_header-logo: url(...);
  --sp_header-logo-size: 6.25rem;
  --sp_header-height: 8.75rem;

  /* Header & Stripes */
  --sp_header-gradient-top-color: #000000;
  --sp_header-gradient-top-stop: .4;
  --sp_header-gradient-bottom-color: #6B4040;
  --sp_header-gradient-bottom-stop: .95;
  --sp_diagonal-stripes-color: #FFAFAF09;

  /* Top bar & dropdown */
  --sp_top-bar-height: 1.375rem;
  --sp_top-bar-gradient-top-color: #535353;
  --sp_top-bar-gradient-bottom-color: #3B3B3B;
  --sp_top-bar-link-color: #fff;
  --sp_top-bar-link-hover-color: #a01;
  --sp_top-bar-link-hover-background: #fff;
  --sp_dropdown-background: #eee;

  /* Rate box, Tabview, Hovertip */
  --sp_rate-module-text-color: #FFF;
  --sp_rate-module-background: #633;
  --sp_rate-module-sub-color: #966;
  --sp_tab-selected-text-color: #fff;
  --sp_tab-selected-background: #901;
  --sp_tab-selected-border-color: #65000b;
  --sp_hovertip-background: #fff;
  --sp_hovertip-border: 0.05rem solid black;
}
```
*Note*: Sigma+ variables are component-scoped rather than a single global palette—when drastically changing colors, check top-bar, rate box, tabview, and hovertip together.

---

## 3. Black-Highlighter (BHL)
- **Include**: `[[include :scp-wiki-cn:theme:black-highlighter-theme]]`
- **Plugins**: `:scp-wiki:component:bhl-dark-sidebar`, `:scp-wiki:component:collapsible-sidebar`, `:scp-wiki:component:toggle-sidebar-bhl`, `:scp-wiki:component:centered-header-bhl`
- **Character**: High-contrast, sharp edges, heavy diagonal stripes, RGB-triplet `--swatch-*` system.
- **Caveats**: Needs normalized/cleared base on non-BHL sites; heavy CSS animations & variable-font setup; watch `.hovertip` persistence and `wdfiles`/CDN speed on CN mobile.

### Core `:root` RGB-Triplet Variables (no `rgb()` inside variable!)
```css
:root {
  --theme-base: "black-highlighter";
  --theme-id: "my-theme";
  --theme-name: "My Theme";
  --logo-image: url(...);
  --white-monochrome: 252, 252, 252;
  --pale-gray-monochrome: 244, 244, 244;
  --very-light-gray-monochrome: 215, 215, 215;
  --light-gray-monochrome: 160, 160, 160;
  --gray-monochrome: 66, 66, 72;
  --dark-gray-monochrome: 48, 48, 52;
  --black-monochrome: 12, 12, 12;
  --pale-accent: 210, 20, 20;
  --bright-accent: 133, 0, 5;
  --medium-accent: 100, 46, 44;
  --dark-accent: 100, 3, 15;
  --alt-accent: 221, 102, 17;

  --body-width-on-desktop: 44.25rem;
  --body-font: "Noto Sans SC", Inter, sans-serif;
  --header-font: "Noto Sans SC", Inter, sans-serif;
  --mono-font: "Sarasa Mono SC", monospace;
}
:root:lang(cn) {
  --header-title: "SCP基金会";
  --header-subtitle: "控制，收容，保护";
}
```

---

## 4. Basalt / Bedrock
- **Include**: `[[include :scp-wiki-cn:theme:basalt]]` (or `@import` `normalize-min.css` + `basalt-bedrock-min.css`)
- **Character**: Ultra-modern flat editorial aesthetic, `:hover` side-bar drawer (`#side-bar::after`), CSS Grid `#action-area`, complete modal/forum styling, built-in `lang(cn)` localization.
- **Caveat**: Default body width can feel wide on Chinese text if overridden loosely—keep `--main-content-width` around `44rem–48rem` (35–50 CJK chars/line).

### Core `:root` RGB-Triplet Variables
```css
:root {
  --basalt-primary-color: 254, 254, 254;
  --basalt-secondary-color: 247, 248, 250;
  --basalt-tertiary-color: 218, 219, 222;
  --basalt-main-text-color: 20, 20, 20;
  --basalt-overtone: 50, 50, 50;          /* neutral UI dark */
  --basalt-undertone: 61, 71, 202;        /* primary theme accent */
  --basalt-bright-element-color: 16, 76, 184;
  --basalt-dark-element-color: 18, 20, 150;
  --basalt-alternate-color: 255, 132, 0;  /* newpage/alt */
  --basalt-positive-color: 24, 163, 20;
  --basalt-negative-color: 255, 48, 48;
  --basalt-sub-text-color: 110, 110, 118;
  --basalt-light-text-color: var(--basalt-primary-color);

  --header-logo: var(--logo);
  --logo: url(...);                       /* masked with --header-logo-mask in Parallel */
  --main-content-width: 45rem;
  --base-font-size: 1rem;
}
:root:lang(cn) {
  --header-title: "SCP基金会";
  --header-subtitle: "控制 - 收容 - 保护";
}
```

---

## 5. Parallel (`theme:parallel`)
- **Include**: `[[include :scp-wiki-cn:theme:parallel]]` (+ optional `:scp-wiki-cn:component:parallel-classic-header`, preset params `bedrock=*`, `redstone=*`, `deepslate=*`, `deep-diamond=*`, `deep-gold=*`)
- **Character**: Independent of Bedrock since v2.0; inherits `--basalt-*` RGB triplets while adding rounded geometry (`--base-border-radius: 0.5rem`), `--header-color-one`/`two`, `--diagonal-stripes-*`, and rich document utility classes:
  - `.box`, `.blockquote.proj`, `.inset`, `.round` / `.round-thin`
  - `.doc` / `.document`, `.darkdoc` / `.lightdoc` (corner-bracket frame!)
  - `.notation`, `.jotting`, `.modal`, `.smallmodal`, `.papernote`
  - `.warning`, `.blockwarning` (center watermark)
  - `.terminal` (SkipOS prompt header + blinking `.input` cursor)
