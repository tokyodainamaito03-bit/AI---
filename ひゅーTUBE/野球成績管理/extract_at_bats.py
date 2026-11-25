"""
打席抽出スクリプト
動画フォルダ内のMP4から指定選手の打席シーンを抽出して結合する
"""

import cv2
import easyocr
import os
import sys
import datetime

try:
    from moviepy.editor import VideoFileClip, concatenate_videoclips
except ImportError:
    from moviepy import VideoFileClip, concatenate_videoclips

# ===== ROI設定（テロップの座標） =====
# Filmoraの位置 X=-412.93, Y=-473.46 → 1920x1080換算で中心(547, 1013)
ROI_X      = 340
ROI_Y      = 955
ROI_WIDTH  = 420
ROI_HEIGHT = 110

# ===== その他設定 =====
SAMPLE_INTERVAL = 0.5   # 何秒おきにフレームをチェックするか
PADDING_START   = 3.0   # 打席前の余白（投球フォームをキャプチャ）
PADDING_END     = 1.5   # 打席後の余白（結果・守備まで見せる）
HIT_CONFIRM     = 1     # 何回連続検出で打席「開始」とみなすか（1=即検出）
MISS_CONFIRM    = 4     # 何回連続で消えたら打席「終了」とみなすか（短い映り込み防止）
MERGE_GAP_SEC   = 5.0   # この秒数以内の区間は同じ打席とみなして結合する（重複防止）
DEBUG           = True  # Trueにするとフレームごとの検出内容を表示する

# ログファイル（スクリプトと同じフォルダに保存）
_LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         f"debug_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
_log_file = None

def log(msg: str):
    """コンソールとログファイルに同時出力"""
    print(msg)
    if _log_file:
        _log_file.write(msg + "\n")
        _log_file.flush()


def normalize(name: str) -> str:
    """比較用に正規化（スペース除去・小文字かな統一・長音符除去）"""
    name = name.replace(" ", "").replace("　", "").strip()
    # 長音符・類似記号を除去（OCRが - や = や ニ に誤読するため）
    for ch in "ーｰ－":
        name = name.replace(ch, "")
    name = name.replace("-", "").replace("=", "")
    # 小文字かなを大文字に統一（ゅ→ゆ など OCRが誤読しやすい）
    small_to_large = str.maketrans(
        "ぁぃぅぇぉゃゅょっゎァィゥェォャュョッヮ",
        "あいうえおやゆよつわアイウエオヤユヨツワ"
    )
    name = name.translate(small_to_large)
    return name


def ocr_player_name(frame, reader) -> str:
    """フレームのROIから選手名を読み取る（#番号 名前 の形式）"""
    h, w = frame.shape[:2]
    x1 = min(ROI_X, w - 1)
    y1 = min(ROI_Y, h - 1)
    x2 = min(ROI_X + ROI_WIDTH, w)
    y2 = min(ROI_Y + ROI_HEIGHT, h)
    roi = frame[y1:y2, x1:x2]
    results = reader.readtext(roi, detail=0)
    return " ".join(results)


def merge_intervals(segs: list) -> list:
    """近すぎる区間を結合して重複を防ぐ"""
    if not segs:
        return []
    merged = [segs[0]]
    for start, end in segs[1:]:
        prev_start, prev_end = merged[-1]
        if start - prev_end <= MERGE_GAP_SEC:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def extract_intervals(video_path: str, target_names: list, reader) -> dict:
    """動画を走査して各選手の打席区間(秒)を返す"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"  [エラー] 動画を開けません: {video_path}")
        return {}

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    step = max(1, int(fps * SAMPLE_INTERVAL))

    # 各選手の区間リスト {名前: [(start_sec, end_sec), ...]}
    intervals = {n: [] for n in target_names}
    current   = {n: None for n in target_names}  # 打席開始時刻
    hit_count = {n: 0    for n in target_names}  # 連続検出カウント
    miss_count= {n: 0    for n in target_names}  # 連続非検出カウント

    frame_idx = 0
    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break

        sec = frame_idx / fps
        text = ocr_player_name(frame, reader)

        if DEBUG and text.strip():
            log(f"  [{sec:6.1f}s] OCR: {text!r}")

        for name in target_names:
            hit = normalize(name) in normalize(text)

            if hit:
                hit_count[name]  += 1
                miss_count[name]  = 0
                # HIT_CONFIRM 連続検出で打席開始
                if hit_count[name] == HIT_CONFIRM and current[name] is None:
                    current[name] = sec
                    if DEBUG:
                        log(f"  [{sec:6.1f}s] >>> [{name}] 打席開始")
            else:
                miss_count[name] += 1
                hit_count[name]   = 0
                # MISS_CONFIRM 連続非検出で打席終了
                if miss_count[name] == MISS_CONFIRM and current[name] is not None:
                    intervals[name].append((current[name], sec))
                    if DEBUG:
                        log(f"  [{sec:6.1f}s] <<< [{name}] 打席終了（{current[name]:.1f}s〜{sec:.1f}s）")
                    current[name] = None

        frame_idx += step
        if frame_idx >= total_frames:
            break

    cap.release()

    # 動画終端まで打席中だった場合
    for name in target_names:
        if current[name] is not None:
            intervals[name].append((current[name], duration))

    # 近い区間を結合して重複シーンを防ぐ
    for name in target_names:
        intervals[name] = merge_intervals(intervals[name])

    return intervals


def clip_and_save(video_path: str, intervals: dict, out_dir: str):
    """区間リストをもとにクリップして選手別に結合・保存"""
    base = os.path.splitext(os.path.basename(video_path))[0]

    for name, segs in intervals.items():
        if not segs:
            print(f"  [{name}] 打席なし")
            continue

        clips = []
        with VideoFileClip(video_path) as vf:
            dur = vf.duration
            for start, end in segs:
                s = max(0, start - PADDING_START)
                e = min(dur, end + PADDING_END)
                clips.append(vf.subclip(s, e).copy())

            if not clips:
                continue

            merged = concatenate_videoclips(clips)
            out_path = os.path.join(out_dir, f"{base}_{name}.mp4")
            merged.write_videofile(out_path, codec="libx264", audio_codec="aac",
                                   logger=None)
            print(f"  [{name}] {len(segs)}打席 → {out_path}")


def main():
    global _log_file
    if DEBUG:
        _log_file = open(_LOG_PATH, "w", encoding="utf-8")
        print(f"ログ出力先: {_LOG_PATH}")

    print("===== 打席抽出スクリプト =====")
    print()

    # --- 選手名入力 ---
    raw = input("選手名を入力（複数はスペース区切り）: ").strip()
    if not raw:
        print("選手名が入力されていません。終了します。")
        sys.exit(1)
    players = raw.split()
    print(f"対象選手: {players}")

    # --- 動画フォルダ入力 ---
    folder = input("動画フォルダのパスを入力: ").strip().strip('"')
    if not os.path.isdir(folder):
        print(f"[エラー] フォルダが見つかりません: {folder}")
        sys.exit(1)

    mp4_files = []
    for root, dirs, files in os.walk(folder):
        for f in sorted(files):
            if f.lower().endswith(".mp4"):
                mp4_files.append(os.path.join(root, f))
    mp4_files.sort()

    if not mp4_files:
        print("[エラー] フォルダ内（サブフォルダ含む）にMP4ファイルが見つかりません。")
        sys.exit(1)

    print(f"対象動画: {len(mp4_files)}本")
    for p in mp4_files:
        print(f"  {os.path.basename(p)}")

    # --- 出力フォルダ ---
    out_dir = os.path.join(folder, "output")
    os.makedirs(out_dir, exist_ok=True)
    print(f"出力先: {out_dir}")
    print()

    # --- EasyOCR 初期化 ---
    print("OCRエンジン起動中...")
    reader = easyocr.Reader(["ja", "en"], gpu=False)
    print("準備完了。処理開始します。")
    print()

    # --- 各動画を処理 ---
    for video_path in mp4_files:
        print(f"[処理中] {os.path.basename(video_path)}")
        intervals = extract_intervals(video_path, players, reader)
        clip_and_save(video_path, intervals, out_dir)
        print()

    print("完了！")
    if _log_file:
        _log_file.close()
        print(f"ログ保存済み: {_LOG_PATH}")


if __name__ == "__main__":
    main()
