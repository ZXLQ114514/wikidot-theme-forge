#!/usr/bin/env python3
"""
Wikidot Theme Forge Auditor & Safe Minifier
Checks WCAG 2.1 contrast on CSS variables/pairs, Wikidot DOM/parser hazards,
custom `[[div id="..."]]` vs `#u-...` mismatches, and optionally produces
a safely minified stylesheet using single-pass protection.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

PROTECTED_FUNCS = (
    "calc", "min", "max", "clamp", "color-mix",
    "rgb", "rgba", "hsl", "hsla", "hwb",
    "lab", "lch", "oklab", "oklch", "var", "url",
)
NULL = "\x00"

JS_TOGGLED_IDS = (
    "#action-area",
    "#history-subarea",
    "#file-options-template",
    "#rename-option-delete",
    "#edit-meta-newtag",
    "#preview-message",
)


def safe_minify(css: str) -> str:
    """Single-pass CSS minifier preserving strings and math/color functions."""
    protected: list[str] = []
    out: list[str] = []
    buf: list[str] = []
    i, n = 0, len(css)

    def flush():
        out.append("".join(buf))
        buf.clear()

    def emit():
        flush()
        out.append(f"{NULL}{len(protected) - 1}{NULL}")

    while i < n:
        c = css[i]
        if c in ('"', "'"):
            flush()
            q = c
            seg = [c]
            j = i + 1
            while j < n:
                seg.append(css[j])
                if css[j] == "\\" and j + 1 < n:
                    j += 1
                    seg.append(css[j])
                elif css[j] == q:
                    j += 1
                    break
                j += 1
            protected.append("".join(seg))
            emit()
            i = j
            continue

        if c == "/" and i + 1 < n and css[i + 1] == "*":
            flush()
            k = css.find("*/", i + 2)
            i = n if k == -1 else k + 2
            continue

        matched = None
        for fn in PROTECTED_FUNCS:
            if css[i:i + len(fn)] == fn and i + len(fn) < n and css[i + len(fn)] == "(":
                prev = css[i - 1] if i > 0 else ""
                if prev == "" or not (prev.isalnum() or prev in ("_", "-")):
                    matched = fn
                    break
        if matched:
            flush()
            depth = 0
            j = i + len(matched)
            start = i
            while j < n:
                ch = css[j]
                if ch in ('"', "'"):
                    q = ch
                    j += 1
                    while j < n:
                        if css[j] == "\\" and j + 1 < n:
                            j += 2
                            continue
                        if css[j] == q:
                            break
                        j += 1
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                j += 1
            protected.append(css[start:j])
            emit()
            i = j
            continue

        buf.append(c)
        i += 1

    flush()
    text = "".join(out)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*([{};,>~+])\s*", r"\1", text)
    text = re.sub(r"\s*\(\s*", "(", text)
    text = re.sub(r"\s*\)\s*", ")", text)
    text = re.sub(r":\s+", ":", text)
    text = re.sub(r";}", "}", text)
    text = text.strip()

    pat = re.compile(re.escape(NULL) + r"(\d+)" + re.escape(NULL))
    prev = None
    while text != prev:
        prev = text
        text = pat.sub(lambda m: protected[int(m.group(1))], text)
    return text


def strip_css_comments(css: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", "", css)


def parse_color(raw: str, vars_map: dict[str, str], depth: int = 0) -> tuple[int, int, int, float] | None:
    if depth > 8:
        return None
    s = raw.strip().rstrip("!important").strip()
    m_var = re.fullmatch(r"var\(\s*(--[A-Za-z0-9_-]+)\s*(?:,\s*(.+))?\)", s)
    if m_var:
        key, fallback = m_var.group(1), m_var.group(2)
        if key in vars_map:
            res = parse_color(vars_map[key], vars_map, depth + 1)
            if res is not None:
                return res
        if fallback:
            return parse_color(fallback, vars_map, depth + 1)
        return None

    m_hex = re.fullmatch(r"#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", s)
    if m_hex:
        h = m_hex.group(1)
        if len(h) in (3, 4):
            r, g, b = int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16)
            a = int(h[3] * 2, 16) / 255.0 if len(h) == 4 else 1.0
        else:
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
        return (r, g, b, a)

    m_rgb = re.fullmatch(r"rgba?\(\s*([^)]+)\s*\)", s)
    if m_rgb:
        inner = m_rgb.group(1).strip()
        # Support rgb(var(--triplet)) or rgb(var(--triplet), alpha)
        if "var(" in inner:
            inner = re.sub(
                r"var\(\s*(--[A-Za-z0-9_-]+)\s*\)",
                lambda m: vars_map.get(m.group(1), m.group(0)),
                inner,
            )
        parts = [p.strip() for p in re.split(r"[,/]", inner) if p.strip()]
        if len(parts) == 1:
            parts = inner.split()
        if len(parts) in (3, 4):
            try:
                rgb_vals = [int(float(parts[k])) for k in range(3)]
                a = float(parts[3].rstrip("%")) / (100.0 if "%" in parts[3] else 1.0) if len(parts) == 4 else 1.0
                return (rgb_vals[0], rgb_vals[1], rgb_vals[2], a)
            except ValueError:
                return None

    # Bare RGB triplet (Basalt/BHL/Parallel)
    m_trip = re.fullmatch(r"(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})", s)
    if m_trip:
        return (int(m_trip.group(1)), int(m_trip.group(2)), int(m_trip.group(3)), 1.0)
    return None


def rel_lum(rgb: tuple[int, int, int]) -> float:
    def chan(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(c1: tuple[int, int, int, float], c2: tuple[int, int, int, float]) -> float:
    l1 = rel_lum(c1[:3])
    l2 = rel_lum(c2[:3])
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def extract_css_vars(css: str) -> dict[str, str]:
    clean = strip_css_comments(css)
    vars_map: dict[str, str] = {}
    for m in re.finditer(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;{}]+);", clean):
        vars_map[m.group(1).strip()] = m.group(2).strip()
    return vars_map


def audit(css: str, wikidot_src: str | None = None) -> tuple[list[str], list[str], list[str]]:
    errors: list[str] = []
    warns: list[str] = []
    infos: list[str] = []

    # 1. Comment balance & nested comment inside /* {$opt}/ ... */ toggle blocks
    if css.count("/*") != css.count("*/"):
        errors.append(f"Unbalanced CSS comments: {css.count('/*')} '/*' vs {css.count('*/')} '*/'.")
    for tm in re.finditer(r"/\*\s*\{\$([A-Za-z0-9_-]+)\}/([\s\S]*?)/\{\$\1\}\s*\*/", css):
        if "/*" in tm.group(2) or "*/" in tm.group(2):
            errors.append(f"Toggle block '/* {{${tm.group(1)}}}/' contains an inner CSS comment (/* */ does not nest and silently activates the block!).")

    clean = strip_css_comments(css)
    vars_map = extract_css_vars(css)
    infos.append(f"Parsed {len(vars_map)} CSS custom properties; CSS length {len(css):,} chars.")

    if len(css) > 190_000:
        warns.append(f"CSS alone is {len(css):,} chars (close to Wikidot's 200,000-char single-page limit).")

    # 2. JS-toggled IDs forced display: block !important
    for block in re.finditer(r"([^{}]+)\{([^{}]*)\}", clean):
        sel, body = block.group(1), block.group(2)
        for jsid in JS_TOGGLED_IDS:
            if jsid in sel and ":not(" not in sel:
                if re.search(r"display\s*:\s*(block|grid|flex)\s*!important", body, re.I):
                    errors.append(f"Selector '{sel.strip()}' forces display on JS-controlled {jsid}; use :not([style*=\"none\"]) or style children only.")
        if "#odialog-container *" in sel and re.search(r"position\s*:\s*fixed", body, re.I):
            errors.append(f"Selector '{sel.strip()}' applies position: fixed to #odialog-container *; this collapses .owindow.owait ('Saving page...') into a hairline and hides its background.")

    # 3. Stacking context check: #login-status > #top-bar, and #odialog-container/#odialog-shader >= all header/sidebar layers
    login_z, topbar_z, header_z, dialog_z, shader_z = None, None, None, None, None
    max_chrome_z = 0
    for block in re.finditer(r"([^{}@]+)\{([^{}]*)\}", clean):
        sel, body = block.group(1), block.group(2)
        zm = re.search(r"z-index\s*:\s*(-?\d+)", body)
        if not zm:
            continue
        z = int(zm.group(1))
        if re.search(r"#login-status\b", sel) and "#account-options" not in sel:
            login_z = z
            max_chrome_z = max(max_chrome_z, z)
        if re.search(r"(?:div)?#top-bar\b", sel) and "ul" not in sel:
            topbar_z = z
            max_chrome_z = max(max_chrome_z, z)
        if re.search(r"(?:div)?#header\b", sel) and not re.search(r"h[12]|#search|#login", sel):
            header_z = z
            max_chrome_z = max(max_chrome_z, z)
        if re.search(r"(?:div)?#side-bar\b", sel) and "::" not in sel:
            max_chrome_z = max(max_chrome_z, z)
        if "#odialog-container" in sel and "wait" not in sel:
            dialog_z = z
        if "#odialog-shader" in sel and "wait" not in sel:
            shader_z = z
    if login_z is not None and topbar_z is not None and login_z <= topbar_z:
        errors.append(f"#login-status z-index ({login_z}) must be strictly greater than #top-bar z-index ({topbar_z}), otherwise #top-bar overlaps the #account-options dropdown.")
    if max_chrome_z > 50 and (dialog_z is None or dialog_z <= max_chrome_z):
        errors.append(f"Header/sidebar uses z-index up to {max_chrome_z} (> Wikidot default #odialog-container 50); raise #odialog-container z-index above {max_chrome_z} so modals aren't covered.")
    if max_chrome_z > 40 and (shader_z is None or shader_z <= max_chrome_z):
        warns.append(f"Header/sidebar z-index ({max_chrome_z}) exceeds Wikidot default #odialog-shader (40); consider raising #odialog-shader z-index above {max_chrome_z}.")

    # 4. Root font size check
    for m in re.finditer(r"(?:^|[}\s])(?:html|:root)\s*\{([^}]*)\}", clean):
        fm = re.search(r"font-size\s*:\s*([0-9.]+)px", m.group(1))
        if fm and float(fm.group(1)) < 14.0:
            errors.append(f"Root font-size {fm.group(1)}px is below 14px minimum readability threshold.")

    # 4. Essential Wikidot coverage checks
    if ".yui-navset" in clean and "background-image" not in clean and "background:" not in clean:
        warns.append("Styled .yui-navset without overriding background-image: none on .selected a (Yahoo UI sprite.png may bleed through).")
    if "blockquote" in clean and "div.blockquote" not in clean:
        warns.append("Styled blockquote without div.blockquote; continuous/nested Wikidot quote blocks will mismatch.")
    if "div.note" in clean and "div.wiki-note" not in clean:
        warns.append("Styled div.note without div.wiki-note; Wikidot [[note]] compiles to <div class=\"wiki-note\">.")
    if "hovertip" not in clean:
        warns.append("No div.hovertip styles found; footnotes may fall back to bare white/black Wikidot inline popup.")
    if "page-rate-widget-box" not in clean:
        warns.append("No .page-rate-widget-box rules found; verify rate module matches theme.")
    if "wdfiles.com" in clean:
        warns.append("Contains wdfiles.com URL(s); China Mobile users may fail to load assets from wdfiles.com.")
    if "prefers-reduced-motion" not in clean:
        warns.append("Missing @media (prefers-reduced-motion: reduce) accessibility fallback.")
    if "@media" not in clean:
        warns.append("No @media responsive rules detected; verify mobile viewport (<768px) layout.")
    for block in re.finditer(r"([^{}@]+)\{([^{}]*)\}", clean):
        sel, body = block.group(1), block.group(2)
        if "#top-bar" in sel and "ul" in sel and "overflow-y" in body and "auto" in body:
            if "overflow-x" not in body:
                warns.append(f"Top-bar dropdown '{sel.strip()[:60]}' sets overflow-y: auto without overflow-x: hidden (may spawn horizontal scrollbar on Windows).")

    # 5. Pairwise rule-level contrast audit (background/background-color paired with color inside same rule)
    checked_pairs = 0
    for block in re.finditer(r"([^{}@]+)\{([^{}]*)\}", clean):
        sel = " ".join(block.group(1).split())
        body = block.group(2)
        bg_m = re.search(r"(?:^|;)\s*background(?:-color)?\s*:\s*([^;]+)", body)
        fg_m = re.search(r"(?:^|;)\s*color\s*:\s*([^;]+)", body)
        if not (bg_m and fg_m):
            continue
        bg = parse_color(bg_m.group(1), vars_map)
        fg = parse_color(fg_m.group(1), vars_map)
        if bg and fg and bg[3] >= 0.85 and fg[3] >= 0.85:
            checked_pairs += 1
            cr = contrast_ratio(fg, bg)
            is_heading = bool(re.search(r"h[1-3]|#page-title|\.meta-title", sel))
            threshold = 3.0 if is_heading else 4.5
            if cr < threshold:
                errors.append(
                    f"Low WCAG contrast {cr:.2f}:1 (< {threshold:.1f}:1) in '{sel[:70]}': "
                    f"color={fg_m.group(1).strip()} on bg={bg_m.group(1).strip()}."
                )
    infos.append(f"Checked {checked_pairs} explicit background/color token pairs for WCAG contrast.")

    # 6. Optional Wikidot markup cross-checks
    if wikidot_src is not None:
        if len(wikidot_src) > 200_000:
            errors.append(f"Wikidot page source exceeds 200,000-character Wikidot limit ({len(wikidot_src):,} chars).")
        elif len(wikidot_src) > 180_000:
            warns.append(f"Wikidot page source is {len(wikidot_src):,} chars (near 200,000 limit).")

        # Custom [[div id="foo"]] / [[span id="foo"]] -> must match #u-foo, NOT #foo
        custom_ids = set(re.findall(r'\[\[(?:div|span)\b[^\]]*\bid=["\']?([A-Za-z0-9_-]+)["\']?', wikidot_src))
        for cid in sorted(custom_ids):
            if not cid.startswith("u-"):
                has_raw = bool(re.search(rf"(?<![A-Za-z0-9_-])#{re.escape(cid)}(?![A-Za-z0-9_-])", clean))
                has_u = bool(re.search(rf"(?<![A-Za-z0-9_-])#u-{re.escape(cid)}(?![A-Za-z0-9_-])", clean))
                if has_raw and not has_u:
                    errors.append(f"Wikidot [[div/span id=\"{cid}\"]] renders as #u-{cid}, but CSS targets #{cid}!")

        # Check [[include ...]] ending with ]]
        for inc in re.finditer(r"\[\[include\b([\s\S]*?)\]\]", wikidot_src):
            body = inc.group(1)
            if re.search(r"=\s*[^\n]*\]\]\s*$", body):
                errors.append("Found '[[include]]' parameter value ending with ']]' (breaks Wikidot include parser).")

        # Capitalized [[Module inside ListPages
        if re.search(r"\[\[module\s+ListPages[\s\S]*?\[\[Module\b", wikidot_src):
            errors.append("Found capitalized '[[Module ...]]' inside ListPages (Wikidot bug breaks nested capitalized modules).")

        # Strip [[module CSS]] / [[code]] / @@...@@ / [!--...--] before checking [[div]] balance & Markdown backticks
        prose = re.sub(r"\[\[module\s+CSS[^\]]*\]\][\s\S]*?\[\[/module\]\]", "", wikidot_src, flags=re.I)
        prose = re.sub(r"\[\[code[^\]]*\]\][\s\S]*?\[\[/code\]\]", "", prose, flags=re.I)
        prose = re.sub(r"@@[\s\S]*?@@", "", prose)
        prose = re.sub(r"\[!--[\s\S]*?--\]", "", prose)
        open_divs = len(re.findall(r"\[\[div\b[^\]]*\]\]", prose))
        close_divs = len(re.findall(r"\[\[/div\]\]", prose))
        if open_divs != close_divs:
            errors.append(f"Unbalanced Wikidot [[div]] tags in prose: {open_divs} opening vs {close_divs} closing (escape literal tags with @@...@@).")
        if re.search(r"`[^`\n]+`", prose):
            warns.append("Found Markdown backticks (`...`) in Wikidot prose; Wikidot inline monospace requires {{...}}.")

    return errors, warns, infos


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Wikidot theme CSS & optional .wikidot page source.")
    ap.add_argument("css_file", help="Path to CSS file (or .wikidot file if --extract-css is used).")
    ap.add_argument("wikidot_file", nargs="?", help="Optional path to .wikidot theme page source.")
    ap.add_argument("--extract-css", action="store_true", help="Extract [[module CSS]] blocks from css_file when css_file is a .wikidot file.")
    ap.add_argument("--minify-out", help="Optional output path for safely minified CSS.")
    args = ap.parse_args()

    raw_first = Path(args.css_file).read_text(encoding="utf-8")
    if args.extract_css:
        blocks = re.findall(r"\[\[module\s+CSS[^\]]*\]\]([\s\S]*?)\[\[/module\]\]", raw_first, re.I)
        css_text = "\n\n".join(blocks)
        wikidot_text = raw_first if args.wikidot_file is None else Path(args.wikidot_file).read_text(encoding="utf-8")
    else:
        css_text = raw_first
        wikidot_text = Path(args.wikidot_file).read_text(encoding="utf-8") if args.wikidot_file else None

    errors, warns, infos = audit(css_text, wikidot_text)
    for line in infos:
        print(f"[INFO]  {line}")
    for line in warns:
        print(f"[WARN]  {line}")
    for line in errors:
        print(f"[ERROR] {line}")

    if args.minify_out:
        minified = safe_minify(css_text)
        Path(args.minify_out).write_text(minified, encoding="utf-8")
        print(f"[MIN]   {len(css_text.encode('utf-8')):,}B -> {len(minified.encode('utf-8')):,}B ({args.minify_out})")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
