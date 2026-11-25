"""
グローブサイズ早見表（インチ→cm換算／ポジション別）の
透過PNGテロップ画像を2枚生成するスクリプト
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "テロップ画像"
)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\YuGothB.ttc"
FONT_REG  = r"C:\Windows\Fonts\YuGothM.ttc"

# ===== 配色（革×ステッチをイメージした配色） =====
COL_HEADER_BG = (90, 54, 30, 235)      # 濃いブラウン（ヘッダー行）
COL_ROW_BG_A  = (255, 250, 240, 225)   # アイボリー（偶数行）
COL_ROW_BG_B  = (240, 227, 200, 225)   # 少し濃いアイボリー（奇数行）
COL_BORDER    = (90, 54, 30, 255)
COL_TEXT_DARK = (60, 38, 20, 255)
COL_TEXT_LIGHT= (255, 245, 230, 255)
COL_TITLE_BG  = (176, 98, 32, 240)     # アンバー（タイトル帯）

SCALE = 2  # 2倍の解像度で描いてから縮小（アンチエイリアス用）


def draw_table(title, headers, rows, col_ratios, out_path,
               base_width=1000, row_h=64, header_h=72, title_h=76):
    width = base_width
    height = title_h + header_h + row_h * len(rows) + 20
    W, H = width * SCALE, height * SCALE

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(FONT_BOLD, 34 * SCALE)
    f_head  = ImageFont.truetype(FONT_BOLD, 26 * SCALE)
    f_cell  = ImageFont.truetype(FONT_REG, 25 * SCALE)

    radius = 18 * SCALE
    pad = 0

    def rounded(xy, fill, top_only=False):
        if top_only:
            x0, y0, x1, y1 = xy
            draw.rectangle([x0, y0 + radius, x1, y1], fill=fill)
            draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)
            draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)
            draw.rectangle([x0 + radius, y0, x1 - radius, y0 + radius], fill=fill)
        else:
            draw.rounded_rectangle(xy, radius=radius, fill=fill)

    y = pad
    # タイトル帯
    rounded([0, y, W, y + title_h * SCALE], COL_TITLE_BG, top_only=True)
    bbox = draw.textbbox((0, 0), title, font=f_title)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((W - tw) / 2, y + (title_h * SCALE - th) / 2 - bbox[1]),
              title, font=f_title, fill=COL_TEXT_LIGHT)
    y += title_h * SCALE

    col_widths = [int(W * r) for r in col_ratios]
    col_widths[-1] = W - sum(col_widths[:-1])

    # ヘッダー行
    draw.rectangle([0, y, W, y + header_h * SCALE], fill=COL_HEADER_BG)
    x = 0
    for text, cw in zip(headers, col_widths):
        bbox = draw.textbbox((0, 0), text, font=f_head)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((x + (cw - tw) / 2, y + (header_h * SCALE - th) / 2 - bbox[1]),
                   text, font=f_head, fill=COL_TEXT_LIGHT)
        x += cw
    y += header_h * SCALE

    # データ行
    for i, row in enumerate(rows):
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

    # 外枠
    draw.rounded_rectangle([2, 2, W - 2, H - 2], radius=radius, outline=COL_BORDER,
                            width=4 * SCALE)

    img = img.resize((width, height), Image.LANCZOS)
    img.save(out_path)
    print(f"作成: {out_path}  ({width}x{height})")


def main():
    draw_table(
        title="グローブサイズ早見表",
        headers=["サイズ表記", "cm換算", "主な用途"],
        rows=[
            ["10.5インチ", "約26.7cm", "少年用・小さめ内野手用"],
            ["11.0インチ", "約27.9cm", "内野手用（セカンド・ショート）"],
            ["11.25インチ", "約28.6cm", "内野手用の標準サイズ"],
            ["11.5インチ", "約29.2cm", "内野手〜投手用"],
            ["11.75インチ", "約29.8cm", "投手用の標準サイズ"],
            ["12.0〜12.25インチ", "約30.5〜31.1cm", "投手〜外野手用"],
            ["12.5〜13インチ", "約31.8〜33.0cm", "外野手用"],
            ["13.5インチ", "約34.3cm", "外野手用（大きめ）"],
        ],
        col_ratios=[0.32, 0.30, 0.38],
        out_path=os.path.join(OUT_DIR, "グローブサイズ早見表.png"),
        base_width=1080, row_h=62, header_h=70, title_h=76,
    )

    draw_table(
        title="ポジション別サイズの目安",
        headers=["ポジション", "インチ", "cm換算"],
        rows=[
            ["セカンド・ショート", "11.0〜11.25インチ", "約27.9〜28.6cm"],
            ["サード", "11.5〜12.0インチ", "約29.2〜30.5cm"],
            ["投手", "11.75〜12.25インチ", "約29.8〜31.1cm"],
            ["外野手", "12.25〜12.75インチ", "約31.1〜32.4cm"],
        ],
        col_ratios=[0.34, 0.36, 0.30],
        out_path=os.path.join(OUT_DIR, "ポジション別サイズ早見表.png"),
        base_width=1080, row_h=70, header_h=70, title_h=76,
    )


if __name__ == "__main__":
    main()
