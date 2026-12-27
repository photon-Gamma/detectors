"""HPD の説明 第 1 部: 原理とゲイン。値とグラフは script/hpd_data/ から読む。"""

import math
from functools import lru_cache

from ..data import hpd, hpd_num, hpd_values
from ..figures import FIGURES
from ..figures.hpd_parts import DeadLayer, Tube, deposit_8kev
from ..scene import scene
from ..theme import *
from ..widgets import (Plot, arrow, badge, boxed, clamp, header, legend_row, pulse_shape, ramp, scatter01, tick_text, wave)
from .hpd_common import TITLE, card, hist, trials

card(1, "hpd1_title", "ハイブリッド光検出器 (HPD)", "第 1 部 原理とゲイン", "須山論文 (2002) と Geant4 のシミュレーションで学ぶ", TITLE)
card(1, "hpd1_ch0", "0. 導入", "HPD とは、PMT・APD との違い")
card(1, "hpd1_ch1", "1. 構造とゲインの内訳", "4 つの部品と、ゲインのかけ算")
card(1, "hpd1_ch2", "2. 電子打ち込み", "Si の中で電子がエネルギーを落とす")
card(1, "hpd1_ch3", "3. デッド層と収集効率", "表面で失われる電子と、収集効率 η(z)")
card(1, "hpd1_end", "第 1 部 おわり", "次は 第 2 部 なだれ増倍と波高分布", "", TITLE)

DEPTHS = [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]


# ------------------------------------------------ 0 章 導入
def photoelectron_peaks(c, x, y, lf, a):
    """光電子の数ごとに山が分かれた波高分布 (イメージ)。平均 1.8 個のポアソン分布で、幅は √k に比例"""
    w, h, n, mean = 440, 280, 220, 1.8
    px, py = x + 10, y + 30
    c.rect(px, py, w, h, PANEL, 0.55 * a)
    c.frame(px, py, w, h, FRAME, a, 1.5)

    def height(u):
        return sum(math.exp(-mean) * mean**k / math.factorial(k) * math.exp(-((u - k) / s) ** 2 / 2) / s
                   for k in range(1, 7) for s in [0.11 * math.sqrt(k)])
    c.polyline([(px + i / n * w, py + h - 12 - height(i / n * 6) * 92) for i in range(int(n * ramp(lf, 10, 120)) + 1)], SIM, a, 2.5)
    for k in range(1, 6):
        c.text(str(k), px + k / 6 * w, py + h + 20, 15, DIM, a, al="C")
    c.text("光電子の数 (波高)", px + w / 2, py + h + 44, 15, FG, a, al="C")
    c.text("イメージ (実測ではない)", px + w - 8, py + 22, 14, DIM, a, al="R")


@scene("i_hpd", "HPD とは", 1140, [0, 180, 420, 660, 900], part=1)
def i_hpd(c, f, p):
    header(c, "HPD とは", "ハイブリッド光検出器 (Hybrid Photo-Detector)")
    FIGURES["hpd_tube"](loop=False).draw(c, f)
    badge(c, "模式図")
    a, rx, ry, tube = p(p.pg, 5, 20), 760, 120, FIGURES["hpd_tube"].tube
    if p.pg == 0:
        boxed(c, rx, ry + 40, 460, 80, ["光電面 + 半導体 (AD)", "を 1 本の真空管に"], GOLD, a, 22)
        boxed(c, rx, ry + 160, 460, 80, ["光電子を高電圧で AD に打ち込む", "打ち込みとなだれで 2 段に増やす"], SIM, p(0, 40, 20), 18)
    elif p.pg == 1:                                 # 8 × 8 画素 (有効面 16 mm 角)
        gx, gy, s = rx + 80, ry + 30, 36
        for i in range(64):
            k = p(1, 5 + i, 12) * a
            x, y = gx + i % 8 * s + 2, gy + i // 8 * s + 2
            c.rect(x, y, s - 4, s - 4, SIM, 0.35 * k)
            c.frame(x, y, s - 4, s - 4, SIM, 0.8 * k)
        c.text("2 mm 角の画素 × 64 (8 × 8)", gx + 4 * s, gy + 8 * s + 34, 18, FG, a, True, "C")
        c.text("有効面 16 mm 角", gx + 4 * s, gy + 8 * s + 60, 16, DIM, a, al="C")
    elif p.pg == 2:
        boxed(c, rx, ry + 30, 460, 100, ["ゲイン 約 5 万倍", "単一光子を検出できる"], GOLD, a, 24)
        boxed(c, rx, ry + 170, 460, 100, ["時間分解能 100 ps より良い", "光電面と AD の間は 1 本の加速だけ"], SIM, p(2, 40, 20), 22)
    elif p.pg == 3:
        photoelectron_peaks(c, rx, ry, p.lf, a)
    else:                                           # 磁場の向きは説明のためのイメージ
        for i in range(5):
            y = tube.y + 30 + i * 60
            arrow(c, tube.x + 30, y, tube.x + tube.w - 30, y, BFIELD, 0.35 * a, 2)
        c.text("B", tube.x + tube.w - 20, tube.y - 10, 22, BFIELD, a, True, "C")
        boxed(c, rx, ry + 80, 460, 110, ["1.5 T の磁場の中でも動く"], BFIELD, a, 22)


def _pmt_column(c, x, y, lf, a):
    """ダイノードで数倍ずつ (1 段目が小さい)"""
    for s in range(7):
        yy, k = y + 90 + s * 48, ramp(lf, 20 + s * 18, 15) * a
        c.rect(x + 40, yy, 60, 30, GOLD, 0.25 * k)
        c.frame(x + 40, yy, 60, 30, GOLD, 0.8 * k, 1.2)
        c.text(str(s + 1), x + 70, yy + 21, 14, FG, k, al="C")
        for i in range(min(4**s, 60)):              # 4 倍ずつ。描くのは 60 個まで
            c.circle(x + 120 + i % 30 * 7.5, yy + 8 + i // 30 * 12, 2.6, ELEC, k)
    c.text("初段は数倍だけ → ゆらぎが残る", x + 190, y + 445, 16, FG, a, al="C")


def _apd_column(c, x, y, lf, a):
    """なだれだけで増やす (1 回ごとの増え方が大きくばらつく)"""
    bx, by, bw, bh = x + 40, y + 90, 300, 250
    c.rect(bx, by, bw, bh, IONIZE, 0.08 * a)
    c.text("なだれ増倍層", bx + bw / 2, by + bh + 26, 15, IONIZE, a, al="C")
    for i in range(10):
        h = 30 + bh * 0.8 * min(-math.log(1 - scatter01(i * 7 + 3)) / 2.5, 1)
        c.rect(bx + 15 + i * 28, by + bh - h, 18, h, ELEC, 0.75 * ramp(lf, 20 + i * 14, 10) * a)
    c.text("同じ 1 個でも出力がばらつく", x + 190, y + 410, 16, FG, a, al="C")
    c.text("→ 過剰雑音が大きい", x + 190, y + 438, 16, FG, a, al="C")


def _hpd_column(c, x, y, lf, a):
    """打ち込みで約 1,000 倍、なだれで仕上げる"""
    k1, k2 = ramp(lf, 20, 25) * a, ramp(lf, 60, 25) * a
    boxed(c, x + 40, y + 90, 300, 100, ["① 打ち込み", "1 段で約 1,000 倍"], GOLD, k1, 22)
    arrow(c, x + 190, y + 200, x + 190, y + 245, DIM, k1, 2)
    boxed(c, x + 40, y + 255, 300, 100, ["② なだれ", "数十倍で仕上げる"], IONIZE, k2, 22)
    c.text("初段が大きい → ゆらぎが小さい", x + 190, y + 410, 16, FG, k2, al="C")


@scene("i_compare", "PMT・APD との違い", 960, [0, 240, 480, 720], part=1)
def i_compare(c, f, p):
    header(c, "PMT・APD との違い", "増やし方と、増倍のゆらぎ")
    for k, (x, name, col) in enumerate([(60, "PMT", _pmt_column), (450, "APD", _apd_column), (840, "HPD", _hpd_column)]):
        a = p(k, 0 if k else 10) * (0.25 if p.pg == 3 else 1)
        if a > 0:
            c.rect(x, 100, 380, 470, PANEL, 0.6 * a)
            c.frame(x, 100, 380, 470, GOLD if p.pg == k else FRAME, a, 2.5 if p.pg == k else 1.5)
            c.text(name, x + 190, 140, 28, FG, a, True, "C")
            col(c, x, 100, f - p.starts[k], a)
    if p.pg == 3:
        for k, (part, t, col) in enumerate([("第 1 部", "原理とゲイン", GOLD), ("第 2 部", "なだれと波高分布", SIM), ("第 3 部", "X 線フィードバック", SIM2)]):
            boxed(c, 120 + k * 360, 260, 320, 120, [part, t], col, p(3, 5 + k * 20) * p(3, 5), 26)


# ------------------------------------------------ 1 章 構造とゲインの内訳
def _pairs(c, t, lf, avalanche):
    """AD の中の電子正孔対。avalanche なら、増倍層で増える"""
    mx = t.ax + t.aw * 0.57
    for i in range(90):
        y = t.ay0 + 10 + scatter01(i * 2) * (t.ay1 - t.ay0 - 20)
        born = t.ax + t.aw * 0.12 + scatter01(i * 2 + 1) * t.aw * 0.10
        if not avalanche:
            k = ramp(lf, i // 3, 8)
            c.circle(born + min(lf * 0.05, 4), y, 2.6, ELEC, k)
            c.circle(born - 4, y + 3, 2.6, HOLE, 0.8 * k)
            continue
        s = clamp((lf - 10) / 80)
        x = born + (mx + 4 - born) * s
        c.circle(x, y, 2.6, ELEC)
        if s >= 1:
            u = clamp((lf - 90) / 60)
            for j in (-1, 0, 1):
                c.circle(x + u * t.aw * 0.25, y + j * 5 * u, 2.2, ELEC, u)
    if avalanche:
        c.rect(mx, t.ay0, t.aw * 0.22, t.ay1 - t.ay0, IONIZE, 0.12 * (0.5 + 0.5 * math.sin(lf * 0.15)))


def _pulse_inset(c, lf):
    x, y, w, h, a, n = 940, 500, 260, 100, ramp(lf, 10, 20), 100
    c.rect(x, y, w, h, PANEL, 0.8 * a)
    c.frame(x, y, w, h, FRAME, a, 1.2)
    c.polyline([(x + 10 + i / n * (w - 20), y + h - 12 - pulse_shape(i / n * 10 - 2) * (h - 30) * 1.3)
                for i in range(int(n * ramp(lf, 20, 80)) + 1)], GOLD, a, 2.5)
    c.text("⑤ 出力パルス", x + 10, y - 8, 16, GOLD, a, True)


@scene("s_struct", "HPD の構造と動作", 1440, [0, 240, 480, 720, 960, 1200], part=1)
def s_struct(c, f, p):
    header(c, "HPD の構造と動作", "光子 1 個が出力パルスになるまで")
    badge(c, "模式図")
    t, lf = Tube(80, 110, 1120, 320), p.lf
    t.draw(c, 1 + lf // 55 % 4 if p.pg == 0 else min(p.pg + 1, 4))
    cx, ax, my, a = t.cx, t.ax, t.my, p(p.pg, 10, 20)
    if p.pg == 1:
        q = lf % 120
        if q < 40:
            wave(c, t.x - 30, t.x - 30 + (cx - t.x + 30) * q / 40, my)
        else:
            k = (q - 40) / 80
            c.ring(cx, my, 6 + 30 * k, PHOTON, 1 - k, 2)
            c.circle(cx + 10 + 60 * k, my, 6, ELEC)
        c.text("① 光子 → 光電子 1 個", cx + 30, my - 40, 20, FG, a, True)
    elif p.pg == 2:
        k = min(lf % 100 / 70, 1)
        x = cx + (ax - cx) * k * k
        c.circle(x, my, 9, ELEC, 0.3)
        c.circle(x, my, 5.5, ELEC)
        arrow(c, x + 10, my, x + 14 + 80 * k, my, ELEC, 0.7, 2)     # 速いほど長い
        c.text("② −8 kV で加速", (cx + ax) / 2, my - 60, 22, FG, a, True, "C")
        c.text("AD に入るときは 8 keV", ax - 20, my + 70, 18, GOLD, p(2, 40, 20), True, "R")
    elif p.pg == 3:
        _pairs(c, t, lf, False)
        c.text("③ 約 3.6 eV ごとに 1 組 → 千個以上", ax - 30, t.ay0 - 10, 20, FG, a, True, "R")
    elif p.pg == 4:
        _pairs(c, t, lf, True)
        c.text("④ 高い電界でなだれ増倍", ax - 30, t.ay0 - 10, 20, IONIZE, a, True, "R")
    elif p.pg == 5:
        _pairs(c, t, 400, True)
        _pulse_inset(c, lf)


# 論文・ハンドブックの値 (シミュレーションではない)。字幕と同じ出典
# 須山論文 (2002): なだれは数十倍、全体 約 5 万倍。『光電子増倍管 その基礎と応用 第4版』12.1 節: 約 1,500 倍、約 80 倍、約 12 万倍
PRODUCTS = [("須山論文の HPD (2002)", "1,190", "数十", "約 5 万"), ("今の製品 (ハンドブック)", "約 1,500", "約 80", "約 12 万")]


@scene("s_gain", "ゲインの内訳", 1680, list(range(0, 1680, 240)), part=1)
def s_gain(c, f, p):
    header(c, "ゲインの内訳", "打ち込みゲイン × なだれゲイン")
    pg, a0 = p.pg, p(0, 5)
    now = 0 if pg <= 3 else 1 if pg == 4 else 2
    for k, (s, col) in enumerate([("打ち込みゲイン m_EB", GOLD), ("なだれゲイン M", IONIZE), ("全体のゲイン", SIM)]):
        boxed(c, 70 + k * 400, 95, 330, 64, [s], col if k == now and pg > 0 else DIM, a0, 22)
    c.text("×", 435, 137, 32, FG, a0, True, "C")
    c.text("=", 835, 137, 32, FG, a0, True, "C")
    ideal = hpd_num(1, "ideal")
    meas = hpd("ebgain_vs_voltage").series("energy_keV", 8, "energy_keV", "measured")[0][1]
    P = Plot(160, 220, 520, 340, 0, 1, 0, 2500)

    def bar(x, v, col, a, label):
        if a > 0:
            top = P.py(v * a)
            c.rect(P.px(x) - 60, top, 120, P.y + P.h - top, col, 0.75 * a)
            c.text(tick_text(round(v)), P.px(x), top - 10, 20, FG, a, True, "C")
            c.text(label, P.px(x), P.y + P.h + 24, 15, FG, a, al="C")
    P.axes(c, "", "打ち込みゲイン (8 keV)", [], range(0, 2501, 500), p(1))
    bar(0.25, ideal, GRID, p(1), "理想 (8000 ÷ 3.6)")
    bar(0.72, meas, GOLD, p(2), "実測 (須山 Fig. 6.3)")
    if (a := p(3)) > 0:
        x, top, h = P.px(0.72), P.py(ideal), P.py(meas) - P.py(ideal)
        c.rect(x - 60, top, 120, h, SIM2, 0.18 * a)
        c.frame(x - 60, top, 120, h, SIM2, 0.8 * a, 1.5)
        c.text("後方散乱", x + 68, top + h * 0.35, 15, SIM2, a, True)
        c.text("+ デッド層", x + 68, top + h * 0.35 + 22, 15, SIM2, a, True)
    if (a := p(4)) > 0:
        x, y = 760, 230
        xs = [x, x + 200, x + 300, x + 390]
        for s, xx in zip(["", "打ち込み", "なだれ", "全体"], xs):
            c.text(s, xx, y, 16, DIM, a)
        for r, row in enumerate(PRODUCTS):
            ar, yy = a if r == 0 else p(6), y + 50 + r * 60
            for k, s in enumerate(row):
                if k < 3 or pg >= 5:
                    c.text(s, xs[k], yy, 18 if k else 15, GOLD if k else FG, ar, k > 0)
            c.line(x, yy + 18, x + 480, yy + 18, GRID, ar * 0.6)
        c.text("論文は −8 kV の値。論文とハンドブックの値 (シミュレーションではない)", x, y + 190, 13, DIM, a)


V_TH, W_FIT = 4.2, 3.2       # 須山論文 式 6.4: 打ち込みゲイン = (V − 4.2 kV) / 3.2 eV


@scene("s_line", "打ち込みゲインと電圧", 960, [0, 240, 480, 720], part=1)
def s_line(c, f, p):
    header(c, "打ち込みゲインと電圧", "須山論文 Fig. 6.3")
    P, a, lx = Plot(130, 110, 700, 420, 0, 10, 0, 1600), p(0, 5), 870

    def gain(v):
        return (v - V_TH) * 1000 / W_FIT
    P.axes(c, "光電面の電圧の大きさ (kV)", "打ち込みゲイン", range(0, 11, 2), range(0, 1601, 400), a)
    P.line(c, [(v, gain(v)) for v in (V_TH + (9.3 - V_TH) * i / 60 for i in range(61))], GOLD, p(0, 30, 20), 2.5, p(0, 30, 60))
    P.points(c, hpd("ebgain_vs_voltage").xy("energy_keV", "measured"), PAPER, a, 6)
    legend_row(c, lx, 150, PAPER, "実測 (須山 Fig. 6.3)", True, a)
    legend_row(c, lx, 180, GOLD, "直線 (論文の式 6.4)", a=p(0, 30, 20))
    if (b := p(1)) > 0:
        c.rect(P.x, P.y, P.px(V_TH) - P.x, P.h, SIM2, 0.08 * b)
        P.vmark(c, V_TH, SIM2, b, "4.2 kV")
        c.text("ここより下は", lx, 260, 18, SIM2, b)
        c.text("急に小さくなる", lx, 286, 18, SIM2, b)
    if (b := p(2)) > 0:                             # 傾きの三角 (7 → 9 kV)
        c.polyline([(P.px(7), P.py(gain(7))), (P.px(9), P.py(gain(7))), (P.px(9), P.py(gain(9)))], SIM, b, 2)
        c.text("1 kV ごとに 1000 eV ÷ 3.2 eV", lx, 350, 18, SIM, b, True)
        c.text("≈ 310 倍ずつ増える", lx, 376, 18, SIM, b)
        c.text("理論値 3.6 eV より小さい", lx, 402, 16, DIM, b)
    boxed(c, lx, 440, 360, 90, ["しきい値は デッド層の厚さで", "決まると考えられる"], SIM2, p(3), 18)


# ------------------------------------------------ 2 章 電子打ち込み
def _walk(seed):
    """模式図の電子の道すじ [(深さ, 横) μm] と、真空へ出たか。見せるためのもので、計算結果ではない"""
    pts, e, ang, z, y, k = [(0, 0)], 8.0, (scatter01(seed * 31 + 1) - 0.5) * 0.6, 0.0, 0.0, 0
    while e > 0.3 and len(pts) < 400:
        k += 1
        u1, u2 = max(scatter01(seed * 1000 + k * 2), 1e-4), scatter01(seed * 1000 + k * 2 + 1)
        ang += math.sqrt(-2 * math.log(u1)) * math.cos(math.tau * u2) * 0.85 * math.sqrt(8 / e)
        ds = 0.035 * (e / 8) ** 0.6
        z, y = z + ds * math.cos(ang), y + ds * math.sin(ang)
        pts.append((z, y))
        if z < 0:
            return [*pts, (z - 0.25 * abs(math.cos(ang)), y + 0.25 * math.sin(ang))], True
        e -= 0.22 * (8 / e) ** 0.25
    return pts, False


@lru_cache(None)
def _tracks():
    """描く 16 本。1 本目は一番奥まで入る道すじ、跳ね返る 3 本の割合は計算した確率 (約 19%) に合わせた"""
    walks = [_walk(i) for i in range(64)]
    stay = sorted((t for t in walks if not t[1]), key=lambda t: -max(q[0] for q in t[0]))
    back = [t for t in walks if t[1]]
    rest = stay[1:13]
    return [stay[0], *rest[:3], back[0], *rest[3:7], back[1], *rest[7:], back[2]]


@scene("e_track", "Si の中の電子", 960, [0, 240, 480, 720], part=1)
def e_track(c, f, p):
    header(c, "Si の中の電子", "8 keV の電子が止まるまで")
    badge(c, "模式図")
    sx, sy, scale = 520, 340, 560                   # 表面の x、中心の y、1 μm の長さ
    c.rect(sx, 100, 1240 - sx, 500, SI, 0.9)
    c.text("Si (AD の表面)", sx + 14, 126, 16, FG, 1, True)
    c.text("真空", sx - 20, 126, 16, DIM, al="R")
    c.line(sx, 100, sx, 600, SI_P, 1, 4)
    arrow(c, 120, sy, sx - 10, sy, ELEC, p(0, 0, 30), 2.5)
    c.text("8 keV の電子", 130, sy - 16, 18, ELEC, p(0, 0, 30), True)
    for i, (pts, back) in enumerate(_tracks()[:1 + p.lf // 12 if p.pg == 3 else 1]):
        xy = [(sx + z * scale, sy + y * scale) for z, y in pts]
        n = int(len(xy) * (p(0, 20, 180) if i == 0 else p(3, i * 12, 25)))
        c.polyline(xy[:n], SIM2 if back else ELEC, 0.7 if i else 1, 1.4 if i else 2.2)
        if i == 0:
            if 0 < n < len(xy):
                c.circle(*xy[n - 1], 5, ELEC)
            for k in range(1, int(len(xy) * p(2, 0, 60)) if p.pg >= 2 else 0):      # 道すじに沿った電子正孔対
                x, y, o = *xy[k], (scatter01(k * 3) - 0.5) * 10
                c.circle(x + o, y - 4, 2, ELEC, 0.9)
                c.circle(x - o, y + 4, 2, HOLE, 0.9)
    if (a := p(1)) > 0:
        c.line(sx, 560, sx + scale, 560, GOLD, a, 2.5)
        for k in range(5):
            x = sx + scale * k / 4
            c.line(x, 554, x, 566, GOLD, a, 2)
            c.text(tick_text(k * 0.25), x, 584, 14, GOLD, a, al="C")
        c.text("深さ (μm)", sx + scale + 20, 565, 15, GOLD, a)
    if p.pg == 2:
        legend_row(c, 120, 430, ELEC, "電子", True)
        legend_row(c, 120, 460, HOLE, "正孔", True)
        c.text("約 3.6 eV ごとに 1 組", 120, 500, 18, FG, p(2), True)
    elif p.pg == 3:
        boxed(c, 60, 400, 400, 100, ["須山論文: PENELOPE で計算", "この研修: Geant4 で計算し直した"], GOLD, p(3), 18)
        legend_row(c, 60, 540, SIM2, "真空へ出た電子 (後方散乱)", a=p(3, 40))


@scene("e_depth", "深さごとの付与", 1200, [0, 240, 480, 720, 960], part=1)
def e_depth(c, f, p):
    header(c, "深さごとのエネルギー付与", "須山論文 Fig. A1.1 を Geant4 で計算")
    sim, paper, lx = hpd("fig_a1_1_sim"), hpd("fig_a1_1_paper"), 910
    P = Plot(120, 110, 760, 420, 0, 1.2, 0, 25)
    P.axes(c, "表面からの深さ (μm)", "付与 (eV/nm、光電子 1 個あたり)", DEPTHS, range(0, 26, 5), p(0, 5))
    for k, (e, col) in enumerate([(4, SIM3), (6, SIM2), (8, SIM), (10, SIM4)]):
        s = sim.series("energy_keV", e, "depth_um", "edep_eV_per_nm")
        at = (0, 20) if e == 8 else (2, k * 20)
        P.line(c, s, col, p(*at, 20), 3 if e == 8 else 2.2, p(*at, 80))
        legend_row(c, lx, 150 + k * 30, col, f"{e} keV (Geant4)", a=p(*at, 20))
        P.points(c, paper.series("energy_keV", e, "depth_um", "edep_eV_per_nm"), col, p(3, k * 15, 20), 3.5)
        if e == 8 and p.pg >= 1:                    # 付与が最大の深さ
            z, v = max(s, key=lambda q: q[1])
            P.vmark(c, z, GOLD, p(1), f"{z:.2f} μm")
            c.circle(P.px(z), P.py(v), 7, GOLD, p(1))
    a = p(3, 0, 20)
    legend_row(c, lx, 290, PAPER, "点: 須山論文 (読み取り)", True, a)
    c.text(f"差の RMS {hpd_values(1)['a11_rms']} eV/nm 以下", lx, 330, 18, FG, a, True)
    c.text("読み取り誤差 約 0.2 eV/nm", lx, 356, 15, DIM, a)
    boxed(c, lx - 10, 400, 340, 110, ["MscThetaLimit = 0", "弾性散乱を 1 回ずつ扱う", "(設定しないと合わない)"], SIM2, p(4), 18)


PAPER_BACK = 20     # 須山論文 Appendix 1 (p.102): 後方散乱 約 20%


@scene("e_back", "後方散乱", 1200, [0, 240, 480, 720, 960], part=1)
def e_back(c, f, p):
    header(c, "後方散乱", "Si の浅い所で跳ね返る電子")
    sx, bs8 = 380, hpd_num(1, "bs8") / 100
    c.rect(sx, 110, 120, 440, SI, 0.9)
    c.line(sx, 110, sx, 550, SI_P, 1, 4)
    c.text("Si", sx + 60, 135, 18, FG, 1, True, "C")
    c.text("模式図", 60, 135, 14, DIM)
    for i in range(120):                            # 跳ね返る割合は、計算した確率と同じ
        t = (f - i * 8) % 960
        if f < i * 8 or t > 70:
            continue
        y, u = 150 + scatter01(i * 5) * 380, (t - 40) / 30
        if t < 40:
            c.circle(60 + (sx - 60) * t / 40, y, 4, ELEC)
        elif scatter01(i * 7 + 1) < bs8:
            c.circle(sx - (sx - 80) * u, y - 120 * u * (scatter01(i) - 0.5), 4, SIM2, 1 - u * 0.3)
        else:
            c.circle(sx + 8 + 50 * u, y + 20 * (scatter01(i * 3) - 0.5) * u, 3, ELEC, 1 - u)
    legend_row(c, 60, 580, SIM2, "跳ね返った電子", True)
    P, a = Plot(660, 130, 540, 360, 0, 13, 0, 40), p(1)
    P.axes(c, "電子のエネルギー (keV)", "後方散乱の確率 (%)", range(0, 13, 2), range(0, 41, 10), a)
    P.line(c, [(2, PAPER_BACK), (12, PAPER_BACK)], PAPER, a * 0.9)
    c.text("論文: 約 20% (2〜12 keV)", P.px(12), P.py(PAPER_BACK) - 12, 15, PAPER, a, al="R")
    c.text("持ち去るエネルギーは入射の約 65% (論文)", P.x, P.y + P.h + 74, 15, DIM, a)
    if p.pg == 2:
        c.rect(P.px(2), P.y, P.px(12) - P.px(2), P.h, GOLD, 0.08 * p(2))
    if p.pg >= 3:
        s = hpd("ebgain_vs_voltage").xy("energy_keV", "backscatter_percent")
        at8 = next(q for q in s if q[0] == 8)
        P.line(c, s, SIM, p(3), 2.5, p(3, 0, 60))
        P.points(c, [at8], SIM, p(3), 6)
        c.text(f"Geant4: {at8[1]:.0f}%", P.px(8), P.py(at8[1]) + 30, 17, SIM, p(3), True, "C")
    boxed(c, 60, 440, 300, 90, ["跳ね返った分は", "電子正孔対にならない"], SIM2, p(4), 18)


@scene("e_formula", "計算の式", 1590, [0, 270, 540, 780, 1050, 1320], part=1)
def e_formula(c, f, p):
    header(c, "打ち込みゲインの計算", "Geant4 の付与 × 収集効率")
    boxed(c, 240, 92, 800, 64, ["m_EB = Σ ΔE(z) × η(z) ÷ 3.6 eV"], GOLD, p(0, 5), 28)
    if p.pg == 0:
        c.text("深さ z ごとに「落としたエネルギー × 集まる確率」を足し、3.6 eV で割る", 640, 220, 20, FG, p(0, 40), al="C")
    elif p.pg == 1:
        a, w, s = p(1), hpd_num(1, "w") / 1000, deposit_8kev()
        P = Plot(140, 200, 760, 330, 0, 1.2, 0, 15)
        P.axes(c, "表面からの深さ z (μm)", "ΔE (eV/nm、8 keV)", DEPTHS, range(0, 16, 5), a)
        P.stairs(c, [z - 0.01 for z, _ in s], 0.02, [v for _, v in s], SIM, a, 1.5, 0.35)
        P.line(c, [(i / 100, min(i / 100 / w, 1) * 15) for i in range(121)], GOLD, a, 3, a)     # η は右の目盛り
        x = P.x + P.w
        c.text("η(z) (右の目盛り、0〜1)", x + 26, P.py(15) + 24, 15, GOLD, a, True)
        c.text("1", x + 10, P.py(15) + 5, 14, GOLD, a)
        c.text("0", x + 10, P.py(0) + 5, 14, GOLD, a)
        c.text(f"W = {w * 1000:.0f} nm", P.px(w), P.y - 8, 14, GOLD, a, al="C")
        legend_row(c, 940, 300, SIM, "ΔE: Geant4 で計算", a=a)
        legend_row(c, 940, 330, GOLD, "η: あとで掛ける", a=a)
    elif p.pg == 2:
        for k, (lines, col) in enumerate([(["Geant4 (1 回だけ)", "電子ごとの ΔE(z) を保存"], SIM),
                                          (["η(z) を掛けて足す", "条件を変えて何度でも"], GOLD),
                                          (["ゲインと波高分布", "デッド層を変えて比べる"], SIM2)]):
            if k:
                arrow(c, 10 + k * 400, 315, 70 + k * 400, 315, DIM, p(2, k * 30), 2.5)
            boxed(c, 80 + k * 400, 260, 320, 110, lines, col, p(2, k * 30), 20)
    else:
        boxed(c, 80, 220, 520, 130, ["① できる対の数のゆらぎ", "分散 = F_a × N (Fano 因子 F_a ≈ 0.12)"], SIM, p(3), 20)
        boxed(c, 680, 220, 520, 130, ["② 1 個ずつ集まるかどうか", "二項分布: 分散 = N η (1 − η)"], SIM2, p(4), 20)
        boxed(c, 240, 410, 800, 120, ["分散 = F_a Σ N η² + Σ N η (1 − η)", "設計資料で導いた式 (論文の式ではない)"], GOLD, p(5), 24)


# ------------------------------------------------ 3 章 デッド層と収集効率
STEP = 0.235        # 須山論文の階段の形の厚さ (μm)。sim_step235 の列と同じ


@scene("d_layer", "デッド層", 960, [0, 240, 480, 720], part=1)
def d_layer(c, f, p):
    header(c, "デッド層", "AD の表面で電子正孔対が失われる層")
    fig = DeadLayer(loop=False)
    fig.draw(c, f)
    c.text("ここでできた対は、すぐ再結合しやすい", fig.plot.px(fig.DEAD_UM) + 14, fig.plot.y + fig.plot.h + 22, 16, FG, p(1))
    P = Plot(160, 380, 1000, 160, 0, 1.2, 0, 15)    # 上の模式図と、横軸 (深さ) をそろえる
    P.axes(c, "表面からの深さ (μm)", "付与 (eV/nm、8 keV、Geant4)", DEPTHS, range(0, 16, 5), p(2))
    P.line(c, deposit_8kev(), SIM, p(2), 2.5, p(2, 0, 60))
    P.line(c, [(0, 0), (STEP, 0), (STEP, 15), (1.2, 15)], GOLD, p(3), 2.5)
    c.text("論文の見積もり: 階段の形の η", P.px(0.62), P.py(11), 16, GOLD, p(3), True)
    c.text("ある厚さまで η = 0 (集まらない)、その先は η = 1", P.px(0.62), P.py(11) + 24, 15, GOLD, p(3))


def _log(pts):
    """対数の目盛り (10 より小さい点は除く)"""
    return [(x, math.log10(y)) for x, y in pts if y >= 10]


@scene("d_eta", "収集効率", 1920, list(range(0, 1920, 240)), part=1)
def d_eta(c, f, p):
    header(c, "収集効率 η(z)", "標準の式 η = z/W (Finkelstein 式 2.47)")
    v, w, t = hpd_values(1), hpd_num(1, "w") / 1000, hpd("ebgain_vs_voltage")
    L = Plot(110, 120, 470, 330, 0, 1.2, 0, 1.1)
    L.axes(c, "表面からの深さ z (μm)", "収集効率 η(z)", DEPTHS, [0, 0.25, 0.5, 0.75, 1], p(0, 5))
    L.line(c, [(i / 100, min(i / 100 / w, 1)) for i in range(121)], SIM, p(1), 3, p(1, 0, 60))
    L.vmark(c, w, SIM, p(1), f"W = {v['w']} nm")
    for k, s in enumerate(["仮定: p+ 層に電界はない", "電子は拡散だけで動く", "表面に着いた電子は再結合する"]):
        c.text(s, L.x, 535 + k * 26, 16, FG, p(2, k * 20, 20))
    R = Plot(720, 120, 480, 330, 0, 10, 1, 3.5)
    R.axes(c, "光電面の電圧の大きさ (kV)", "打ち込みゲイン (対数)", range(0, 11, 2), {1: "10", 2: "100", 3: "1,000"}, p(3))
    R.line(c, _log(t.xy("energy_keV", "sim_linear")), SIM, p(4), 3, p(4, 0, 60))
    legend_row(c, R.x + 20, R.y + 30, SIM, f"η = z/W (W = {v['w']} nm)", a=p(4))
    R.line(c, _log(t.xy("energy_keV", "sim_step235")), SIM2, p(6), 3, p(6, 0, 60))
    legend_row(c, R.x + 20, R.y + 60, SIM2, "階段の形 (235 nm)", a=p(6))
    L.line(c, [(0, 0), (STEP, 0), (STEP, 1), (1.2, 1)], SIM2, p(6), 2.5)
    R.points(c, _log(t.xy("energy_keV", "measured")), PAPER, p(3), 5.5)
    legend_row(c, R.x + 20, R.y + 90, PAPER, "実測 (須山 Fig. 6.3)", True, p(3))
    c.text(f"差の RMS: η = z/W は {v['w_rms']}", R.x, 535, 17, SIM, p(4), True)
    if p.pg == 5:
        c.text("表面の再結合を有限にした式でも、ほぼ同じ", R.x, 561, 16, FG, p(5))
    c.text(f"差の RMS: 階段の形は {v['step_rms']} (低い電圧が合わない)", R.x, 561, 17, SIM2, p(6), True)
    boxed(c, 370, 520, 320, 80, ["W は実効値", "p+ 層の実際の厚さとは限らない"], GOLD, p(7), 18)


@scene("d_hist", "波高分布", 1440, list(range(0, 1440, 240)), part=1)
def d_hist(c, f, p):
    header(c, "1 光電子ごとの収集電子数", "8 keV、W = 453 nm (Geant4 + η = z/W)")
    v, rx, a = hpd_values(1), 950, p(0, 5)
    lows, width, (vals,) = hist("pulse_height_8keV", "percent_W453nm")
    P = Plot(120, 110, 800, 400, 0, 2600, 0, 4)
    P.axes(c, "集まった電子の数 (光電子 1 個あたり)", f"割合 (% / {width:.0f} 個)", range(0, 2501, 500), range(5), a)
    n = int(len(lows) * p(0, 20, 90))
    P.stairs(c, lows[:n], width, vals[:n], SIM, a, 2, 0.35)
    trials(c, "pulse_height_8keV", rx, 140, a)
    pk = hpd_num(1, "pk453")
    P.vmark(c, hpd_num(1, "ideal"), GOLD, p(1), "上限")
    c.text(f"上限 {v['ideal']} 個 (8000 ÷ 3.6)", rx, 190, 17, GOLD, p(1), True)
    P.vmark(c, pk, SIM, p(2), "ピーク")
    c.text(f"ピーク 約 {v['pk453']} 個", rx, 230, 17, SIM, p(2), True)
    c.text(f"分解能 約 {v['res453']}%", rx, 256, 17, SIM, p(2))
    if (b := p(3)) > 0:
        x0, x1 = P.px(200), P.px(pk * 0.8)
        c.rect(x0, P.y, x1 - x0, P.h, SIM3, 0.10 * b)
        c.text("台地", (x0 + x1) / 2, P.y + 30, 18, SIM3, b, True, "C")
        c.text("台地: 浅い所に落とした電子", rx, 306, 16, SIM3, b)
    if (b := p(4)) > 0:
        c.rect(P.x, P.y, P.px(50) - P.x + 2, P.h, SIM2, 0.25 * b)
        c.text("0 付近", P.x + 24, P.y + 60, 16, SIM2, b, True)
        c.text("0 付近: 後方散乱した電子", rx, 336, 16, SIM2, b)
    boxed(c, rx - 10, 380, 300, 110, ["実機では", "電界で戻る電子もある", "(割合は変わりうる)"], DIM, p(5), 17)


@scene("d_design", "設計への示唆", 1440, list(range(0, 1440, 240)), part=1)
def d_design(c, f, p):
    header(c, "設計への示唆", "W の違い (8 keV)" if p.pg < 2 else "光電面の電圧の違い (W = 453 nm)")
    badge(c, "シミュレーション")
    v, rx, xlab = hpd_values(1), 900, "集まった電子の数 (光電子 1 個あたり)"
    if p.pg < 2:
        a, b = p(0, 5), p(0, 30)
        lows, width, (w453, w265) = hist("pulse_height_8keV", "percent_W453nm", "percent_W265nm")
        P = Plot(110, 110, 740, 400, 0, 2600, 0, 7)
        P.axes(c, xlab, f"割合 (% / {width:.0f} 個)", range(0, 2501, 500), range(0, 7, 2), a)
        P.stairs(c, lows, width, w453, SIM, a, 2, 0.2)
        P.stairs(c, lows, width, w265, SIM2, b, 2.5, 0.25)
        legend_row(c, rx, 160, SIM, f"W = {v['w']} nm (須山論文の HPD)", a=a)
        legend_row(c, rx, 192, SIM2, f"W = {v['w_now']} nm (今の製品)", a=b)
        c.text(f"分解能 {v['res453']}% → {v['res265']}%", rx, 250, 20, FG, p(1), True)
        c.text("ピークは右へ、細く高く", rx, 280, 17, FG, p(1))
        trials(c, "pulse_height_8keV", rx, 470, a)
        return
    dim = 0.45 if p.pg >= 3 else 1
    lows, width, rows = hist("pulse_height_by_voltage", "percent_8keV", "percent_10keV", "percent_12keV")
    P = Plot(110, 110, 740, 400, 0, 3600, 0, 7)
    P.axes(c, xlab, f"割合 (% / {width:.0f} 個)", range(0, 3001, 1000), range(0, 7, 2), p(2) * dim)
    for k, (vals, col, name) in enumerate(zip(rows, (SIM, SIM3, GOLD), ("−8 kV", "−10 kV", "−12 kV"))):
        b = p(2, k * 25) * dim
        P.stairs(c, lows, width, vals, col, b, 2.2, 0.15)
        x, y = (rx, 160 + k * 32) if p.pg == 2 else (140 + k * 110, 150)
        legend_row(c, x, y, col, name, a=b)
    if p.pg == 2:
        c.text("ゲイン・分解能・0 付近の割合が", rx, 280, 17, FG, p(2))
        c.text("そろって良くなる", rx, 306, 17, FG, p(2))
    boxed(c, rx - 20, 140, 350, 110, ["深澤論文の多チャンネル試作", "W では合わず、計算 × 0.75 で合う"], SIM2, p(3), 18)
    boxed(c, rx - 20, 270, 350, 110, ["原因は推定", "画素の間などで光電子の約 25% が失われる?"], SIM2, p(4), 17)
    boxed(c, rx - 20, 400, 350, 110, ["設計の勘所", "デッド層を薄く、光電面の電圧を高く"], GOLD, p(5), 18)
