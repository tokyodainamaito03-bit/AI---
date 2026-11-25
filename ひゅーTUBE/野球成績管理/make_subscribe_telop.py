"""
「チャンネル登録お願いします」動きつきテロップ生成スクリプト
PILでフレームを1枚ずつ描画し、ffmpegで透過動画（アルファチャンネル付き）に書き出す。
Filmoraにそのままドラッグ&ドロップすれば、動きのついたテロップとして使える。

出力:
  テロップ画像/チャンネル登録テロップ/subscribe_telop.mov   (ProRes4444, 透過)
  テロップ画像/チャンネル登録テロップ/subscribe_telop.webm  (VP9, 透過・予備)
"""

import os
import math
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "..", "テロップ画像", "チャンネル登録テロップ")
FRAME_DIR = os.path.join(OUT_DIR, "_frames")
os.makedirs(FRAME_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\YuGothB.ttc"

NAVY      = (26, 34, 56, 255)
GOLD      = (214, 160, 70, 255)
GOLD_LT   = (235, 198, 130, 255)
RED       = (176, 42, 42, 255)
WHITE     = (255, 245, 230, 255)

FPS = 30
DURATION_SEC = 3.2
TOTAL_FRAMES = int(FPS * DURATION_SEC)

# タイムライン（フレーム番号）
IN_END     = int(FPS * 0.5)    # 登場アニメーション終了
HOLD_END   = int(FPS * 2.5)    # 静止表示終了
OUT_END    = TOTAL_FRAMES       # フェードアウト終了

W, H = 760, 220
SCALE = 2


def ease_out_back(t: float) -> float:
    """オーバーシュート（弾むような）イージング"""
    c1 = 1.70158
    c3 = c1 + 1
    t = max(0.0, min(1.0, t))
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def draw_frame(i: int) -> Image.Image:
    Wc, Hc = W * SCALE, H * SCALE
    img = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = Wc / 2, Hc / 2

    # ---- スケール・不透明度（登場／静止／退場） ----
    if i < IN_END:
        scale = ease_out_back(i / IN_END)
        alpha = 255
    elif i < HOLD_END:
        scale = 1.0
        alpha = 255
    else:
        fade_t = (i - HOLD_END) / max(1, (OUT_END - HOLD_END))
        scale = 1.0
        alpha = int(255 * (1 - fade_t))
    scale = max(0.01, scale)

    # ---- ベルアイコンの揺れ（常時） ----
    bell_wobble = math.sin(i / FPS * 2 * math.pi * 2.0) * 10  # 度

    layer = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(layer)

    # バッジ本体
    bw, bh = 620 * SCALE, 150 * SCALE
    bx0, by0 = cx - bw / 2, cy - bh / 2
    bx1, by1 = cx + bw / 2, cy + bh / 2
    ldraw.rounded_rectangle([bx0, by0, bx1, by1], radius=30 * SCALE, fill=NAVY,
                             outline=GOLD, width=5 * SCALE)

    # テキスト
    f_main = ImageFont.truetype(FONT_BOLD, 46 * SCALE)
    f_sub = ImageFont.truetype(FONT_BOLD, 22 * SCALE)
    text1 = "チャンネル登録"
    text2 = "お願いします！"
    bbox1 = ldraw.textbbox((0, 0), text1, font=f_main)
    w1, h1 = bbox1[2] - bbox1[0], bbox1[3] - bbox1[1]
    tx = cx + 50 * SCALE - w1 / 2
    ty = cy - h1 / 2 - 28 * SCALE
    ldraw.text((tx - bbox1[0], ty - bbox1[1]), text1, font=f_main, fill=WHITE)

    bbox2 = ldraw.textbbox((0, 0), text2, font=f_main)
    w2, h2 = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]
    tx2 = cx + 50 * SCALE - w2 / 2
    ty2 = cy - h2 / 2 + 28 * SCALE
    ldraw.text((tx2 - bbox2[0], ty2 - bbox2[1]), text2, font=f_main, fill=GOLD_LT)

    # ベルアイコン（左側、シンプルな丸+三角で表現し回転させる）
    bell_cx, bell_cy = cx - 230 * SCALE, cy
    bell_img = Image.new("RGBA", (160 * SCALE, 160 * SCALE), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bell_img)
    bcx, bcy = 80 * SCALE, 80 * SCALE
    # ベル本体（台形っぽい丸み）
    bdraw.pieslice([bcx - 45 * SCALE, bcy - 50 * SCALE, bcx + 45 * SCALE, bcy + 40 * SCALE],
                   180, 360, fill=GOLD)
    bdraw.rectangle([bcx - 45 * SCALE, bcy - 10 * SCALE, bcx + 45 * SCALE, bcy + 25 * SCALE],
                     fill=GOLD)
    bdraw.rounded_rectangle([bcx - 55 * SCALE, bcy + 25 * SCALE, bcx + 55 * SCALE, bcy + 40 * SCALE],
                             radius=6 * SCALE, fill=GOLD_LT)
    bdraw.ellipse([bcx - 10 * SCALE, bcy + 42 * SCALE, bcx + 10 * SCALE, bcy + 60 * SCALE],
                   fill=RED)
    bell_img = bell_img.rotate(bell_wobble, center=(bcx, bcy), resample=Image.BICUBIC)
    layer.alpha_composite(bell_img, (int(bell_cx - 80 * SCALE), int(bell_cy - 80 * SCALE)))

    # ---- スケール適用して合成 ----
    new_w, new_h = max(1, int(Wc * scale)), max(1, int(Hc * scale))
    scaled = layer.resize((new_w, new_h), Image.LANCZOS)
    paste_x = int(cx - new_w / 2)
    paste_y = int(cy - new_h / 2)

    base = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    base.alpha_composite(scaled, (paste_x, paste_y))

    if alpha < 255:
        r, g, b, a = base.split()
        a = a.point(lambda p: int(p * alpha / 255))
        base = Image.merge("RGBA", (r, g, b, a))

    return base.resize((W, H), Image.LANCZOS)


def render_frames():
    for i in range(TOTAL_FRAMES):
        frame = draw_frame(i)
        frame.save(os.path.join(FRAME_DIR, f"f_{i:04d}.png"))
    print(f"フレーム生成完了: {TOTAL_FRAMES}枚")


def encode():
    pattern = os.path.join(FRAME_DIR, "f_%04d.png")

    mov_path = os.path.join(OUT_DIR, "subscribe_telop.mov")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", pattern,
        "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
        mov_path
    ], check=True)
    print(f"作成: {mov_path}")

    webm_path = os.path.join(OUT_DIR, "subscribe_telop.webm")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", pattern,
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "28",
        webm_path
    ], check=True)
    print(f"作成: {webm_path}")


def main():
    render_frames()
    encode()
    shutil.rmtree(FRAME_DIR, ignore_errors=True)
    print("完了！")


if __name__ == "__main__":
    main()
