"""
試合動画用テロップ素材の生成スクリプト
  1. 三振・四球の演出テロップ（Filmora側でアニメーション効果をかける前提の静止画）
  2. 常時表示用スコアボードパーツ
     - 回数表示（1回表〜9回裏、計18枚）
     - アウトカウント表示（0/1/2アウト、計3枚）
配色はこれまでのテロップ画像（サイズ表・価格表）と統一（ネイビー×レッド×ゴールド、革のイメージ）。
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "テロップ画像"
)
STRIKE_DIR = os.path.join(OUT_DIR, "三振・四球")
SCORE_DIR = os.path.join(OUT_DIR, "スコアボードパーツ")
os.makedirs(STRIKE_DIR, exist_ok=True)
os.makedirs(SCORE_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\YuGothB.ttc"
FONT_REG  = r"C:\Windows\Fonts\YuGothM.ttc"

# ===== 共通配色（既存テロップと統一） =====
NAVY      = (26, 34, 56, 255)       # ユニフォームのネイビー
RED       = (176, 42, 42, 255)      # アクセントのレッド
GOLD      = (214, 160, 70, 255)     # アクセントのゴールド
GOLD_LT   = (235, 198, 130, 255)
BROWN_HDR = (90, 54, 30, 235)       # 革のブラウン（テーブル系と共通）
AMBER     = (176, 98, 32, 240)
IVORY     = (255, 250, 240, 230)
WHITE     = (255, 245, 230, 255)
TEXT_DARK = (60, 38, 20, 255)

SCALE = 2


def _font(path, size):
    return ImageFont.truetype(path, size * SCALE)


def _center_text(draw, cx, cy, text, font, fill, stroke_width=0, stroke_fill=None):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - w / 2 - bbox[0], cy - h / 2 - bbox[1]), text, font=font,
               fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)


# =====================================================================
# 1. 三振・四球テロップ
# =====================================================================

def _burst_rays(draw, cx, cy, r_in, r_out, n, color, width):
    for i in range(n):
        a = (2 * math.pi / n) * i
        x1, y1 = cx + r_in * math.cos(a), cy + r_in * math.sin(a)
        x2, y2 = cx + r_out * math.cos(a), cy + r_out * math.sin(a)
        draw.line([x1, y1, x2, y2], fill=color, width=width)


def draw_strikeout():
    W, H = 900 * SCALE, 560 * SCALE
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2 - 10 * SCALE

    # 爆発風の放射ライン（インパクト演出）
    _burst_rays(draw, cx, cy, 120 * SCALE, 260 * SCALE, 24, (*RED[:3], 120), 5 * SCALE)
    _burst_rays(draw, cx, cy, 100 * SCALE, 210 * SCALE, 24, (*GOLD[:3], 160), 8 * SCALE)

    # 中央バッジ（角丸長方形）
    bw, bh = 620 * SCALE, 230 * SCALE
    bx0, by0 = cx - bw / 2, cy - bh / 2
    bx1, by1 = cx + bw / 2, cy + bh / 2
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=24 * SCALE, fill=NAVY,
                            outline=GOLD, width=6 * SCALE)

    f_main = _font(FONT_BOLD, 120)
    f_sub = _font(FONT_BOLD, 34)
    _center_text(draw, cx, cy - 18 * SCALE, "三振", f_main, WHITE,
                 stroke_width=4 * SCALE, stroke_fill=RED)
    _center_text(draw, cx, cy + 78 * SCALE, "S T R I K E O U T", f_sub, GOLD_LT)

    img = img.resize((W // SCALE, H // SCALE), Image.LANCZOS)
    path = os.path.join(STRIKE_DIR, "三振.png")
    img.save(path)
    print(f"作成: {path}")


def draw_walk():
    W, H = 900 * SCALE, 560 * SCALE
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2 - 10 * SCALE

    # 四球は三振より落ち着いたトーン（放射は細め・本数少なめ）
    _burst_rays(draw, cx, cy, 130 * SCALE, 230 * SCALE, 16, (*GOLD[:3], 140), 5 * SCALE)

    bw, bh = 620 * SCALE, 230 * SCALE
    bx0, by0 = cx - bw / 2, cy - bh / 2
    bx1, by1 = cx + bw / 2, cy + bh / 2
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=24 * SCALE, fill=NAVY,
                            outline=GOLD_LT, width=6 * SCALE)

    f_main = _font(FONT_BOLD, 120)
    f_sub = _font(FONT_BOLD, 34)
    _center_text(draw, cx, cy - 18 * SCALE, "四球", f_main, WHITE,
                 stroke_width=4 * SCALE, stroke_fill=NAVY)
    _center_text(draw, cx, cy + 78 * SCALE, "B A S E   O N   B A L L S", f_sub, GOLD_LT)

    img = img.resize((W // SCALE, H // SCALE), Image.LANCZOS)
    path = os.path.join(STRIKE_DIR, "四球.png")
    img.save(path)
    print(f"作成: {path}")


# =====================================================================
# 2. 常時表示用スコアボードパーツ
# =====================================================================

def draw_inning_badge(num: int, half: str):
    """half: '表' or '裏'。表=青、裏=茶（元のスコアボードと同じ配色ルールを踏襲）"""
    W, H = 300 * SCALE, 130 * SCALE
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    half_color = (60, 110, 200, 255) if half == "表" else BROWN_HDR
    radius = 20 * SCALE

    draw.rounded_rectangle([2, 2, W - 2, H - 2], radius=radius, fill=NAVY,
                            outline=GOLD, width=4 * SCALE)
    # 左側の色帯（表/裏を一目で区別）
    draw.rounded_rectangle([2, 2, 14 * SCALE, H - 2], radius=radius, fill=half_color)
    draw.rectangle([10 * SCALE, 2, 14 * SCALE, H - 2], fill=half_color)

    f_num = _font(FONT_BOLD, 56)
    f_label = _font(FONT_BOLD, 30)
    label = f"回{half}"

    num_text = str(num)
    bbox_n = draw.textbbox((0, 0), num_text, font=f_num)
    nw = bbox_n[2] - bbox_n[0]
    bbox_l = draw.textbbox((0, 0), label, font=f_label)
    lw = bbox_l[2] - bbox_l[0]

    gap = 10 * SCALE
    total_w = nw + gap + lw
    start_x = (W - total_w) / 2 + 10 * SCALE

    _center_text(draw, start_x + nw / 2, H / 2, num_text, f_num, GOLD_LT)
    _center_text(draw, start_x + nw + gap + lw / 2, H / 2 + 4 * SCALE, label, f_label, WHITE)

    img = img.resize((W // SCALE, H // SCALE), Image.LANCZOS)
    path = os.path.join(SCORE_DIR, f"回表示_{num}回{half}.png")
    img.save(path)
    return path


def draw_out_badge(outs: int):
    """outs: 0, 1, 2 のいずれか"""
    W, H = 260 * SCALE, 100 * SCALE
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    radius = 18 * SCALE
    draw.rounded_rectangle([2, 2, W - 2, H - 2], radius=radius, fill=NAVY,
                            outline=GOLD, width=4 * SCALE)

    f_label = _font(FONT_BOLD, 28)
    label_w = draw.textbbox((0, 0), "OUT", font=f_label)[2]
    label_x = 26 * SCALE
    _center_text(draw, label_x + label_w / 2, H / 2, "OUT", f_label, WHITE)

    # ドット3つ（アウト数ぶん赤く塗る、残りは枠線のみ）
    dot_r = 15 * SCALE
    gap = 14 * SCALE
    dots_start_x = label_x + label_w + 26 * SCALE
    cy = H / 2
    for i in range(3):
        cx_ = dots_start_x + i * (dot_r * 2 + gap) + dot_r
        if i < outs:
            draw.ellipse([cx_ - dot_r, cy - dot_r, cx_ + dot_r, cy + dot_r], fill=RED,
                         outline=GOLD_LT, width=3 * SCALE)
        else:
            draw.ellipse([cx_ - dot_r, cy - dot_r, cx_ + dot_r, cy + dot_r], fill=None,
                         outline=GOLD_LT, width=3 * SCALE)

    img = img.resize((W // SCALE, H // SCALE), Image.LANCZOS)
    path = os.path.join(SCORE_DIR, f"アウトカウント_{outs}アウト.png")
    img.save(path)
    return path


def main():
    draw_strikeout()
    draw_walk()

    count = 0
    for num in range(1, 10):
        for half in ("表", "裏"):
            draw_inning_badge(num, half)
            count += 1
    print(f"回表示: {count}枚作成 → {SCORE_DIR}")

    for outs in (0, 1, 2):
        draw_out_badge(outs)
    print(f"アウトカウント: 3枚作成 → {SCORE_DIR}")


if __name__ == "__main__":
    main()
