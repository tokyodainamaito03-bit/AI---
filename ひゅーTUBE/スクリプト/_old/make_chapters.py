"""
YouTubeチャプター自動生成スクリプト
make_digest_v2.py のスコアボード解析（表裏の色判定・得点検出）を再利用し、
  - 各回の開始時刻（「n回表」「n回裏」）
  - 得点が入った時刻
を検出して、YouTube概要欄に貼れるチャプター形式のテキストを出力する。

YouTubeのチャプター仕様:
  - 1行目は必ず 0:00 から始める
  - 最低3つ以上のチャプターが必要
  - 各チャプターは10秒以上離れている必要がある
"""

import os
import sys

import cv2
import easyocr

import make_digest_v2 as dv2

SAMPLE_SEC   = 1.0   # 表裏の切り替わりを検出する間隔
STABLE_COUNT = 2     # 何回連続で同じ表裏なら確定とみなすか
MIN_CHAPTER_GAP = 10.0  # チャプター同士の最低間隔（YouTube仕様）
SCORE_NEAR_INNING = 8.0  # この秒数以内なら「得点」を「イニング開始」と同じチャプターにまとめる


def ocr_inning_number(frame, reader) -> int | None:
    """INNING_ROI（回数の数字部分）をOCRして回数を読み取る"""
    x1, y1, x2, y2 = dv2.INNING_ROI
    roi = frame[y1:y2, x1:x2]
    roi = cv2.resize(roi, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    texts = reader.readtext(roi, detail=0, allowlist="0123456789")
    digits = "".join(texts)
    return int(digits) if digits.isdigit() else None


def detect_inning_starts(video_path: str, reader) -> list[tuple[float, str]]:
    """表裏の切り替わり時刻を検出し、各切り替わり時点の回数をOCRして
    [(時刻, "n回表"/"n回裏"), ...] を返す"""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, int(round(fps * SAMPLE_SEC)))

    halves = []  # (sec, "表"/"裏"/"不明")
    idx = 0
    while idx < total:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok:
                halves.append((idx / fps, dv2.read_half(frame)))
        idx += 1

    # 表裏が切り替わり、STABLE_COUNT回連続で保たれたら確定
    transitions = []
    stable, cand, cand_n = None, None, 0
    for sec, half in halves:
        if half == "不明":
            continue
        if half == cand:
            cand_n += 1
        else:
            cand, cand_n = half, 1
        if cand_n == STABLE_COUNT and half != stable:
            t = sec - (STABLE_COUNT - 1) * SAMPLE_SEC
            transitions.append((t, half))
            stable = half

    # 各切り替わり時点の回数をOCR
    results = []
    last_num = 0
    for t, half in transitions:
        frame = dv2.frame_at(cap, t + 0.5)
        num = ocr_inning_number(frame, reader) if frame is not None else None
        if num is None or num < last_num:
            # OCR失敗・誤読の場合は前の回数を引き継ぐ（表→裏は同じ回、裏→表は+1）
            num = last_num if half == "裏" else last_num + 1
        last_num = num
        results.append((t, f"{num}回{half}"))

    cap.release()
    return results


def build_chapter_list(video_path: str) -> list[tuple[float, str]]:
    print("OCRエンジン起動中...")
    reader = easyocr.Reader(["ja", "en"], gpu=False, verbose=False)

    print("各回の開始時刻を解析中...")
    inning_starts = detect_inning_starts(video_path, reader)

    print("得点の時刻を解析中...")
    events, _duration = dv2.analyze(video_path)
    score_times = [t for t, kind, _desc in events if kind == "得点"]

    chapters = [(0.0, "試合開始")]
    chapters.extend(inning_starts)

    for st in score_times:
        # 直前のイニング開始から近ければ、別チャプターにせずそちらに「ONESHOT得点」を付記
        near = [i for i, (t, _label) in enumerate(chapters) if abs(t - st) <= SCORE_NEAR_INNING]
        if near:
            i = near[-1]
            t, label = chapters[i]
            if "得点" not in label:
                chapters[i] = (t, f"{label}　ONESHOT得点")
        else:
            # どの回か分からないので直前のイニングラベルを引用
            prev = [l for t, l in inning_starts if t <= st]
            label = f"{prev[-1]}　ONESHOT得点" if prev else "ONESHOT得点"
            chapters.append((st, label))

    chapters.sort(key=lambda c: c[0])

    # 10秒未満の間隔のチャプターは統合する（YouTube仕様）
    merged = [chapters[0]]
    for t, label in chapters[1:]:
        prev_t, prev_label = merged[-1]
        if t - prev_t < MIN_CHAPTER_GAP:
            if label not in prev_label:
                merged[-1] = (prev_t, f"{prev_label}　{label}")
        else:
            merged.append((t, label))

    return merged


def main():
    print("===== チャプター自動生成スクリプト =====")
    print()
    video_path = input("動画ファイルのパスを入力: ").strip().strip('"')
    if not os.path.isfile(video_path):
        print(f"[エラー] ファイルが見つかりません: {video_path}")
        sys.exit(1)

    chapters = build_chapter_list(video_path)

    if len(chapters) < 3:
        print("[警告] チャプターが3個未満のため、YouTube側でチャプターとして認識されない可能性があります。")

    print()
    print("===== 概要欄に貼り付けるチャプター（候補） =====")
    print("※見出しの文言は内容に合わせて調整してください")
    print()
    lines = [f"{dv2.fmt(t)} {label}" for t, label in chapters]
    for line in lines:
        print(line)

    base, _ext = os.path.splitext(video_path)
    out_path = f"{base}_チャプター.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print()
    print(f"保存先: {out_path}")


if __name__ == "__main__":
    main()
