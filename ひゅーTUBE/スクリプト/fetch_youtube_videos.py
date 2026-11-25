"""
YouTubeチャンネルの動画一覧を取得してExcelに書き込むスクリプト
"""

import requests
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
import re
import os

# ===== 設定 =====
HERE       = os.path.dirname(os.path.abspath(__file__))
KEY_FILE   = os.path.join(HERE, "youtube_api_key.txt")  # APIキーはこのファイルに1行で保存（Git管理外）
CHANNEL_ID = "UCjnunAiNb_t-XcirCqn7K3A"
OUTPUT     = os.path.join(HERE, "..", "ONESHOT_動画ごとショート案管理.xlsx")


def load_api_key():
    """環境変数 YOUTUBE_API_KEY → youtube_api_key.txt の順で探す"""
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key and os.path.exists(KEY_FILE):
        with open(KEY_FILE, encoding="utf-8") as f:
            key = f.read().strip()
    return key


API_KEY = load_api_key()


def get_all_videos(api_key, channel_id):
    """チャンネルの全動画を取得"""
    videos = []
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "key": api_key,
        "channelId": channel_id,
        "part": "snippet",
        "order": "date",
        "type": "video",
        "maxResults": 50,
    }

    while True:
        res = requests.get(url, params=params)
        data = res.json()

        if "error" in data:
            print(f"[エラー] {data['error']['message']}")
            break

        for item in data.get("items", []):
            snippet = item["snippet"]
            videos.append({
                "video_id":    item["id"]["videoId"],
                "title":       snippet["title"],
                "published":   snippet["publishedAt"][:10],
            })

        next_page = data.get("nextPageToken")
        if not next_page:
            break
        params["pageToken"] = next_page

    # 古い順に並べ替え
    videos.sort(key=lambda v: v["published"])
    return videos


def extract_live_number(title):
    """タイトルからLIVE番号を抽出"""
    m = re.search(r'LIVE#(\d+)', title)
    return int(m.group(1)) if m else None


def update_excel(videos):
    """Excelを更新"""
    wb = openpyxl.load_workbook(OUTPUT)

    if "ショート動画管理" in wb.sheetnames:
        ws = wb["ショート動画管理"]
    else:
        ws = wb.active

    # 既存データを読み込み（LIVE番号→行番号のマップ）
    existing = {}
    for row in ws.iter_rows(min_row=2, values_only=False):
        num_cell = row[0]
        title_cell = row[2]
        if num_cell.value and str(num_cell.value).startswith("#"):
            try:
                num = int(str(num_cell.value).replace("#", ""))
                existing[num] = num_cell.row
            except ValueError:
                pass

    # ヘッダー行のスタイルを確認して最終行を取得
    last_row = ws.max_row

    added = 0
    skipped = 0

    for v in videos:
        num = extract_live_number(v["title"])
        if num is None:
            continue  # LIVE番号がないものはスキップ

        if num in existing:
            # 既存行：投稿日とタイトルだけ更新（空欄の場合）
            row_idx = existing[num]
            if ws.cell(row_idx, 2).value is None:
                ws.cell(row_idx, 2).value = v["published"]
            if ws.cell(row_idx, 3).value is None:
                ws.cell(row_idx, 3).value = v["title"]
            skipped += 1
        else:
            # 新規行を追加
            last_row += 1
            ws.cell(last_row, 1).value = f"#{num}"
            ws.cell(last_row, 2).value = v["published"]
            ws.cell(last_row, 3).value = v["title"]
            ws.cell(last_row, 9).value = "投稿済み"
            added += 1

    # 動画番号でソート（2行目以降）
    data_rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        data_rows.append(list(row))

    def sort_key(r):
        val = r[0]
        if val and str(val).startswith("#"):
            try:
                return int(str(val).replace("#", ""))
            except ValueError:
                pass
        return 9999

    data_rows.sort(key=sort_key)

    for i, row_data in enumerate(data_rows, start=2):
        for j, val in enumerate(row_data, start=1):
            ws.cell(i, j).value = val

    wb.save(OUTPUT)
    print(f"完了！新規追加: {added}件、既存更新: {skipped}件")
    print(f"保存先: {OUTPUT}")


def main():
    if not API_KEY:
        print("[エラー] API_KEY が設定されていません。youtube_api_key.txt にAPIキーを1行で保存してください。")
        return

    print("YouTube から動画一覧を取得中...")
    videos = get_all_videos(API_KEY, CHANNEL_ID)
    print(f"取得完了: {len(videos)}本")

    print("Excelを更新中...")
    update_excel(videos)


if __name__ == "__main__":
    main()
