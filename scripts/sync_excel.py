#!/usr/bin/env python3
"""Read 麒麟仔活动汇总_返现明细.xlsx and generate:
1. activity-data.js      (for live HTML table rendering inside the modal)
2. assets/最新返利活动.png (high-DPI styled summary image, ready for frontend auto-watermark)

Usage:
    python scripts/sync_excel.py
    python scripts/sync_excel.py --xlsx "其他表格.xlsx" --sync-site
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_XLSX = ROOT / "麒麟仔活动汇总_返现明细.xlsx"
DEFAULT_DATA_JS = ROOT / "activity-data.js"
DEFAULT_PNG = ROOT / "assets" / "最新返利活动.png"

FONT_REGULAR_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
FONT_BOLD_CANDIDATES = [
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def col_ref_to_index(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha())
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
    return idx - 1


def normalize_cell_text(val: str) -> str:
    text = val.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line != "").strip()


def read_xlsx_rows(xlsx_path: Path) -> list[list[str]]:
    if not xlsx_path.is_file():
        raise FileNotFoundError(f"Excel file not found: {xlsx_path}")

    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sst_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst_root.findall("m:si", NS):
                parts = [t.text or "" for t in si.findall(".//m:t", NS)]
                shared_strings.append("".join(parts))

        # Pick first worksheet reliably
        sheet_names = sorted(
            n for n in zf.namelist() if re.match(r"^xl/worksheets/sheet\d+\.xml$", n)
        )
        if not sheet_names:
            raise ValueError("No worksheet XML found inside .xlsx")
        ws_root = ET.fromstring(zf.read(sheet_names[0]))

        parsed_rows: list[dict[int, str]] = []
        max_col = -1
        for row_el in ws_root.findall(".//m:sheetData/m:row", NS):
            row_map: dict[int, str] = {}
            for cell in row_el.findall("m:c", NS):
                ref = cell.attrib.get("r", "")
                if not ref:
                    continue
                col_idx = col_ref_to_index(ref)
                c_type = cell.attrib.get("t", "")
                value = ""
                if c_type == "s":
                    v_el = cell.find("m:v", NS)
                    if v_el is not None and v_el.text is not None:
                        s_idx = int(v_el.text)
                        if 0 <= s_idx < len(shared_strings):
                            value = shared_strings[s_idx]
                elif c_type == "inlineStr":
                    value = "".join(t.text or "" for t in cell.findall(".//m:t", NS))
                else:
                    v_el = cell.find("m:v", NS)
                    if v_el is not None and v_el.text is not None:
                        raw_v = v_el.text.strip()
                        # Strip trailing .0 from whole-number floats
                        if re.fullmatch(r"-?\d+\.0+", raw_v):
                            raw_v = raw_v.split(".", 1)[0]
                        value = raw_v
                cleaned = normalize_cell_text(value)
                if cleaned:
                    row_map[col_idx] = cleaned
                    if col_idx > max_col:
                        max_col = col_idx
            if row_map:
                parsed_rows.append(row_map)

    if max_col < 0 or not parsed_rows:
        return []

    width = max_col + 1
    table: list[list[str]] = []
    for row_map in parsed_rows:
        table.append([row_map.get(c, "") for c in range(width)])

    # Trim completely empty trailing columns
    while width > 0 and all(row[width - 1] == "" for row in table):
        width -= 1
    return [row[:width] for row in table]


def wrap_text_to_width(
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> list[str]:
    if not text:
        return [""]
    result: list[str] = []
    # Split paragraphs into tokens keeping ASCII words/numbers/units (e.g. 820HKD, ANT.US) unbroken
    token_re = re.compile(r"[A-Za-z0-9._%+≥≤-]+|\s+|.")
    for para in text.split("\n"):
        if not para:
            continue
        tokens = token_re.findall(para)
        current = ""
        for tok in tokens:
            candidate = current + tok
            if current and draw.textlength(candidate, font=font) > max_width:
                result.append(current.rstrip())
                current = tok.lstrip()
            else:
                current = candidate
        if current.strip():
            result.append(current.rstrip())
    return result or [""]


def render_table_png(headers: list[str], rows: list[list[str]], out_path: Path, today_str: str) -> tuple[int, int]:
    num_cols = len(headers)
    # Tailored widths for the 9-column rebate table (fallback proportionally for other counts)
    if num_cols == 9:
        col_widths = [170, 128, 145, 440, 155, 300, 150, 315, 125]
    else:
        col_widths = [max(130, int(1928 / max(1, num_cols)))] * num_cols

    outer_pad = 24
    title_h = 54
    header_h = 56
    footer_h = 42
    pad_x = 14
    pad_y = 14
    line_gap = 7

    font_title = load_font(FONT_BOLD_CANDIDATES, 22)
    font_header = load_font(FONT_BOLD_CANDIDATES, 18)
    font_body = load_font(FONT_REGULAR_CANDIDATES, 16)
    font_body_bold = load_font(FONT_BOLD_CANDIDATES, 17)
    font_code = load_font(FONT_BOLD_CANDIDATES, 17)
    font_footer = load_font(FONT_REGULAR_CANDIDATES, 14)

    probe_img = Image.new("RGB", (10, 10), "#ffffff")
    probe_draw = ImageDraw.Draw(probe_img)

    # Pre-wrap every row and calculate row heights
    wrapped_rows: list[list[list[str]]] = []
    row_heights: list[int] = []
    line_h = 23

    for row in rows:
        wrapped_cells: list[list[str]] = []
        max_lines = 1
        for c_idx, cell_text in enumerate(row):
            use_font = font_body_bold if c_idx in (0, 4, 6, num_cols - 1) else (font_code if c_idx == 2 else font_body)
            lines = wrap_text_to_width(cell_text, use_font, col_widths[c_idx] - pad_x * 2, probe_draw)
            wrapped_cells.append(lines)
            if len(lines) > max_lines:
                max_lines = len(lines)
        wrapped_rows.append(wrapped_cells)
        cell_h = max(62, max_lines * line_h + max(0, max_lines - 1) * line_gap + pad_y * 2)
        row_heights.append(cell_h)

    table_w = sum(col_widths)
    total_w = table_w + outer_pad * 2
    total_h = outer_pad + title_h + header_h + sum(row_heights) + footer_h + outer_pad

    img = Image.new("RGB", (total_w, total_h), "#f8fafc")
    draw = ImageDraw.Draw(img)

    x0 = outer_pad
    y0 = outer_pad

    # Outer table card shadow/border
    draw.rounded_rectangle(
        [x0 - 1, y0 - 1, x0 + table_w + 1, y0 + title_h + header_h + sum(row_heights) + footer_h + 1],
        radius=12,
        fill="#ffffff",
        outline="#cbd5e1",
        width=2,
    )

    # Top title banner
    period_label = headers[0] if headers else "最新返利活动"
    draw.rounded_rectangle(
        [x0, y0, x0 + table_w, y0 + title_h + 12],
        radius=10,
        fill="#0f172a",
    )
    draw.rectangle([x0, y0 + title_h - 4, x0 + table_w, y0 + title_h + 12], fill="#0f172a")
    banner_title = f"KirinBonus.com · {period_label}返现汇总一览"
    draw.text((x0 + 20, y0 + title_h // 2), banner_title, font=font_title, fill="#ffffff", anchor="lm")
    draw.text(
        (x0 + table_w - 20, y0 + title_h // 2),
        f"更新日期：{today_str}",
        font=font_footer,
        fill="#cbd5e1",
        anchor="rm",
    )

    # Column header row (clean sage green inspired by the source sheet)
    hy = y0 + title_h
    draw.rectangle([x0, hy, x0 + table_w, hy + header_h], fill="#d4ecc2")
    cx = x0
    for c_idx, h_text in enumerate(headers):
        cw = col_widths[c_idx]
        if c_idx > 0:
            draw.line([(cx, hy), (cx, hy + header_h)], fill="#b5d49f", width=1)
        color = "#dc2626" if c_idx == 0 else "#0f172a"
        draw.text((cx + cw / 2, hy + header_h / 2), h_text, font=font_header, fill=color, anchor="mm")
        cx += cw
    draw.line([(x0, hy + header_h), (x0 + table_w, hy + header_h)], fill="#9ec287", width=2)

    # Data rows
    ry = hy + header_h
    for r_idx, (wrapped_cells, rh) in enumerate(zip(wrapped_rows, row_heights)):
        bg = "#ffffff" if r_idx % 2 == 0 else "#f8fafc"
        draw.rectangle([x0, ry, x0 + table_w, ry + rh], fill=bg)
        cx = x0
        for c_idx, lines in enumerate(wrapped_cells):
            cw = col_widths[c_idx]
            if c_idx > 0:
                draw.line([(cx, ry), (cx, ry + rh)], fill="#e2e8f0", width=1)

            # Subtle tint for total HKD column
            if c_idx == num_cols - 1:
                draw.rectangle([cx + 1, ry + 1, cx + cw - 1, ry + rh - 1], fill="#fff1f2" if r_idx % 2 == 0 else "#ffe4e6")

            if c_idx == 0:
                use_font = font_body_bold
                text_color = "#0f172a"
                align = "center"
            elif c_idx == 2:
                use_font = font_code
                is_placeholder = lines[0] in {"联系主包获取", "链接注册"}
                text_color = "#475569" if is_placeholder else "#1d4ed8"
                align = "center"
            elif c_idx in (4, 6):
                use_font = font_body_bold
                text_color = "#0f766e" if c_idx == 6 else "#1e293b"
                align = "center"
            elif c_idx == num_cols - 1:
                use_font = font_body_bold
                text_color = "#dc2626"
                align = "center"
            elif c_idx in (3, 5, 7) and any(re.match(r"^\d+、", ln) for ln in lines):
                use_font = font_body
                text_color = "#334155"
                align = "left"
            else:
                use_font = font_body
                text_color = "#334155"
                align = "center"

            block_h = len(lines) * line_h + max(0, len(lines) - 1) * line_gap
            ty = ry + (rh - block_h) / 2 + line_h / 2
            for line in lines:
                if align == "left":
                    draw.text((cx + pad_x, ty), line, font=use_font, fill=text_color, anchor="lm")
                else:
                    draw.text((cx + cw / 2, ty), line, font=use_font, fill=text_color, anchor="mm")
                ty += line_h + line_gap

            cx += cw
        draw.line([(x0, ry + rh), (x0 + table_w, ry + rh)], fill="#e2e8f0", width=1)
        ry += rh

    # Footer bar (inset inside outer border)
    draw.rectangle([x0 + 1, ry, x0 + table_w - 1, ry + footer_h - 10], fill="#f1f5f9")
    draw.rounded_rectangle([x0 + 1, ry + footer_h - 20, x0 + table_w - 1, ry + footer_h - 1], radius=10, fill="#f1f5f9")
    draw.line([(x0 + 1, ry), (x0 + table_w - 1, ry)], fill="#e2e8f0", width=1)
    footer_note = "KirinBonus.com · 入金前请务必核对专属邀请码 · 活动福利及返现条件以各平台与主包最新通知为准"
    draw.text((x0 + table_w / 2, ry + footer_h / 2), footer_note, font=font_footer, fill="#64748b", anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)
    return img.size


def write_activity_data_js(headers: list[str], rows: list[list[str]], out_path: Path, today_str: str, source_name: str) -> None:
    payload = {
        "title": headers[0] if headers else "最新返利活动",
        "updatedAt": today_str,
        "sourceFile": source_name,
        "columns": headers,
        "rows": rows,
    }
    js_content = (
        "/**\n"
        " * 自动生成自 " + source_name + "（请勿手动修改）\n"
        " * 更新命令：python scripts/sync_excel.py --sync-site\n"
        " */\n"
        "window.ACTIVITY_TABLE = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    )
    out_path.write_text(js_content, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate activity-data.js and summary PNG from Excel.")
    parser.add_argument("--xlsx", default=str(DEFAULT_XLSX), help="Path to source .xlsx file")
    parser.add_argument("--out-js", default=str(DEFAULT_DATA_JS), help="Output JS data file path")
    parser.add_argument("--out-png", default=str(DEFAULT_PNG), help="Output PNG image path")
    parser.add_argument("--sync-site", action="store_true", help="Also run sync_seo_html.mjs --bump-version --update-sitemap")
    args = parser.parse_args()

    xlsx_path = Path(args.xlsx)
    table = read_xlsx_rows(xlsx_path)
    if len(table) < 2:
        raise ValueError("Excel table must have a header row and at least one data row.")

    headers, rows = table[0], table[1:]
    now_utc8 = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
    today_str = now_utc8.strftime("%Y-%m-%d")

    write_activity_data_js(headers, rows, Path(args.out_js), today_str, xlsx_path.name)
    w, h = render_table_png(headers, rows, Path(args.out_png), today_str)
    print(f"Generated {args.out_js} ({len(rows)} rows, {len(headers)} columns)")
    print(f"Generated {args.out_png} ({w}x{h})")

    if args.sync_site:
        subprocess.run(
            ["node", str(ROOT / "scripts" / "sync_seo_html.mjs"), "--bump-version", "--update-sitemap"],
            cwd=ROOT,
            check=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
