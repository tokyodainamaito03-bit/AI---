#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""baseball_youtube_system.xlsx v4 - 複数期間対応ランキング"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.formula import ArrayFormula

C_NAVY  = "1E3A5F"
C_NAVY2 = "2C3E6B"
C_GOLD  = "F4C430"
C_WHITE = "FFFFFF"
C_LGRAY = "F5F5F5"
C_GRAY  = "D9D9D9"
C_STRIPE= "EBF3FB"
C_LBLUE = "BDD7EE"
C_GREEN = "1B5E20"
C_CALCS = "E8F5E9"
C_CALCZ = "C8E6C9"
RANK1   = "FFD700"
RANK2   = "C0C0C0"
RANK3   = "CD7F32"
C_CAT1  = "2E4057"
C_CAT2  = "1A7431"
C_CAT3  = "7B2D00"
C_CAT4  = "5C3566"
C_SEP   = "3A3A3A"

def fill(c):  return PatternFill(fill_type="solid", fgColor=c)
def fnt(size=11, bold=False, color="000000", italic=False):
    return Font(name="Yu Gothic", size=size, bold=bold, color=color, italic=italic)
def aln(h="center", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)
def bdr():
    s = Side(style="thin")
    return Border(left=s, right=s, top=s, bottom=s)

MAX_PLAYERS = 20
DATA_START  = 4

# ─────────────────────────────────────────────────
# 期間定義: (ラベル, 年表示, シート名, データ)
# 新しい月のデータが揃ったらここにエントリを追加するだけ
# ─────────────────────────────────────────────────
REAL_DATA_JAN_MAR = [
    ("イデセイ",   11,  9, 1, 1, 0, 0,  2, 2,  2, 0, 0, 0, 0),
    ("いでひゅー",  9,  7, 1, 0, 0, 0,  1, 1,  2, 3, 0, 0, 0),
    ("ケンジ",     21, 17, 4, 2, 0, 0,  3, 3,  3, 2, 2, 0, 0),
    ("シリ",        0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("ダイキ",     14, 13, 3, 0, 0, 0,  2, 0,  1, 2, 0, 0, 0),
    ("ダイゴ",     22, 18, 2, 1, 0, 1,  5, 2,  3,10, 0, 1, 0),
    ("てっぺい",   13, 12, 5, 0, 0, 0,  0, 1,  1, 1, 0, 0, 1),
    ("ハルキ",      0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("マッスル",    0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("もっちー",   21, 17, 6, 3, 0, 1,  2, 5,  4, 3, 2, 0, 0),
    ("兄さん",      9,  9, 3, 1, 0, 0,  0, 0,  0, 2, 0, 0, 0),
    ("ユスケ",     17, 16, 5, 2, 0, 0,  4, 2,  1, 2, 0, 0, 0),
    ("大二郎",      9,  6, 3, 0, 1, 1,  2, 4,  2, 0, 2, 0, 0),
]

REAL_DATA_APR_MAY = [
    ("イデセイ",    5,  4, 1, 0, 0, 0,  0, 0,  1, 0, 0, 0, 0),
    ("いでひゅー", 11,  8, 1, 0, 0, 0,  1, 1,  2, 2, 0, 0, 2),
    ("ケンジ",     20, 16, 5, 1, 0, 0,  0, 3,  4, 0, 0, 0, 0),
    ("シリ",       10, 10, 2, 1, 0, 1,  4, 0,  0, 2, 0, 0, 1),
    ("ダイキ",      7,  7, 1, 0, 0, 0,  1, 0,  0, 1, 0, 0, 0),
    ("ダイゴ",     21, 14, 3, 1, 1, 0,  0, 5,  6, 5, 0, 0, 0),
    ("てっぺい",   11, 11, 3, 1, 0, 0,  1, 1,  0, 0, 0, 0, 0),
    ("ハルキ",      4,  3, 2, 1, 0, 0,  2, 1,  1, 0, 0, 0, 0),
    ("マッスル",   16, 12, 4, 1, 0, 0,  3, 0,  3, 3, 1, 0, 0),
    ("もっちー",   17, 15, 3, 2, 0, 0,  0, 1,  2, 3, 2, 1, 0),
    ("兄さん",      6,  6, 0, 0, 0, 0,  0, 0,  0, 1, 0, 0, 0),
    ("ユスケ",     17, 14, 4, 1, 0, 0,  2, 0,  3, 3, 0, 0, 0),
    ("大二郎",      1,  1, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 1),
]

REAL_DATA_JUN_AUG = [
    ("イデセイ",   14, 11, 2, 1, 0, 0,  1, 0,  3, 3, 0, 0, 0),
    ("いでひゅー", 18, 14, 4, 0, 0, 0,  4, 3,  3, 4, 1, 0, 1),
    ("ケンジ",     30, 25, 7, 3, 1, 0,  6, 4,  5, 3, 2, 0, 0),
    ("シリ",       17, 15, 5, 2, 1, 0,  2, 2,  2, 1, 0, 0, 0),
    ("ダイキ",     24, 23, 8, 1, 0, 0,  1, 0,  1, 1, 1, 0, 0),
    ("ダイゴ",     23, 20, 7, 2, 1, 1,  3, 3,  3, 8, 1, 0, 0),
    ("てっぺい",   21, 18,10, 1, 0, 0,  2, 2,  2, 1, 0, 0, 3),
    ("ハルキ",      9,  8, 1, 1, 0, 0,  0, 2,  1, 1, 0, 0, 0),
    ("マッスル",   31, 28, 7, 2, 0, 0,  3, 2,  3, 3, 0, 0, 0),
    ("もっちー",   39, 28, 3, 0, 0, 0,  1, 8,  9, 8, 5, 0, 0),
    ("兄さん",      7,  5, 1, 0, 0, 0,  0, 0,  2, 0, 0, 0, 0),
    ("ユスケ",     28, 18, 6, 1, 0, 0,  2, 4, 10, 2, 1, 0, 0),
    ("大二郎",      0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("アマセイ",   14, 11, 5, 1, 1, 0,  1, 3,  3, 1, 0, 0, 0),
]

# 2026-11-26 Excelの「9月~10月_データ入力」シート（手入力分）から書き写し
# ※「2_通算成績」は各シートの同じ行どうしを合算するため、選手の並び順は全期間で必ずそろえる
#   （出場なしの選手も0で行を残す。新しい選手は末尾に追加）
REAL_DATA_SEP_OCT = [
    ("イデセイ",    0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("いでひゅー", 12,  9, 2, 0, 0, 0,  3, 2,  3, 3, 0, 0, 1),
    ("ケンジ",     26, 22, 5, 1, 0, 0,  3, 5,  4, 3, 1, 0, 0),
    ("シリ",       23, 20, 5, 1, 0, 2,  5, 2,  2, 6, 0, 0, 2),
    ("ダイキ",      8,  8, 2, 1, 0, 0,  2, 1,  0, 2, 0, 0, 0),
    ("ダイゴ",     30, 20, 5, 0, 0, 1,  2, 9, 10, 7, 0, 1, 0),
    ("てっぺい",   22, 21, 6, 1, 0, 0,  3, 1,  1, 2, 1, 0, 2),
    ("ハルキ",      8,  8, 0, 0, 0, 0,  0, 0,  0, 1, 0, 0, 0),
    ("マッスル",   22, 22, 7, 2, 0, 0,  5, 3,  0, 3, 0, 0, 0),
    ("もっちー",   29, 23, 3, 0, 0, 1,  4, 5,  4, 6, 4, 1, 1),
    ("兄さん",      5,  5, 1, 0, 0, 0,  2, 0,  0, 1, 0, 0, 0),
    ("ユスケ",     26, 21, 6, 1, 2, 0,  0, 6,  5, 3, 1, 0, 0),
    ("大二郎",      0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
    ("アマセイ",    0,  0, 0, 0, 0, 0,  0, 0,  0, 0, 0, 0, 0),
]

# ★ 新しい月のデータが揃ったらここに追加
# (period_label, year_label, sheet_name, data)
PERIODS = [
    ("1~3月",  "2026年", "1月~3月_データ入力", REAL_DATA_JAN_MAR),
    ("4~5月",  "2026年", "4月~5月_データ入力", REAL_DATA_APR_MAY),
    ("6~8月",  "2026年", "6月~8月_データ入力", REAL_DATA_JUN_AUG),
    ("9~10月", "2026年", "9月~10月_データ入力", REAL_DATA_SEP_OCT),
]

COLS_IN = [
    ("選手名",  13), ("打席",  7), ("打数",  7), ("安打",  7),
    ("二塁打",   7), ("三塁打", 7), ("本塁打", 7), ("打点",  7),
    ("得点",     7), ("四死球", 7), ("三振",  7), ("盗塁",  7),
    ("盗塁刺",   7), ("失策",  7),
]
COLS_CA = [
    ("打率",  8), ("長打率", 8), ("出塁率", 8), ("OPS", 9),
    ("規定打席\nクリア", 11),
]
N_IN    = len(COLS_IN)   # 14
N_CA    = len(COLS_CA)   # 5
N_TOTAL = N_IN + N_CA    # 19
LAST_COL = get_column_letter(N_TOTAL)


# ─────────────────────────────────────────────────
# 共通: データ入力シート作成
# ─────────────────────────────────────────────────
def make_data_entry_sheet(ws, period_label, data):
    PA_RNG = f"$B${DATA_START}:$B${DATA_START+MAX_PLAYERS-1}"

    ws.merge_cells(f"A1:{LAST_COL}1")
    c = ws["A1"]
    c.value = f"ONESHOT 野球成績管理  -  月間データ入力シート（{period_label}）"
    c.fill = fill(C_NAVY); c.font = fnt(14, True, C_WHITE); c.alignment = aln()
    ws.row_dimensions[1].height = 32

    ws.merge_cells(f"A2:{get_column_letter(N_IN)}2")
    c = ws["A2"]
    c.value = "入力エリア  ─  ベボレコ等のメモをそのまま入力"
    c.fill = fill(C_LBLUE); c.font = fnt(10, True, C_NAVY); c.alignment = aln()

    ws.merge_cells(f"{get_column_letter(N_IN+1)}2:{LAST_COL}2")
    c = ws[f"{get_column_letter(N_IN+1)}2"]
    c.value = "自動計算  ─  触らなくてOK"
    c.fill = fill(C_GREEN); c.font = fnt(10, True, C_WHITE); c.alignment = aln()
    ws.row_dimensions[2].height = 20

    for i, (h, w) in enumerate(COLS_IN, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
        c = ws.cell(row=3, column=i, value=h)
        c.fill = fill(C_NAVY); c.font = fnt(10, True, C_WHITE)
        c.alignment = aln(); c.border = bdr()

    for i, (h, w) in enumerate(COLS_CA, N_IN+1):
        ws.column_dimensions[get_column_letter(i)].width = w
        c = ws.cell(row=3, column=i, value=h)
        c.fill = fill(C_GREEN); c.font = fnt(10, True, C_WHITE)
        c.alignment = aln(wrap=True); c.border = bdr()
    ws.row_dimensions[3].height = 28

    for i in range(MAX_PLAYERS):
        row   = DATA_START + i
        bg_in = C_STRIPE if row % 2 == 0 else C_WHITE
        bg_ca = C_CALCZ  if row % 2 == 0 else C_CALCS

        if i < len(data):
            for col, val in enumerate(data[i], 1):
                c = ws.cell(row=row, column=col, value=val)
                c.fill = fill(bg_in); c.font = fnt(11)
                c.alignment = aln("left" if col == 1 else "center")
                c.border = bdr()
        else:
            for col in range(1, N_IN+1):
                c = ws.cell(row=row, column=col, value=None)
                c.fill = fill(bg_in); c.font = fnt(11)
                c.alignment = aln("left" if col == 1 else "center")
                c.border = bdr()

        c = ws.cell(row=row, column=15)
        c.value = f'=IFERROR(IF(A{row}="","",D{row}/C{row}),0)'
        c.fill = fill(bg_ca); c.font = fnt(10); c.alignment = aln()
        c.border = bdr(); c.number_format = "0.000"

        c = ws.cell(row=row, column=16)
        c.value = f'=IFERROR(IF(A{row}="","",(D{row}+E{row}+2*F{row}+3*G{row})/C{row}),0)'
        c.fill = fill(bg_ca); c.font = fnt(10); c.alignment = aln()
        c.border = bdr(); c.number_format = "0.000"

        c = ws.cell(row=row, column=17)
        c.value = f'=IFERROR(IF(A{row}="","",(D{row}+J{row})/(C{row}+J{row})),0)'
        c.fill = fill(bg_ca); c.font = fnt(10); c.alignment = aln()
        c.border = bdr(); c.number_format = "0.000"

        c = ws.cell(row=row, column=18)
        c.value = f'=IFERROR(IF(A{row}="","",P{row}+Q{row}),0)'
        c.fill = fill(bg_ca); c.font = fnt(11, True); c.alignment = aln()
        c.border = bdr(); c.number_format = "0.000"

        c = ws.cell(row=row, column=19)
        c.value = f'=IF(A{row}="","",IFERROR(IF(B{row}>=INT(AVERAGEIF({PA_RNG},">0")),"○","×"),"×"))'
        c.fill = fill(bg_ca); c.font = fnt(12, True); c.alignment = aln()
        c.border = bdr()

        ws.row_dimensions[row].height = 20

    ws.freeze_panes = "A4"


# ─────────────────────────────────────────────────
# Sheet 3: ランキングブロック生成（期間ごとに呼び出す）
# ─────────────────────────────────────────────────
D_S = DATA_START
D_E = DATA_START + MAX_PLAYERS - 1

RANK_META = [
    (1, "1位", RANK1, "1A1A1A", 15, True,  28),
    (2, "2位", RANK2, "1A1A1A", 12, False, 24),
    (3, "3位", RANK3, "1A1A1A", 12, False, 24),
]

def make_ranking_block(ws3, period_label, year_label, sheet_name, start_row):
    """1期間分のランキングブロックをws3に書き込み、次の開始行を返す"""
    S1R  = f"'{sheet_name}'"
    NAME = f"{S1R}!$A${D_S}:$A${D_E}"
    COND = f"{S1R}!$S${D_S}:$S${D_E}=\"○\""

    def col_rng(col):
        return f"{S1R}!${col}${D_S}:${col}${D_E}"

    def make_key(rng):
        return f"IF({COND},{rng}*100000+({D_E}-ROW({rng})+1),0)"

    def name_arr(cell_ref, rng, n):
        keys = make_key(rng)
        return ArrayFormula(cell_ref,
            f'=IFERROR(INDEX({NAME},MATCH(LARGE({keys},{n}),{keys},0)),"-")')

    def stat_arr(cell_ref, rng, n):
        keys = make_key(rng)
        return ArrayFormula(cell_ref,
            f'=IFERROR(INDEX({rng},MATCH(LARGE({keys},{n}),{keys},0)),"-")')

    AVG_R = col_rng("O")
    R_R   = col_rng("I")
    RBI_R = col_rng("H")
    OPS_R = col_rng("R")

    def make_section(sr, label, emoji, cat_color, v_rng, num_fmt):
        ws3.merge_cells(f"A{sr}:C{sr}")
        c = ws3[f"A{sr}"]
        c.value = f"{emoji}  {label}ランキング（規定打席以上）"
        c.fill = fill(cat_color); c.font = fnt(12, True, C_WHITE); c.alignment = aln()
        ws3.row_dimensions[sr].height = 28

        hr = sr + 1
        for ci, lbl in enumerate(["順位", "選手名", "成績"], 1):
            c = ws3.cell(row=hr, column=ci, value=lbl)
            c.fill = fill(C_GRAY); c.font = fnt(10, True, "333333")
            c.alignment = aln(); c.border = bdr()
        ws3.row_dimensions[hr].height = 20

        for n, rlbl, bg, fg, fsz, bold, rh in RANK_META:
            dr  = hr + n
            rbg = "FFFAE0" if n == 1 else C_WHITE

            c = ws3.cell(row=dr, column=1, value=rlbl)
            c.fill = fill(bg); c.font = fnt(fsz, True, fg)
            c.alignment = aln(); c.border = bdr()

            c = ws3.cell(row=dr, column=2)
            c.value = name_arr(f"B{dr}", v_rng, n)
            c.fill = fill(rbg); c.font = fnt(fsz, bold, fg)
            c.alignment = aln(); c.border = bdr()

            c = ws3.cell(row=dr, column=3)
            c.value = stat_arr(f"C{dr}", v_rng, n)
            c.fill = fill(rbg); c.font = fnt(fsz, bold, fg)
            c.alignment = aln(); c.border = bdr()
            if num_fmt: c.number_format = num_fmt
            ws3.row_dimensions[dr].height = rh

        ws3.row_dimensions[hr + 4].height = 10
        return hr + 5

    rp = start_row

    # 期間ヘッダー
    ws3.merge_cells(f"A{rp}:C{rp}")
    c = ws3[f"A{rp}"]
    c.value = f"{year_label}  {period_label}"
    c.fill = fill(C_NAVY2); c.font = fnt(13, True, C_GOLD); c.alignment = aln()
    ws3.row_dimensions[rp].height = 28
    rp += 1

    # 規定打席
    ws3.merge_cells(f"A{rp}:C{rp}")
    c = ws3[f"A{rp}"]
    c.value = f'="規定打席: "&TEXT(INT(AVERAGEIF({S1R}!$B${D_S}:$B${D_E},">0")),"0")&" 打席以上"'
    c.fill = fill(C_GOLD); c.font = fnt(10, True, C_NAVY); c.alignment = aln()
    ws3.row_dimensions[rp].height = 20
    rp += 1

    # スペーサー
    ws3.row_dimensions[rp].height = 6
    rp += 1

    rp = make_section(rp, "打率", "打", C_CAT1, AVG_R, "0.000")
    rp = make_section(rp, "得点", "点", C_CAT2, R_R,   "0")
    rp = make_section(rp, "打点", "打", C_CAT3, RBI_R, "0")
    rp = make_section(rp, "OPS",  "OPS",C_CAT4, OPS_R, "0.000")

    # 期間区切り
    ws3.merge_cells(f"A{rp}:C{rp}")
    c = ws3[f"A{rp}"]
    c.fill = fill(C_SEP); ws3.row_dimensions[rp].height = 6
    rp += 1

    return rp


# ─────────────────────────────────────────────────
wb = Workbook()

# データ入力シート（PERIODS定義順に作成）
first = True
ws_list = []
for period_label, year_label, sheet_name, data in PERIODS:
    if first:
        ws = wb.active
        ws.title = sheet_name
        first = False
    else:
        ws = wb.create_sheet(sheet_name)
    make_data_entry_sheet(ws, period_label, data)
    ws_list.append(ws)

# ─────────────────────────────────────────────────
# 通算成績（PERIODS全期間を合算; 新しい期間を追加しても自動反映される）
# ─────────────────────────────────────────────────
ws2 = wb.create_sheet("2_通算成績")

# 通算で合算するシート（PERIODSに登録された全期間）
SHEET_REFS = [f"'{p[2]}'" for p in PERIODS]
S1 = SHEET_REFS[-1]   # 選手名は最新期間のシートを参照（新選手にも対応）

P_ROW_S = 5
P_ROW_E = P_ROW_S + MAX_PLAYERS - 1

HDRS2 = [
    ("選手名",  13), ("打席",  7), ("打数",  7), ("安打",  7),
    ("二塁打",   7), ("三塁打", 7), ("本塁打", 7), ("打点",  7),
    ("得点",     7), ("四死球", 7), ("三振",  7), ("盗塁",  7),
    ("打率",     8), ("長打率", 8), ("出塁率", 8), ("OPS",   9),
    ("規定打席\nクリア", 11),
]
N2 = len(HDRS2)

ws2.merge_cells(f"A1:{get_column_letter(N2)}1")
c = ws2["A1"]
c.value = "ONESHOT 野球成績管理  -  通算成績シート（年間集計用）"
c.fill = fill(C_NAVY); c.font = fnt(14, True, C_WHITE); c.alignment = aln()
ws2.row_dimensions[1].height = 32

ws2.merge_cells(f"A2:{get_column_letter(N2)}2")
c = ws2["A2"]
c.value = f"※ {' + '.join(p[0] for p in PERIODS)} の合算成績です。月間ランキングは「3_動画用ランキング」シートを参照してください。"
c.fill = fill(C_LGRAY); c.font = fnt(9, italic=True, color="666666")
c.alignment = aln("left"); ws2.row_dimensions[2].height = 18

ws2.merge_cells(f"A3:{get_column_letter(N2)}3")
c = ws2["A3"]
c.value = "規定打席（通算）"
c.fill = fill(C_NAVY); c.font = fnt(10, True, C_WHITE); c.alignment = aln()
ws2.row_dimensions[3].height = 20

for i, (h, w) in enumerate(HDRS2, 1):
    ws2.column_dimensions[get_column_letter(i)].width = w
    c = ws2.cell(row=4, column=i, value=h)
    c.fill = fill(C_NAVY); c.font = fnt(10, True, C_WHITE)
    c.alignment = aln(wrap=True); c.border = bdr()
ws2.row_dimensions[4].height = 30

PA2_RNG = f"$B${P_ROW_S}:$B${P_ROW_E}"

for i in range(MAX_PLAYERS):
    row  = P_ROW_S + i
    srow = DATA_START + i
    bg   = C_STRIPE if row % 2 == 0 else C_WHITE

    c = ws2.cell(row=row, column=1)
    c.value = f"={S1}!A{srow}"
    c.fill = fill(C_NAVY); c.font = fnt(11, True, C_WHITE)
    c.alignment = aln(); c.border = bdr()

    src = ["B","C","D","E","F","G","H","I","J","K","L"]
    for ci, sc in enumerate(src, 2):
        sum_terms = "+".join(f"{ref}!{sc}{srow}" for ref in SHEET_REFS)
        c = ws2.cell(row=row, column=ci)
        c.value = f'=IF({S1}!$A${srow}="","",{sum_terms})'
        c.fill = fill(bg); c.font = fnt(10)
        c.alignment = aln(); c.border = bdr()

    calc_cols = [
        (13, f"=IFERROR(IF(A{row}=\"\",\"\",D{row}/C{row}),0)",                               "0.000"),
        (14, f"=IFERROR(IF(A{row}=\"\",\"\",(D{row}+E{row}+2*F{row}+3*G{row})/C{row}),0)",   "0.000"),
        (15, f"=IFERROR(IF(A{row}=\"\",\"\",(D{row}+J{row})/(C{row}+J{row})),0)",            "0.000"),
        (16, f"=IFERROR(IF(A{row}=\"\",\"\",N{row}+O{row}),0)",                               "0.000"),
        (17, f'=IF(A{row}="","",IFERROR(IF(B{row}>=INT(AVERAGEIF({PA2_RNG},">0")),"○","×"),"×"))', None),
    ]
    for col, formula, nfmt in calc_cols:
        c2 = ws2.cell(row=row, column=col, value=formula)
        c2.fill = fill(bg); c2.font = fnt(10 if col < 17 else 12, bold=(col==17))
        c2.alignment = aln(); c2.border = bdr()
        if nfmt: c2.number_format = nfmt

    ws2.row_dimensions[row].height = 20

ws2.freeze_panes = "B5"

# ─────────────────────────────────────────────────
# Sheet 3: 3_動画用ランキング（全期間のランキングを縦に並べる）
# ─────────────────────────────────────────────────
ws3 = wb.create_sheet("3_動画用ランキング")
ws3.sheet_view.showGridLines = False

ws3.column_dimensions["A"].width = 5
ws3.column_dimensions["B"].width = 15
ws3.column_dimensions["C"].width = 12

# シート全体タイトル
ws3.merge_cells("A1:C1")
c = ws3["A1"]
c.value = "ONESHOT 成績ランキング"
c.fill = fill(C_NAVY); c.font = fnt(16, True, C_GOLD); c.alignment = aln()
ws3.row_dimensions[1].height = 38

rp = 2
# ★ PERIODS順にランキングブロックを追加（新月追加時は自動で増える）
for period_label, year_label, sheet_name, _ in PERIODS:
    rp = make_ranking_block(ws3, period_label, year_label, sheet_name, rp)

# フッター
ws3.merge_cells(f"A{rp}:C{rp}")
c = ws3[f"A{rp}"]
c.value = "各期間の月間データ入力シートから自動集計"
c.fill = fill(C_LGRAY); c.font = fnt(8, italic=True, color="888888")
c.alignment = aln(); ws3.row_dimensions[rp].height = 16

# ─────────────────────────────────────────────────
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "baseball_youtube_system.xlsx")
wb.save(out)
print("OK saved: " + out)
print("sheets: " + str([s.title for s in wb.worksheets]))
print("periods: " + str([p[0] for p in PERIODS]))
