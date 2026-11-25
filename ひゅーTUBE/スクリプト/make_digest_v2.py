"""
ダイジェスト自動生成スクリプト v2（スコアボード解析版）
画面左下のスコアボードを読み取り、次の場面を見どころとして抽出する
  - ONESHOTの得点（スコアの左側の数字が増えた瞬間）
  - 守備（表）でのアウト奪取（赤丸のアウトカウントが増えた瞬間）
抽出した場面は一覧表示し、入れる番号を選んでダイジェストを作る
"""

import os
import re
import sys
import subprocess

import cv2
import numpy as np

# ===== ROI設定（1920x1080基準・スコアボードの座標） =====
SCORE_ROI  = (80, 895, 155, 965)    # x1, y1, x2, y2 : ONESHOT側（左）の得点の数字
OUTS_ROI   = (40, 970, 300, 1045)   # 赤い「O」と赤丸（アウト）の部分
INNING_ROI = (100, 755, 150, 825)   # 「1回表」のイニング数字の部分（色で表裏を判定）

# ===== その他設定 =====
SAMPLE_SEC     = 1.0    # 何秒ごとに解析するか
STABLE_COUNT   = 2      # 何回連続で同じ値なら確定とみなすか
MIN_DOT_AREA   = 150    # 赤丸とみなす最小面積(px)
INNING_MIN_PX  = 200    # イニング数字の色とみなす最小ピクセル数
SAME_DIGIT_IOU = 0.6    # 数字の形がこの類似度以上なら同じ数字とみなす
SCORE_CONFIRM  = 3      # 得点表示の変化が何サンプル続いたら確定とみなすか
SCORE_HOLD_SEC = 15     # 得点後、この秒数のあいだ新しい数字が保たれていなければ誤検出とみなす
SCORE_HOLD_RATE = 0.8   # 上の間に新しい数字と一致するサンプルの割合の下限
SCORE_BEFORE   = 8.0    # 得点シーン: 何秒前から
SCORE_AFTER    = 4.0    # 得点シーン: 何秒後まで
OUT_BEFORE     = 6.0    # アウトシーン: 何秒前から
OUT_AFTER      = 3.0    # アウトシーン: 何秒後まで


def count_outs(frame):
    """(アウト数, スコアボード表示中か) を返す。赤丸の数を数え、先頭の赤い「O」は除く"""
    x1, y1, x2, y2 = OUTS_ROI
    roi = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    m1 = cv2.inRange(hsv, (0, 150, 150), (10, 255, 255))
    m2 = cv2.inRange(hsv, (170, 150, 150), (180, 255, 255))
    mask = cv2.bitwise_or(m1, m2)
    n, _labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    blobs = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= MIN_DOT_AREA]
    return max(0, len(blobs) - 1), len(blobs) >= 1


def digit_signature(frame):
    """ONESHOT得点の数字の形（白い部分）を小さな2値画像にして返す。数字は読まず形の変化だけを見る"""
    x1, y1, x2, y2 = SCORE_ROI
    hsv = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 0, 225), (180, 45, 255))
    return cv2.resize(mask, (24, 32), interpolation=cv2.INTER_AREA) > 127


def same_digit(a, b) -> bool:
    union = np.logical_or(a, b).sum()
    if union == 0:
        return True
    return np.logical_and(a, b).sum() / union >= SAME_DIGIT_IOU


def read_half(frame) -> str:
    """イニング数字の色で表裏を判定する。青＝表（相手の攻撃）／茶＝裏（ONESHOTの攻撃）"""
    x1, y1, x2, y2 = INNING_ROI
    hsv = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    blue = int(cv2.inRange(hsv, (100, 150, 120), (130, 255, 255)).sum() // 255)
    brown = int(cv2.inRange(hsv, (8, 120, 90), (25, 255, 230)).sum() // 255)
    if blue >= INNING_MIN_PX and blue > brown:
        return "表"
    if brown >= INNING_MIN_PX and brown > blue:
        return "裏"
    return "不明"


def frame_at(cap, sec):
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, sec) * 1000)
    ok, frame = cap.read()
    return frame if ok else None


def fmt(sec: float) -> str:
    return f"{int(sec // 60):02d}:{int(sec % 60):02d}"


def analyze(video_path: str):
    """動画を解析してイベント一覧を返す。 [(時刻, 種別, 説明), ...]"""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total / fps
    step = max(1, int(round(fps * SAMPLE_SEC)))

    samples = []   # (sec, score, outs)
    idx = 0
    while idx < total:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok:
                outs, present = count_outs(frame)
                samples.append((idx / fps, digit_signature(frame), outs, present))
        idx += 1

    events = []

    # --- 得点（ONESHOT側の数字の形が変わった瞬間。得点は増えるだけなので変化＝得点） ---
    stable, cand, cand_n, score_times = None, None, 0, []
    for sec, sig, _outs, present in samples:
        if not present:
            continue   # スコアボードが出ていない場面（広告・タイトルなど）
        if stable is None:
            stable = sig
            continue
        if same_digit(sig, stable):
            cand, cand_n = None, 0
            continue
        if cand is not None and same_digit(sig, cand):
            cand_n += 1
        else:
            cand, cand_n = sig, 1
        if cand_n == SCORE_CONFIRM:
            t = sec - (SCORE_CONFIRM - 1) * SAMPLE_SEC
            after = [g for (u, g, _o, pr) in samples if t <= u <= t + SCORE_HOLD_SEC and pr]
            held = sum(same_digit(g, cand) for g in after) / len(after) if after else 0.0
            if held >= SCORE_HOLD_RATE:
                score_times.append(t)
                stable = cand   # 一時的なテロップ等は基準にしない（保たれた場合のみ更新）
            cand, cand_n = None, 0


    # --- アウト（赤丸が増えた瞬間／2→0 は3アウト目） ---
    stable_outs, cand, cand_n = None, None, 0
    for sec, _sig, outs, _present in samples:
        if outs == cand:
            cand_n += 1
        else:
            cand, cand_n = outs, 1
        if cand_n == STABLE_COUNT and cand != stable_outs:
            t = sec - (STABLE_COUNT - 1) * SAMPLE_SEC
            if stable_outs is not None:
                if cand == stable_outs + 1:   # 0→3 などの飛びは誤検出とみなして除外
                    events.append((t, "アウト", f"アウト {stable_outs}→{cand}"))
                elif stable_outs == 2 and cand == 0:
                    events.append((t, "アウト", "アウト 2→0（3アウト目・チェンジ）"))
            stable_outs = cand

    # --- アウトの表裏を判定（表＝ONESHOTの守備。裏はONESHOTの攻撃なので除外） ---
    for i, t in enumerate(score_times, 1):
        frame = frame_at(cap, t + 1.0)
        half = read_half(frame) if frame is not None else "不明"
        if half != "表":   # 得点は ONESHOT の攻撃中（裏）のみ
            events.append((t, "得点", f"ONESHOT得点表示が変化［{half}］"))

    checked = []
    for t, kind, desc in events:
        if kind != "アウト":
            checked.append((t, kind, desc))
            continue
        probe = t - 2.0 if "チェンジ" in desc else t + 1.0
        frame = frame_at(cap, probe)
        half = read_half(frame) if frame is not None else "不明"
        if half == "裏":
            continue   # ONESHOTの攻撃中のアウトは除外
        checked.append((t, kind, f"{desc}［{half}］"))
    cap.release()

    checked.sort(key=lambda e: e[0])
    return checked, duration


def merge_segments(segs):
    segs = sorted(segs)
    merged = [list(segs[0])]
    for s, e in segs[1:]:
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged


def build_digest(video_path: str, segments, out_path: str):
    parts, inputs = [], []
    for i, (s, e) in enumerate(segments):
        parts.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}]")
        parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
        inputs.append(f"[v{i}][a{i}]")
    fc = ";".join(parts) + f";{''.join(inputs)}concat=n={len(segments)}:v=1:a=1[outv][outa]"
    subprocess.run(
        ["ffmpeg", "-y", "-i", video_path, "-filter_complex", fc,
         "-map", "[outv]", "-map", "[outa]",
         "-c:v", "libx264", "-c:a", "aac", out_path],
        check=True)


def main():
    print("===== ダイジェスト自動生成 v2（スコアボード解析版） =====")
    print()
    video_path = input("動画ファイルのパスを入力: ").strip().strip('"')
    if not os.path.isfile(video_path):
        print(f"[エラー] ファイルが見つかりません: {video_path}")
        sys.exit(1)

    print("スコアボードを解析中...")
    events, duration = analyze(video_path)
    if not events:
        print("[エラー] 場面を検出できませんでした。")
        sys.exit(1)

    print(f"検出した場面 {len(events)}件:")
    for i, (t, kind, desc) in enumerate(events, 1):
        print(f"  {i:2d}. {fmt(t)} ({t:.0f}s)  [{kind}] {desc}")

    raw = input("入れる番号をカンマ区切りで入力（未入力で全部 / q で終了）: ").strip()
    if raw.lower() == "q":
        return
    if raw:
        chosen = [events[int(n) - 1] for n in raw.split(",")]
    else:
        chosen = events

    segs = []
    for t, kind, _desc in chosen:
        before, after = (SCORE_BEFORE, SCORE_AFTER) if kind == "得点" else (OUT_BEFORE, OUT_AFTER)
        segs.append((max(0.0, t - before), min(duration, t + after)))
    segs = merge_segments(segs)

    base, _ext = os.path.splitext(video_path)
    out_path = f"{base}_ダイジェストv2.mp4"
    print(f"ダイジェストを生成中...（{len(segs)}シーン）")
    build_digest(video_path, segs, out_path)
    print(f"完了！ → {out_path}")


if __name__ == "__main__":
    main()
