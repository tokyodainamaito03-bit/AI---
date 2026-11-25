"""
「ひゅーTUBE流 試合動画作成」動画のオープニング用・目次（アジェンダ）画像を生成するスクリプト
既存テロップ（サイズ表・価格表・スコアボード等）と同じ配色（ネイビー×レッド×ゴールド）で統一。
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "テロップ画像"
)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\YuGothB.ttc"
FONT_REG  = r"C:\Windows\Fonts\YuGothM.ttc"

NAVY      = (26, 34, 56, 255)
GOLD      = (214, 160, 70, 255)
GOLD_LT   = (235, 198, 130, 255)
RED       = (176, 42, 42, 255)
WHITE     = (255, 245, 230, 255)
IVORY     = (255, 250, 240, 235)
IVORY_2   = (240, 227, 200, 235)
AMBER     = (176, 98, 32, 240)
TEXT_DARK = (60, 38, 20, 255)

SCALE = 2

AGENDA = [
    ("素材整理", "取り込んだ動画のファイル名のつけ方・整理ルール"),
    ("カット&ペースト", "土台作り（ラフ編集）"),
    ("演出・効果付け", "テロップ入れやトランジションを入れてラフ編集から仕上げる"),
    ("見どころ編集", "見どころの追加編集で動画の魅力を更にアップ"),
    ("書き出し〜投稿", "書き出しから投稿するところまで"),
]


def main():
    W, H = 1280, 900
    Wc, Hc = W * SCALE, H * SCALE
    img = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_title = ImageFont.truetype(FONT_BOLD, 52 * SCALE)
    f_num = ImageFont.truetype(FONT_BOLD, 54 * SCALE)
    f_item = ImageFont.truetype(FONT_BOLD, 38 * SCALE)
    f_desc = ImageFont.truetype(FONT_REG, 24 * SCALE)

    radius = 24 * SCALE
    title_h = 110 * SCALE
    body_top = title_h

    # ---- 背景（角丸四角の中にタイトル帯＋本体を描く。マスクで角丸にクリップ） ----
    bg = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    bgdraw = ImageDraw.Draw(bg)
    bgdraw.rectangle([0, 0, Wc, title_h], fill=AMBER)
    bgdraw.rectangle([0, title_h, Wc, Hc], fill=NAVY)

    mask = Image.new("L", (Wc, Hc), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, Wc, Hc], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)
    draw = ImageDraw.Draw(img)

    title_text = "今回紹介する流れ"
    bbox = draw.textbbox((0, 0), title_text, font=f_title)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((Wc - tw) / 2 - bbox[0], (title_h - th) / 2 - bbox[1]), title_text,
               font=f_title, fill=WHITE)

    # ---- 外枠（ゴールドの縁取り） ----
    draw.rounded_rectangle([2, 2, Wc - 2, Hc - 2], radius=radius, outline=GOLD,
                            width=5 * SCALE)

    # ---- 各項目を矢印でつなぐロードマップ風レイアウト ----
    n = len(AGENDA)
    margin_x = 70 * SCALE
    row_h = (Hc - body_top - 60 * SCALE) / n
    circle_r = 46 * SCALE
    circle_cx = margin_x + circle_r

    for i, (title, desc) in enumerate(AGENDA):
        cy = body_top + 30 * SCALE + row_h * i + row_h / 2

        # 番号サークル
        draw.ellipse([circle_cx - circle_r, cy - circle_r, circle_cx + circle_r, cy + circle_r],
                     fill=RED, outline=GOLD_LT, width=4 * SCALE)
        num_text = str(i + 1)
        nb = draw.textbbox((0, 0), num_text, font=f_num)
        nw, nh = nb[2] - nb[0], nb[3] - nb[1]
        draw.text((circle_cx - nw / 2 - nb[0], cy - nh / 2 - nb[1]), num_text,
                   font=f_num, fill=WHITE)

        # 次の番号への縦の接続線
        if i < n - 1:
            next_cy = body_top + 30 * SCALE + row_h * (i + 1) + row_h / 2
            draw.line([circle_cx, cy + circle_r + 6 * SCALE,
                       circle_cx, next_cy - circle_r - 6 * SCALE],
                      fill=GOLD, width=4 * SCALE)

        # カード（項目タイトル＋説明）
        card_x0 = circle_cx + circle_r + 36 * SCALE
        card_x1 = Wc - margin_x
        card_h = row_h * 0.72
        card_y0 = cy - card_h / 2
        card_y1 = cy + card_h / 2
        fill_c = IVORY if i % 2 == 0 else IVORY_2
        draw.rounded_rectangle([card_x0, card_y0, card_x1, card_y1], radius=16 * SCALE,
                                fill=fill_c, outline=GOLD, width=3 * SCALE)

        text_x = card_x0 + 36 * SCALE
        tb = draw.textbbox((0, 0), title, font=f_item)
        th2 = tb[3] - tb[1]
        draw.text((text_x - tb[0], cy - card_h / 2 + 18 * SCALE - tb[1]), title,
                   font=f_item, fill=TEXT_DARK)

        db = draw.textbbox((0, 0), desc, font=f_desc)
        draw.text((text_x - db[0], cy + card_h / 2 - 20 * SCALE * 2), desc,
                   font=f_desc, fill=(90, 70, 50, 255))

    img = img.resize((W, H), Image.LANCZOS)
    path = os.path.join(OUT_DIR, "動画構成_目次.png")
    img.save(path)
    print(f"作成: {path}")


if __name__ == "__main__":
    main()
