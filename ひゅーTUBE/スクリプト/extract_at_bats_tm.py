"""
選手別の打席シーン抽出（テロップ見本照合版）

打者テロップ（例「#9 マッスル」）の見本画像と画面を照合して、その選手の打席だけを切り出す。
文字読み取り（easyocr）を使わないので、スマート アプリ コントロールが有効でも動く。
背番号つきの見本で照合するため、守備中の「P 〇〇 × C ユスケ」表示には反応しない。

使い方:
  1) テロップの一覧を作って、見本にする場面（秒）を探す
       python extract_at_bats_tm.py sheet "動画.mp4"
  2) 見本を登録する（選手ごとに最初の1回だけ）
       python extract_at_bats_tm.py register マッスル "動画.mp4" 170
  3) フォルダ内の全動画から抽出する（複数選手を同時に指定できる）
       python extract_at_bats_tm.py extract "動画フォルダ" マッスル シリ ユスケ
     → 動画フォルダ\\output\\{動画名}_{選手名}.mp4
     --dry-run を付けると、切り出さずに検出した区間だけ表示する
  登録済みの見本を確認:  python extract_at_bats_tm.py list
"""

import argparse
import glob
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPL_DIR = os.path.join(HERE, "telop_templates")

# 1920x1080 の動画が前提
SX0, SY0, SX1, SY1 = 300, 940, 800, 1075   # テロップを探す範囲
ROW0, ROW1 = 45, 125                       # 範囲内で文字がある行（見本作成時に使う）
STEP_SEC = 0.5                             # 照合の間隔
THRESHOLD = 0.8                            # 一致とみなす点数（本人は0.9以上、別人は0.7以下）
MISS_CONFIRM = 4                           # 何回連続で消えたら打席終了とするか
MERGE_GAP_SEC = 5.0                        # この秒数以内の区間はつなぐ
PADDING_START = 3.0                        # テロップが出る前の余白
PADDING_END = 1.5                          # テロップが消えた後の余白
MIN_SHOW_SEC = 1.0                         # これより短い表示は無視


def white_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    return (cv2.inRange(hsv, (0, 0, 215), (180, 60, 255)) > 0).astype(np.float32)


def region(frame):
    return frame[SY0:SY1, SX0:SX1]


def imwrite(path, img):
    cv2.imencode(".png", img)[1].tofile(path)


def imread_gray(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)


def fmt(sec):
    return f"{int(sec // 60)}:{int(sec % 60):02d}"


# ---------------------------------------------------------------- 見本
def templ_path(name):
    return os.path.join(TEMPL_DIR, f"{name}.png")


def load_template(name):
    p = templ_path(name)
    if not os.path.exists(p):
        sys.exit(f"見本がありません: {name}\n  先に register で登録してください（登録済み: {', '.join(list_templates()) or 'なし'}）")
    return (imread_gray(p) > 127).astype(np.float32)


def list_templates():
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(TEMPL_DIR, "*.png")))


def cmd_register(args):
    cap = cv2.VideoCapture(args.video)
    cap.set(cv2.CAP_PROP_POS_MSEC, args.sec * 1000)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        sys.exit("その時刻の画面を読めませんでした")
    m = white_mask(region(frame))
    m[:ROW0, :] = 0
    m[ROW1:, :] = 0
    # 背景の細かい白い点を除去して、文字の画だけ残す
    n, labels, stats, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 60:
            m[labels == i] = 0
    if m.sum() < 300:
        sys.exit("この場面にはテロップの文字が見つかりません。sheet で時刻を確認してください")
    cols = np.where(m.sum(axis=0) > 0)[0]
    rows = np.where(m.sum(axis=1) > 0)[0]
    x0, x1 = max(0, cols.min() - 3), min(m.shape[1], cols.max() + 4)
    y0, y1 = max(0, rows.min() - 3), min(m.shape[0], rows.max() + 4)
    os.makedirs(TEMPL_DIR, exist_ok=True)
    imwrite(templ_path(args.name), (m[y0:y1, x0:x1] * 255).astype(np.uint8))
    print(f"登録: {templ_path(args.name)}（{x1 - x0}x{y1 - y0}）  ※画像を開いて、名前が正しく写っているか確認してください")


def cmd_list(_):
    names = list_templates()
    print("登録済みの見本:", ", ".join(names) if names else "なし")


# ---------------------------------------------------------------- 一覧シート
def cmd_sheet(args):
    cap = cv2.VideoCapture(args.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = int(round(fps * 2.0))
    W, H = SX1 - SX0, SY1 - SY0
    tiles, last, idx = [], None, 0
    while cap.grab():
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok:
                roi = region(frame)
                mask = white_mask(roi) > 0
                if mask.sum() > 900:
                    small = cv2.resize(mask.astype(np.uint8), (100, 27), interpolation=cv2.INTER_AREA) > 0
                    same = False
                    if last is not None:
                        union = np.logical_or(small, last).sum()
                        same = union > 0 and np.logical_and(small, last).sum() / union > 0.55
                    if not same:
                        tile = roi.copy()
                        sec = idx / fps
                        cv2.putText(tile, f"{fmt(sec)} ({int(sec)}s)", (4, 24),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                        tiles.append(tile)
                    last = small
                else:
                    last = None
        idx += 1
    cap.release()
    if not tiles:
        sys.exit("テロップが見つかりませんでした")
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * H, cols * W, 3), np.uint8)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * H:(r + 1) * H, c * W:(c + 1) * W] = t
    out = args.out or os.path.splitext(args.video)[0] + "_テロップ一覧.png"
    imwrite(out, sheet)
    print(f"作成: {out}（{len(tiles)}場面）")


# ---------------------------------------------------------------- 抽出
def scan(video, templs):
    """0.5秒ごとに各見本との一致度を調べる。戻り値: (時刻リスト, {選手名: 点数リスト}, 動画の長さ)"""
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) != 1920:
        print("  ※1920x1080以外の動画です。テロップ位置がずれて検出できない可能性があります")
    step = max(1, int(round(fps * STEP_SEC)))
    times, scores = [], {k: [] for k in templs}
    idx = 0
    while cap.grab():
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok:
                m = white_mask(region(frame))
                times.append(idx / fps)
                for k, t in templs.items():
                    if m.sum() < 300:
                        scores[k].append(0.0)
                    else:
                        r = cv2.matchTemplate(m, t, cv2.TM_CCOEFF_NORMED)
                        scores[k].append(float(np.nan_to_num(r).max()))
        idx += 1
    cap.release()
    return times, scores, total / fps


def to_segments(times, scores, duration):
    raw, start, last, miss = [], None, None, 0
    for t, s in zip(times, scores):
        if s >= THRESHOLD:
            if start is None:
                start = t
            last, miss = t, 0
        elif start is not None:
            miss += 1
            if miss >= MISS_CONFIRM:
                raw.append((start, last))
                start = None
    if start is not None:
        raw.append((start, last))
    out = []
    for a, b in raw:
        if b - a < MIN_SHOW_SEC:
            continue
        a, b = max(0.0, a - PADDING_START), min(duration, b + PADDING_END)
        if out and a - out[-1][1] <= MERGE_GAP_SEC:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def cut(video, segs, dst):
    n = len(segs)
    fc = "".join(
        f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];"
        f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}];"
        for i, (a, b) in enumerate(segs))
    fc += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    r = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-filter_complex", fc,
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", dst],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0, r.stderr[-300:]


def cmd_extract(args):
    templs = {name: load_template(name) for name in args.names}
    videos = sorted(glob.glob(os.path.join(args.folder, "*.mp4")))
    if not videos:
        sys.exit(f"mp4が見つかりません: {args.folder}")
    out_dir = os.path.join(args.folder, "output")
    if not args.dry_run:
        os.makedirs(out_dir, exist_ok=True)
    totals = {name: 0 for name in args.names}
    for v in videos:
        base = os.path.splitext(os.path.basename(v))[0]
        print(f"■ {base}", flush=True)
        times, scores, duration = scan(v, templs)
        for name in args.names:
            segs = to_segments(times, scores[name], duration)
            totals[name] += len(segs)
            if not segs:
                print(f"  {name}: 0打席（最高一致度 {max(scores[name], default=0):.2f}）", flush=True)
                continue
            line = f"  {name}: {len(segs)}打席  " + " ".join(f"{fmt(a)}-{fmt(b)}" for a, b in segs)
            if not args.dry_run:
                ok, err = cut(v, segs, os.path.join(out_dir, f"{base}_{name}.mp4"))
                line += "  → 保存" if ok else f"  → 失敗: {err}"
            print(line, flush=True)
    print("合計: " + " / ".join(f"{k} {n}打席" for k, n in totals.items()))
    if not args.dry_run:
        print(f"保存先: {out_dir}")


def main():
    ap = argparse.ArgumentParser(description="選手別の打席シーン抽出（テロップ見本照合版）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sheet", help="動画内のテロップ一覧画像を作る")
    p.add_argument("video")
    p.add_argument("--out")
    p.set_defaults(func=cmd_sheet)
    p = sub.add_parser("register", help="見本を登録する")
    p.add_argument("name")
    p.add_argument("video")
    p.add_argument("sec", type=float)
    p.set_defaults(func=cmd_register)
    p = sub.add_parser("list", help="登録済みの見本を表示")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("extract", help="フォルダ内の全動画から打席を抽出")
    p.add_argument("folder")
    p.add_argument("names", nargs="+")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_extract)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
