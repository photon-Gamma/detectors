"""比較動画 (detectors): 5 つの検出器のしくみと、8 つの指標での比較。

しくみの図は素材 (figures/) をそのまま埋め込む。数値と評価は script/detectors_table.md から描く。
"""

import math

from ..data import DET_KEYS, detectors
from ..figures import DETECTORS
from ..scene import scene
from ..theme import *
from ..widgets import appear, header, peaks_chart

MARK_COL = {"◎": FIELD, "○": ELEC, "△": IONIZE, "×": HOLE, "—": DIM}


def cell_lines(c, lines, x, cy, px, a):
    """マスの値 (1〜2 行) を、縦の中心 cy にそろえて描く"""
    if len(lines) == 1:
        c.text(lines[0], x, cy + px * 0.38, px, FG, a)
    elif lines:
        c.text(lines[0], x, cy - 3, px, FG, a)
        c.text(lines[1], x, cy + px + 1, px, DIM, a)


def feature_card(c, det, f, start=60):
    """右側の「8 つの指標で見ると」の欄"""
    x, y, w, h = 800, 86, 440, 522
    c.rect(x, y, w, h, PANEL, 0.9)
    c.frame(x, y, w, h, FRAME, 1, 1.2)
    c.text("8 つの指標で見ると", x + 16, y + 28, 17, DET_COLORS[det], 1, True)
    c.text("◎ 優れる ○ 良い △ 制約 × できない", x + w - 14, y + 27, 11, DIM, al="R")
    rows = detectors()[0]
    step = (h - 50) / len(rows)
    for k, row in enumerate(rows):
        a, y0 = appear(f, start + k * 16, 14), y + 44 + k * step
        c.line(x + 12, y0, x + w - 12, y0, GRID, 0.6)
        c.rect(x + 12, y0 + 8, 4, step - 16, LANE_COLORS[k % 8], a)
        c.text(row.name, x + 24, y0 + step / 2 + 5, 13, FG, a)
        mark, lines = row.cells[det]
        c.text(mark, x + 196, y0 + step / 2 + 7, 20, MARK_COL[mark], a, True, "C")
        cell_lines(c, lines, x + 216, y0 + step / 2, 13, a)


@scene("det_title", "タイトル", 150)
def title(c, f):
    cx = WIDTH / 2
    c.text("5 つの光検出器 — 特徴と比較", cx, 250, 54, FG, appear(f, 0, 25), True, "C")
    c.text("「光検出器の歴史」の 8 つの指標で比べる", cx, 310, 24, DIM, appear(f, 15, 25), al="C")
    for i, k in enumerate(DET_KEYS):
        a, x, col = appear(f, 35 + i * 10, 15), 142 + i * 204, DET_COLORS[i]
        c.rect(x, 380, 180, 70, col, 0.15 * a)
        c.frame(x, 380, 180, 70, col, a, 1.5)
        c.text(k, x + 90, 425, 28, col, a, True, "C")


@scene("det_ideal", "8 つの指標", 330)
def ideal(c, f):
    header(c, "8 つの指標", "「光検出器の歴史」で使った、理想の検出器への物差し")
    rows = detectors()[0]
    x, y0, w, step = 140, 100, 1000, 500 / len(rows)
    c.text("指標", x + 20, y0 + 4, 15, DIM)
    c.text("理想", x + 520, y0 + 4, 15, DIM)
    for k, row in enumerate(rows):
        a, y, col = appear(f, 20 + k * 22, 18), y0 + 20 + k * step, LANE_COLORS[k % 8]
        if k % 2 == 0:
            c.rect(x, y, w, step, PANEL, 0.8 * a)
        c.rect(x, y + 6, 5, step - 12, col, a)
        c.text(row.name, x + 20, y + step / 2 + 9, 25, col, a, True)
        c.text(row.ideal, x + 520, y + step / 2 + 8, 22, FIELD, a)


def _pmt_hpd_peaks(c, f):
    """PMT と HPD の、パルスの高さの分布。
    光電子 1 個の相対ゆらぎ 0.58 と 0.16 は、以前の pmt.mp4 のシミュレーション
    (PMT 7 段・各段 4 倍、HPD 打ち込み 200 × APD 70) の値"""
    k = appear(f, 360, 50)
    if k > 0:
        peaks_chart(c, 50, 425, 355, 180, 2.2, lambda n: 0.58 * math.sqrt(n), DET_COLORS[2], k, "PMT: 高さの分布 (模式図)")
        peaks_chart(c, 425, 425, 355, 180, 2.2, lambda n: 0.16 * math.sqrt(n), DET_COLORS[4], k, "HPD: 高さの分布 (模式図)")


def _mppc_peaks(c, f):
    k = appear(f, 440, 60)
    if k > 0:
        peaks_chart(c, 90, 430, 420, 175, 2.2, lambda n: 0.09 * math.sqrt(n), DET_COLORS[3], k, "パルスの高さの分布 (模式図)")
        c.text("1 個、2 個、3 個 … と", 530, 470, 16, FG, k)
        c.text("ピークがはっきり分かれる", 530, 495, 16, FIELD, k, True)
        c.text("電圧 約 56 V・磁場に強い", 530, 540, 14, DIM, k)


HEADS = [
    ("Si PIN フォトダイオード (PD)", "光子 1 個 → 電子と正孔が 1 組。増倍しない", 600, None),
    ("アバランシェ・フォトダイオード (APD)", "強い電界で電子がなだれのように増える", 600, None),
    ("光電子増倍管 (PMT)", "真空の中で、電子をダイノードに当てて段ごとに増やす", 600, None),
    ("MPPC (SiPM)", "ガイガーモードの小さな APD 画素をたくさん並べたもの", 690, _mppc_peaks),
    ("ハイブリッド光検出器 (HPD)", "光電子を −8 kV で半導体に打ち込み、1 段目で一気に増やす", 600, _pmt_hpd_peaks),
]


def _detector_scene(det, name, sub, frames, extra):
    fig = DETECTORS[det](loop=False)

    @scene(f"det_{fig.key}", DET_KEYS[det], frames)
    def draw(c, f):
        header(c, name, sub)
        fig.draw(c, f)
        if extra:
            extra(c, f)
        feature_card(c, det, f)


for _i, _h in enumerate(HEADS):
    _detector_scene(_i, *_h)


ROW_START, ROW_FRAMES = 90, 120


@scene("det_compare", "比較表", ROW_START + 8 * ROW_FRAMES + 150)
def compare(c, f):
    """1 行ずつ現れ、いま話している行を強調する"""
    header(c, "8 つの指標で比べる", "◎ 優れる ○ 良い △ 制約がある × できない (5 つの中での比較)")
    rows = detectors()[0]
    x0, name_w, col_w, row_h, w = 30, 200, 204, 60, 200 + 5 * 204
    for i, k in enumerate(DET_KEYS):
        x, a = x0 + name_w + i * col_w, appear(f, 0, 20)
        c.rect(x + 3, 84, col_w - 6, 32, DET_COLORS[i], 0.18 * a)
        c.text(k, x + col_w / 2, 107, 19, DET_COLORS[i], a, True, "C")
    cur = (f - ROW_START) // ROW_FRAMES if f >= ROW_START else -1
    talking = 0 <= cur < len(rows)
    for k, row in enumerate(rows):
        start = ROW_START + k * ROW_FRAMES
        a, y, lc = appear(f, start, 15), 122 + k * row_h, LANE_COLORS[k % 8]
        if a <= 0:
            continue
        dim = 0.55 if talking and cur != k else 1
        if cur == k:
            c.rect(x0, y, w, row_h, lc, 0.12 * a)
            c.frame(x0, y, w, row_h, lc, 0.9 * a, 1.5)
        elif k % 2 == 0:
            c.rect(x0, y, w, row_h, PANEL, 0.8 * a)
        c.rect(x0 + 4, y + 8, 4, row_h - 16, lc, a)
        c.text(row.name, x0 + 16, y + row_h / 2 + 1, 15, lc, a * dim, True)
        c.text(f"理想: {row.ideal}", x0 + 16, y + row_h / 2 + 20, 11, FIELD, a * dim)
        for i, (mark, lines) in enumerate(row.cells):
            x, ca = x0 + name_w + i * col_w, appear(f, start + 6 + i * 5, 10) * dim
            c.text(mark, x + 20, y + row_h / 2 + 8, 22, MARK_COL[mark], ca, True, "C")
            cell_lines(c, lines, x + 38, y + row_h / 2, 13, ca)
    if talking:
        c.text(f"出典 {rows[cur].sources}", WIDTH - 30, 614, 11, DIM, al="R")


CF_PF = 1.0     # ノイズゲインの例に使う帰還容量 (pF)。アンプの入力容量は入れない


def _log_frac(v, lo, hi):
    return min(max(math.log(max(v, lo) / lo) / math.log(hi / lo), 0), 1)


def _num(v):
    if v >= 100:
        return f"{v:.0f}"
    if v >= 1:
        return f"{v:.1f}".removesuffix(".0")
    return f"{v:.3f}" if v >= 0.01 else f"{v:.4f}"


def _tia(c, px, py, k):
    """TIA の回路図: 検出器 (容量 C_T) → オペアンプの − 入力、帰還に R_f と C_f"""
    x, y = px + 170, py + 160
    for x0, y0, x1, y1 in [(px + 60, y, x + 60, y), (px + 60, y, px + 60, y + 40), (px + 60, y + 50, px + 60, y + 75),
                           (px + 45, y + 75, px + 75, y + 75), (x + 140, y + 10, x + 210, y + 10)]:
        c.line(x0, y0, x1, y1, FG, k, 2)
    for dy in (40, 50):
        c.line(px + 40, y + dy, px + 80, y + dy, IONIZE, k, 3)
    c.text("C_T", px + 88, y + 50, 15, IONIZE, k, True)
    c.text("(検出器の容量)", px + 88, y + 68, 11, DIM, k)
    tri = [(x + 60, y - 30), (x + 60, y + 50), (x + 140, y + 10)]
    c.polygon(tri, BG, k)
    c.polyline(tri + tri[:1], FG, k, 2)
    c.text("−", x + 70, y + 5, 14, FG, k, True)
    c.text("+", x + 70, y + 42, 14, FG, k, True)
    c.text("出力", x + 214, y + 15, 13, DIM, k)
    for dy, lab in ((-70, "R_f"), (-110, "C_f")):
        c.polyline([(x + 40, y), (x + 40, y + dy), (x + 180, y + dy), (x + 180, y + 10)], FG, k, 2)
        c.rect(x + 92, y + dy - 9, 36, 18, PANEL, k)
        c.frame(x + 92, y + dy - 9, 36, 18, FG, k, 1.5)
        c.text(lab, x + 110, y + dy - 13, 12, FG, k, al="C")


@scene("det_readout", "容量と TIA", 600)
def readout(c, f):
    header(c, "受光面の大きさと容量", "読み出し回路 (TIA) から見た違い")
    caps = detectors()[2]
    x0, y0, ax, cx, bar, row_h = 40, 108, 250, 480, 190, 92
    c.text("受光面積 (mm², 対数)", ax, y0, 13, DIM)
    c.text("容量 (pF, 対数)", cx, y0, 13, DIM)
    for k, cap in enumerate(caps):
        # 最後の行 (PMT) は 2 ページ目で出す
        a = appear(f, 160 if k == len(caps) - 1 else 15 + k * 25, 20)
        y, col = y0 + 22 + k * row_h, DET_COLORS[cap.det]
        c.rect(x0, y, 670, row_h - 10, PANEL, 0.8 * a)
        c.text(DET_KEYS[cap.det], x0 + 12, y + 32, 22, col, a, True)
        c.text(cap.model, x0 + 12, y + 54, 12, FG, a)
        c.text(cap.area_label, x0 + 12, y + 71, 12, DIM, a)
        c.rect(ax, y + 22, max(bar * _log_frac(cap.area_mm2, 0.01, 1e4) * a, 2), 22, col, 0.55 * a)
        c.text(f"{_num(cap.area_mm2)} mm²", ax, y + 64, 13, FG, a)
        c.rect(cx, y + 22, max(bar * _log_frac(cap.cap_pf, 1, 1000) * a, 2), 22, col, 0.9 * a)
        c.text(f"{_num(cap.cap_pf)} pF", cx, y + 64, 15, FG, a, True)
        c.text(cap.condition, cx + 80, y + 64, 11, DIM, a)
    ka, y = appear(f, 200, 25), y0 + 22 + len(caps) * row_h
    c.text("1 mm² あたりの容量 (pF):", x0, y + 22, 14, DIM, ka)
    c.text("   ".join(f"{DET_KEYS[p.det]} {_num(p.cap_pf / p.area_mm2)}" for p in caps), x0, y + 46, 15, FG, ka, True)
    c.text("PMT は光電面と読み出し (アノード) が別なので、面積を広げても容量がほとんど増えない", x0, y + 72, 13, FIELD, ka)
    px, py, k, k2 = 735, 95, appear(f, 290, 25), appear(f, 360, 25)
    if k > 0:
        c.rect(px, py, 505, 515, PANEL, 0.9 * k)
        c.text("TIA (電流 → 電圧) の雑音", px + 16, py + 30, 18, FG, k, True)
        _tia(c, px, py, k)
        c.text("ノイズゲイン NG = 1 + C_T / C_f  (高域)", px + 16, py + 290, 17, IONIZE, k, True)
        c.text("アンプの電圧雑音は NG 倍になって出力に出る", px + 16, py + 315, 13, DIM, k)
    c.text(f"例: C_f = {_num(CF_PF)} pF のとき (アンプの入力容量は除く)", px + 16, py + 350, 13, FG, k2)
    for j, cap in enumerate(caps):
        x, y = px + 16 + j % 2 * 245, py + 385 + j // 2 * 30
        c.text(DET_KEYS[cap.det], x, y, 15, DET_COLORS[cap.det], k2, True)
        c.text(f"NG ≈ {_num(1 + cap.cap_pf / CF_PF)}", x + 70, y, 15, FG, k2)
    c.text("容量が小さいほど C_f も小さくでき、帯域を出しやすい", px + 16, py + 470, 13, FIELD, k2, True)
    c.text("HPD も読み出すのは小さな AD (容量はデータシートに記載なし)", px + 16, py + 495, 11, DIM, k2)


TRADES = [
    ("PD", "使いやすく正確", "光子を 1 個ずつは数えられない"),
    ("PMT・HPD", "光子を数え、ゆらぎも小さい", "kV 級の高電圧、量子効率は 45% ほどまで"),
    ("MPPC", "低い電圧で光子を数えられる", "暗計数とクロストーク (3%) がある"),
    ("SNSPD・TES", "効率・時間で理想に最も近い", "極低温が必要 (「光検出器の歴史」)"),
]


@scene("det_summary", "まとめ", 450)
def summary(c, f):
    header(c, "まとめ: 目的に応じて選ぶ", "ある性能を伸ばすと、別の何かと引き換えになる")
    rows, uses, _ = detectors()
    w, gap, y = 230, 12, 90
    x0 = (WIDTH - 5 * w - 4 * gap) / 2
    for i, (name, lines) in enumerate(uses):
        a, x, mid, col = appear(f, 15 + i * 20, 18), x0 + i * (w + gap), x0 + i * (w + gap) + w / 2, DET_COLORS[i]
        c.rect(x, y, w, 300, PANEL, 0.95 * a)
        c.rect(x, y, w, 6, col, a)
        c.text(DET_KEYS[i], mid, y + 55, 34, col, a, True, "C")
        c.text(name, mid, y + 88, 13, DIM, a, al="C")
        c.line(x + 20, y + 108, x + w - 20, y + 108, GRID, a)
        for j, s in enumerate(lines):
            c.text(s, mid, y + 145 + j * 32, 14 if j else 16, DIM if j else FG, a, j == 0, "C")
        c.text("◎ の指標", mid, y + 225, 12, FIELD, a, al="C")
        for j, s in enumerate([r.name for r in rows if r.cells[i][0] == "◎"][:3]):
            c.text(s, mid, y + 248 + j * 18, 12, FG, a, al="C")
    c.text("トレードオフの例", 120, 440, 17, IONIZE, appear(f, 160, 30), True)
    for j, (who, good, cost) in enumerate(TRADES):
        a, y = appear(f, 175 + j * 12, 20), 472 + j * 32
        c.text(who, 140, y, 16, FG, a, True)
        c.text(good, 330, y, 16, FIELD, a)
        c.text("⇔", 640, y, 16, DIM, a, al="C")
        c.text(cost, 680, y, 16, HOLE, a)
