"""
日本の主要グラブメーカー 硬式オーダーグラブ 価格比較表の
透過PNGテロップ画像を生成するスクリプト
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "テロップ画像"
)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\YuGothB.ttc"
FONT_REG  = r"C:\Windows\Fonts\YuGothM.ttc"

COL_HEADER_BG = (90, 54, 30, 235)
COL_ROW_BG_A  = (255, 250, 240, 225)
COL_ROW_BG_B  = (240, 227, 200, 225)
COL_ROW_BG_HL = (255, 221, 170, 235)   # グラブワークス行だけ強調
COL_BORDER    = (90, 54, 30, 255)
COL_TEXT_DARK = (60, 38, 20, 255)
COL_TEXT_LIGHT= (255, 245, 230, 255)
COL_TITLE_BG  = (176, 98, 32, 240)

SCALE = 2


def draw_table(title, headers, rows, col_ratios, out_path,
               base_width=1200, row_h=64, header_h=72, title_h=76,
               highlight_rows=()):
    width = base_width
    height = title_h + header_h + row_h * len(rows) + 20
    W, H = width * SCALE, height * SCALE

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(FONT_BOLD, 34 * SCALE)
    f_head  = ImageFont.truetype(FONT_BOLD, 25 * SCALE)
    f_cell  = ImageFont.truetype(FONT_REG, 24 * SCALE)

    radius = 18 * SCALE

    def rounded(xy, fill, top_only=False):
        if top_only:
            x0, y0, x1, y1 = xy
            draw.rectangle([x0, y0 + radius, x1, y1], fill=fill)
            draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)
            draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)
            draw.rectangle([x0 + radius, y0, x1 - radius, y0 + radius], fill=fill)
        else:
            draw.rounded_rectangle(xy, radius=radius, fill=fill)

    y = 0
    rounded([0, y, W, y + title_h * SCALE], COL_TITLE_BG, top_only=True)
    bbox = draw.textbbox((0, 0), title, font=f_title)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((W - tw) / 2, y + (title_h * SCALE - th) / 2 - bbox[1]),
              title, font=f_title, fill=COL_TEXT_LIGHT)
    y += title_h * SCALE

    col_widths = [int(W * r) for r in col_ratios]
    col_widths[-1] = W - sum(col_widths[:-1])

    draw.rectangle([0, y, W, y + header_h * SCALE], fill=COL_HEADER_BG)
    x = 0
    for text, cw in zip(headers, col_widths):
        bbox = draw.textbbox((0, 0), text, font=f_head)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((x + (cw - tw) / 2, y + (header_h * SCALE - th) / 2 - bbox[1]),
                   text, font=f_head, fill=COL_TEXT_LIGHT)
        x += cw
    y += header_h * SCALE

    for i, row in enumerate(rows):
        if i in highlight_rows:
            bg = COL_ROW_BG_HL
        else:
            bg = COL_ROW_BG_A if i % 2 == 0 else COL_ROW_BG_B
        is_last = (i == len(rows) - 1)
        if is_last:
            rounded([0, y, W, y + row_h * SCALE + radius], bg)
            draw.rectangle([0, y, W, y + row_h * SCALE], fill=bg)
        else:
            draw.rectangle([0, y, W, y + row_h * SCALE], fill=bg)
        x = 0
        for text, cw in zip(row, col_widths):
            bbox = draw.textbbox((0, 0), text, font=f_cell)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text((x + (cw - tw) / 2, y + (row_h * SCALE - th) / 2 - bbox[1]),
                       text, font=f_cell, fill=COL_TEXT_DARK)
            x += cw
        y += row_h * SCALE

    draw.rounded_rectangle([2, 2, W - 2, H - 2], radius=radius, outline=COL_BORDER,
                            width=4 * SCALE)

    img = img.resize((width, height), Image.LANCZOS)
    img.save(out_path)
    print(f"作成: {out_path}  ({width}x{height})")


def main():
    draw_table(
        title="硬式オーダーグラブ 価格比較（目安）",
        headers=["メーカー", "価格帯の目安（税込）"],
        rows=[
            ["グラブワークス（参考・1ドル150円換算）", "約15,000〜30,000円"],
            ["ミズノ グローバルエリート", "約50,000〜70,000円"],
            ["久保田スラッガー", "約54,000〜79,000円"],
            ["SSK プロエッジ", "約48,000〜66,000円"],
            ["ローリングス HOH", "約50,000〜64,000円"],
            ["アシックス ゴールドステージ", "約56,000〜66,000円"],
            ["ゼット プロステイタス", "約60,000〜69,000円"],
            ["ハタケヤマ", "約60,000〜76,000円"],
        ],
        col_ratios=[0.56, 0.44],
        out_path=os.path.join(OUT_DIR, "硬式オーダーグラブ価格比較表.png"),
        base_width=1180, row_h=66, header_h=72, title_h=80,
        highlight_rows={0},
    )


if __name__ == "__main__":
    main()
