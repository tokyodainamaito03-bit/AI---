"""
ダイジェスト自動生成スクリプト
動画の音量ピーク（歓声・盛り上がり）を検出して、見どころシーンを自動でつなぎ合わせる
"""

import os
import re
import sys
import subprocess
import tempfile

# ===== 設定 =====
SAMPLE_WINDOW_SEC = 1.0   # 何秒ごとに音量を測定するか
NUM_SCENES         = 6    # 抽出するシーン数
SCENE_BEFORE_SEC   = 3.0  # ピークの何秒前から切り出すか
SCENE_AFTER_SEC    = 5.0  # ピークの何秒後まで切り出すか
MIN_GAP_SEC        = 20.0 # シーン同士の最低間隔（近すぎるピークをまとめて除外）


def probe_audio(video_path: str) -> tuple[int, float]:
    """サンプルレートと動画長(秒)を取得"""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=sample_rate", "-of", "default=noprint_wrappers=1:nokey=1",
         video_path],
        capture_output=True, text=True, encoding="utf-8"
    ).stdout.strip()
    sample_rate = int(out) if out else 44100

    dur_out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", video_path],
        capture_output=True, text=True, encoding="utf-8"
    ).stdout.strip()
    duration = float(dur_out) if dur_out else 0.0

    return sample_rate, duration


def measure_rms(video_path: str, sample_rate: int) -> list[tuple[float, float]]:
    """1秒ごとのRMS音量(dB)を測定して(時刻, dB)のリストを返す"""
    n_samples = int(sample_rate * SAMPLE_WINDOW_SEC)
    af = f"asetnsamples=n={n_samples},astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-"

    result = subprocess.run(
        ["ffmpeg", "-i", video_path, "-af", af, "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    # ffmpegはametadataの出力をstdoutに出す
    lines = result.stdout.splitlines()

    data = []
    pts = None
    for line in lines:
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            pts = float(m.group(1))
            continue
        m2 = re.search(r"RMS_level=(-?[\d.]+|-inf)", line)
        if m2 and pts is not None:
            val = m2.group(1)
            level = -100.0 if val == "-inf" else float(val)
            data.append((pts, level))
            pts = None
    return data


def pick_peaks(data: list[tuple[float, float]], num_scenes: int, min_gap: float) -> list[float]:
    """音量が大きい順にピークを選び、近すぎるものは除外する"""
    sorted_data = sorted(data, key=lambda x: -x[1])
    picked: list[float] = []
    for t, _lvl in sorted_data:
        if all(abs(t - p) > min_gap for p in picked):
            picked.append(t)
        if len(picked) >= num_scenes:
            break
    picked.sort()
    return picked


def build_digest(video_path: str, peaks: list[float], duration: float, out_path: str):
    """ピーク時刻をもとにシーンを切り出して結合する"""
    segments = []
    for t in peaks:
        start = max(0.0, t - SCENE_BEFORE_SEC)
        end = min(duration, t + SCENE_AFTER_SEC)
        segments.append((start, end))

    filter_parts = []
    concat_inputs = []
    for i, (s, e) in enumerate(segments):
        filter_parts.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}]")
        filter_parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
        concat_inputs.append(f"[v{i}][a{i}]")

    filter_complex = ";".join(filter_parts)
    filter_complex += f";{''.join(concat_inputs)}concat=n={len(segments)}:v=1:a=1[outv][outa]"

    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-filter_complex", filter_complex,
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-c:a", "aac",
        out_path,
    ]
    subprocess.run(cmd, check=True)


def main():
    print("===== ダイジェスト自動生成スクリプト =====")
    print()

    video_path = input("動画ファイルのパスを入力: ").strip().strip('"')
    if not os.path.isfile(video_path):
        print(f"[エラー] ファイルが見つかりません: {video_path}")
        sys.exit(1)

    raw_num = input(f"抽出するシーン数（未入力で{NUM_SCENES}）: ").strip()
    num_scenes = int(raw_num) if raw_num else NUM_SCENES

    print("音声を解析中...")
    sample_rate, duration = probe_audio(video_path)
    if duration <= 0:
        print("[エラー] 動画の長さを取得できませんでした。")
        sys.exit(1)

    data = measure_rms(video_path, sample_rate)
    if not data:
        print("[エラー] 音量データを取得できませんでした。")
        sys.exit(1)

    peaks = pick_peaks(data, num_scenes, MIN_GAP_SEC)
    print(f"候補シーン（音量ピーク） {len(peaks)}件:")
    for t in peaks:
        m, s = int(t // 60), int(t % 60)
        print(f"  {m:02d}:{s:02d} ({t:.0f}s)")

    base, ext = os.path.splitext(video_path)
    out_path = f"{base}_ダイジェスト.mp4"

    print("ダイジェストを生成中...")
    build_digest(video_path, peaks, duration, out_path)
    print(f"完了！ → {out_path}")


if __name__ == "__main__":
    main()
