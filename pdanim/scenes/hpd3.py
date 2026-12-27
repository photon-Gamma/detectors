"""HPD の説明 第 3 部: X 線フィードバックとまとめ。値とグラフは script/hpd_data/ から読む。"""

import math
from functools import lru_cache

from ..data import count_text, hpd, hpd_num, hpd_values
from ..figures.hpd_parts import XrayFeedback
from ..scene import scene
from ..theme import *
from ..widgets import Plot, arrow, badge, boxed, clamp, header, legend_row, pulse_shape, scatter01, stack, tick_text, xray
from .hpd_common import TITLE, card

card(3, "hpd3_title", "ハイブリッド光検出器 (HPD)", "第 3 部 X 線による大きなパルスと、まとめ", "ハンドブックと Geant4 の計算で学ぶ", TITLE)
card(3, "hpd3_ch6", "6. X 線フィードバック", "AD で出た X 線が光電面に戻る")
card(3, "hpd3_ch7", "7. まとめ", "設計の勘所と、シミュレーションの使い方")
card(3, "s_end", "第 3 部 おわり", "詳しくは HPD シミュレーション設計資料 (Geant4)", "", TITLE)


def val(k):
    return hpd_values(3)[k]


def rate(e, stage, origin="all"):
    """X 線の数 (光電子 1 万個あたり)"""
    t = hpd("xray_rates")
    return next(v * 1e4 for a, s, o, v in zip(t.num("E0_keV"), t.text("stage"), t.text("origin"), t.num("per_electron"))
                if (a, s, o) == (e, stage, origin))


ENERGIES = (4, 6, 8, 10, 12)


# ------------------------------------------------ 大きなパルス
def _scope(c, f, p_photon, big_every):
    """流れる出力波形 (イメージ)。40 px ごとに確率 p_photon でパルスを置き、big_every 個に 1 個を 100 倍にする"""
    x, y, w, h = 60, 100, 1160, 260
    c.rect(x, y, w, h, PANEL, 0.8)
    c.frame(x, y, w, h, FRAME, 1, 1.5)
    unit, pts = (h - 40) / 25, []
    for i in range(0, w, 2):
        t = i + f * 3
        v = sum((100 if big_every and k % big_every == 7 else 1) * pulse_shape((t - k * 40) / 6)
                for k in range(max(t // 40 - 3, 0), t // 40 + 1) if scatter01(k * 3) < p_photon)
        pts.append((x + i, y + h - 25 - min(v * unit, h - 30)))
    c.polyline(pts, SIM, 1, 1.6)
    c.text("出力波形 (イメージ)", x + 10, y + 20, 14, DIM)


@scene("x_intro", "大きなパルス", 1260, list(range(0, 1260, 180)), part=3)
def x_intro(c, f, p):
    header(c, "大きなパルス", "1 光電子の何十倍ものパルスが混じる")
    pg, a = p.pg, p(p.pg, 5, 20)
    _scope(c, f, {3: 0.9, 4: 0.15}.get(pg, 0.45), 23 if pg <= 1 else 0)
    if pg == 0:
        c.text("ときどき、1 光電子の何十倍ものパルス", 640, 420, 24, FG, a, True, "C")
    elif pg == 6:
        for k, s in enumerate(["しくみ", "Geant4 の計算", "実機との比べ方", "確かめること"]):
            b, x = p(6, 5 + k * 15, 20), 90 + k * 285
            boxed(c, x, 410, 240, 70, [s], XRAY, b, 20)
            if k < 3:
                arrow(c, x + 245, 445, x + 280, 445, DIM, b, 2)
    else:
        lines, col = [(["原因の一つ: X 線フィードバック", "AD で出た X 線が光電面に戻る"], XRAY),
                      (["光電子 1 個あたり 約 1 万分の 1", "製品 (結晶光電面の高速 HPD)、ハンドブック"], GOLD),
                      (["強い光 → 光電子が多い", "X 線も比例して増える"], SIM2),
                      (["単一光子 (フォトンカウンティング)", "発生は少なく、ほとんど問題にならない"], SIM),
                      (["須山論文には X 線の記述がない", "ハンドブックと Geant4 の計算で説明する"], DIM)][pg - 1]
        boxed(c, 340, 400, 600, 100, lines, col, a, 22)


@scene("x_steps", "X 線フィードバックの 4 段階", 1620, [0, 180, 420, 660, 900, 1140, 1380], part=3)
def x_steps(c, f, p):
    header(c, "X 線フィードバックの 4 段階", "イメージ図")
    badge(c, "イメージ図")
    pg, lf = p.pg, p.lf
    if 1 <= pg <= 4:                                # 1 段ずつ。前の段は終わった形、いまの段はくり返す
        steps = [1 if s < pg else clamp(max(lf - 10, 0) % 120 / 90) if s == pg else 0 for s in range(1, 5)]
        labels = [1 if s <= pg else 0.3 for s in range(1, 5)]
    else:                                           # 全体を通しで
        steps = [clamp((lf % 200 - s * 45) / 45) for s in range(4)]
        labels = [p(0, 10 + k * 10, 20) for k in range(4)]
    XrayFeedback(loop=False).steps(c, steps, labels, pg - 1 if pg <= 4 else -1)
    if pg == 5:
        c.text("約 100 個は仮定 (計算していない)", 640, 545, 20, SIM2, p(5), True, "C")
    if pg == 6:                                     # 1 光電子のパルスと、約 100 倍のパルス (イメージ)
        a, x, y, w, h = p(6), 300, 518, 680, 92
        c.rect(x, y, w, h, PANEL, 0.95 * a)
        c.frame(x, y, w, h, FRAME, a, 1.2)
        for x0, amp, col in ((x + 20, 0.01, SIM), (x + 360, 1, XRAY)):
            c.polyline([(x0 + i * 2.4, y + h - 10 - amp * pulse_shape(i / 10 - 1) * (h - 20) / 0.75) for i in range(101)], col, a)
        c.text("1 光電子", x + 250, y + h - 14, 15, SIM, a, True)
        c.text("X 線: 約 100 倍 (イメージ)", x + w - 10, y + 22, 15, XRAY, a, True, "R")


# ------------------------------------------------ X 線の出かた
def _brems(c, p):
    """原子核の近くで曲がって減速する電子と、制動 X 線"""
    nx, ny, t = 640, 330, min(p.lf % 150 / 120, 1)
    c.circle(nx, ny, 14, SIM2)
    c.text("Si 原子核", nx, ny + 44, 16, FG, al="C")
    path = []
    for i in range(61):
        u = i / 60
        ang, r = (u - 0.5) * 2.4, 60 + 380 * abs(u - 0.5) ** 1.4
        path.append((nx + r * math.sin(ang) * (1 if u < 0.5 else 0.6), ny - r * math.cos(ang) * 0.35 - 40))
    if (m := int(len(path) * t)) >= 2:
        c.polyline(path[:m], ELEC, 0.8, 2)
        c.circle(*path[m - 1], 6, ELEC)
    c.text("電子", path[0][0] - 50, path[0][1] - 14, 16, ELEC, 1, True)
    if p.pg == 0:
        c.text("Si の中で減速しながら止まる", 640, 520, 22, FG, p(0, 10, 20), True, "C")
    elif t > 0.55:
        k = min((t - 0.55) / 0.45, 1)
        xray(c, 650, ny - 30, 650 + 250 * k, ny - 170 * k)
        c.text("制動 X 線 (エネルギーは連続)", 920, ny - 180, 20, XRAY, k, True)


def _atom(c, f, p):
    """K 殻の電子がはじき出され、外側の電子が落ちて特性 X 線が出る"""
    ox, oy, pg, lf = 480, 340, p.pg, p.lf
    c.circle(ox, oy, 16, SIM2)
    c.text("Si", ox, oy + 6, 16, BG, 1, True, "C")

    def at(k, i, n, r):
        ang = i / n * math.tau + f * 0.004 * (3 - k)
        return ox + r * math.cos(ang), oy + r * math.sin(ang)
    for k, (name, r, n) in enumerate([("K", 50, 2), ("L", 100, 8), ("M", 150, 4)]):
        c.ring(ox, oy, r, GRID, 0.9, 1.2)
        c.text(name, ox + r * 0.71 + 8, oy - r * 0.71 - 4, 15, DIM, 1, True)
        for i in range(n):
            x, y = at(k, i, n, r)
            if (k, i) == (0, 0):                    # はじき出される K 殻の電子
                t = min(lf / 80, 1) if pg == 2 else 1
                c.circle(x + 320 * t, y - 120 * t, 5, ELEC, 1 if pg == 2 else 0)
                if pg == 3 or (pg == 4 and lf < 80):
                    c.ring(x, y, 6, SIM2, 1, 1.5)
                continue
            if (k, i) == (1, 0) and pg >= 4:        # L 殻から K 殻へ落ちる電子
                t, (tx, ty) = min(lf / 80, 1) if pg == 4 else 1, at(0, 0, 2, 50)
                x, y = x + (tx - x) * t, y + (ty - y) * t
            c.circle(x, y, 5, ELEC)
    rx = 760
    if pg == 2:
        c.text("入ってきた電子が K 殻の電子をはじき出す", rx, 200, 18, FG, p(2, 10, 20), True)
        return
    c.text("K 殻に空席ができる", rx, 200, 18, SIM2, 1, pg == 3)
    if pg >= 4:
        xray(c, ox + 40, oy - 20, ox + 300, oy + 160, 1, clamp((lf - 60) / 60) if pg == 4 else 1)
        c.text("外側の電子が落ちて、決まったエネルギーの X 線", rx, 240, 18, XRAY, 1, pg == 4)
        c.text(f"Si の Kα: 約 {val('si_ka')} keV", rx, 280, 22, XRAY, p(4, 10, 20), True)
    if pg == 5:
        boxed(c, rx, 340, 440, 100, ["多くはオージェ電子を出して終わる", "X 線になるのは一部"], DIM, p(5, 5), 18)


@scene("x_origin", "X 線の出かた", 1500, [0, 180, 420, 660, 900, 1140, 1320], part=3)
def x_origin(c, f, p):
    header(c, "X 線の出かた", "制動 X 線と特性 X 線")
    if p.pg <= 5:
        badge(c, "模式図")
        if p.pg <= 1:
            _brems(c, p)
        else:
            _atom(c, f, p)
        return
    a, P = p(6, 5), Plot(200, 120, 700, 380, 2, 14, 0, 20)
    P.axes(c, "光電子のエネルギー (keV)", "AD から光電面側へ出る X 線 (光電子 1 万個あたり)", ENERGIES, range(0, 21, 5), a)
    for origin, col, name in (("char", XRAY, "特性 X 線"), ("brem", SIM, "制動 X 線")):
        s = [(e, rate(e, "escape", origin)) for e in ENERGIES]
        P.line(c, s, col, a, 2.5, p(6, 10, 60))
        P.points(c, s, col, a)
        c.text(name, P.px(12) + 12, P.py(s[-1][1]) + 5, 16, col, a, True)
    c.text("Geant4 (HPD_Xray)。光電面 Cs 30 μm・距離 3 mm は仮の値", P.x, P.y + P.h + 70, 14, DIM, a)


# ------------------------------------------------ 計算の設定。横から見た形 (縦横同じ縮尺)
MM, AD_Y, CX = 40, 480, 520         # 1 mm の長さ (px)、AD の表面の y、中心の x
HALF, GAP = 8, 3                    # 計算の形 (mm): 16 mm 角、距離 3 mm (HPD_Xray の hpd_xray.cc と同じ)
CATHODE_Y = AD_Y - GAP * MM


def _side_view(c, a=1.0, hi=0):
    """hi: 1 = AD、2 = 光電面 を強調"""
    x0, w = CX - HALF * MM, 2 * HALF * MM
    c.rect(x0, AD_Y, w, 24, SI, a)
    c.frame(x0, AD_Y, w, 24, GOLD if hi == 1 else FRAME, a, 2.5 if hi == 1 else 1.2)
    c.text("AD (Si、16 mm 角)", CX, AD_Y + 46, 16, GOLD if hi == 1 else FG, a, hi == 1, "C")
    c.rect(x0, CATHODE_Y - 6, w, 6, CATHODE, a)
    if hi == 2:
        c.frame(x0 - 2, CATHODE_Y - 8, w + 4, 10, GOLD, a, 2)
    c.rect(x0, CATHODE_Y - 6 - MM, w, MM, GLASS, 0.3 * a)
    c.text("入射窓 (ガラス 1 mm)", CX, CATHODE_Y - MM - 14, 14, DIM, a, al="C")
    c.text("光電面 Cs 30 μm (仮の値)", x0 + w + 14, CATHODE_Y - 2, 15, GOLD if hi == 2 else FG, a, hi == 2)
    bx, mid = x0 - 30, (CATHODE_Y + AD_Y) / 2 + 5
    c.line(bx, CATHODE_Y, bx, AD_Y, GOLD, a, 1.5)
    for y in (CATHODE_Y, AD_Y):
        c.line(bx - 6, y, bx + 6, y, GOLD, a, 1.5)
    c.text("3 mm (仮の値)", bx - 10, mid, 15, GOLD, a, True, "R")
    c.text("真空", CX, mid, 15, DIM, a, al="C")
    c.text("縦横同じ縮尺。光電面の厚さだけ太く描いた", x0, AD_Y + 76, 13, DIM, a)


@scene("x_setup", "計算の設定", 1620, [0, 180, 420, 660, 900, 1140, 1380], part=3)
def x_setup(c, f, p):
    header(c, "計算の設定", "Geant4 (HPD_Xray)、X 線が光電面で吸収されるまで")
    pg, rx = p.pg, 920
    _side_view(c, p(0, 5), pg if pg in (1, 2) else 0)
    if pg == 1:                                     # 光電子は面全体に一様に、垂直に入れる
        for i in range(12):
            c.circle(CX + ((i + 0.5) / 6 - 1) * HALF * MM, AD_Y - 110 + 110 * ((p.lf + i * 7) % 60 / 60), 3.5, ELEC)
    elif pg == 3:
        boxed(c, rx, 140, 320, 110, ["物理モデル", "PENELOPE 系 + 蛍光 X 線", "(打ち込みゲインの計算と同じ系)"], SIM, p(3, 5), 17)
    elif pg == 4:
        a, t = p(4, 5), hpd("xray_rates")
        c.text("光電子のエネルギー", rx, 150, 15, DIM, a)
        c.text("計算した数", rx + 180, 150, 15, DIM, a)
        for k, (e, n) in enumerate(dict.fromkeys(zip(t.num("E0_keV"), t.num("electrons")))):
            c.text(f"{e:.0f} keV", rx, 185 + k * 30, 18, FG, a, e == 8)
            c.text(f"{count_text(n)} 個", rx + 180, 185 + k * 30, 18, GOLD if e == 8 else FG, a, e == 8)
    elif pg == 5:
        boxed(c, rx, 140, 320, 110, ["後方散乱した電子は追っていない", "実機では AD に戻り、", "X 線を足す"], SIM2, p(5, 5), 17)
    elif pg == 6:
        stack(c, p.lf, rx, 90, 320, 60, 10, [(5, ["計算した: X 線の吸収まで"], SIM), (25, ["実機で確かめる: 出る光電子の数"], SIM2),
                                             (45, ["実機で確かめる: 遅れ時間"], SIM2)], 16)


@lru_cache(None)
def _rays():
    """AD から出た X 線 [(AD 上の x, 光電面の高さでの x, 届いたか)] (mm)"""
    t, out = hpd("xray_tracks_8keV"), []
    for i, (x, y, dz, ex) in enumerate(zip(t.num("x_mm"), t.num("y_mm"), t.num("dirz"), t.num("enter_x_mm"))):
        if math.isfinite(ex):
            out.append((x, ex, True))
            continue
        # 届かなかった X 線は、横向きの角度が記録にない。光電面の外に出る向きを描画用に選ぶ
        d = clamp(abs(dz), 1e-3, 1)
        reach, x1 = GAP / d * math.sqrt(1 - d * d), None
        for k in range(64):
            phi = scatter01(i * 131 + k) * math.tau
            lx, ly = x + reach * math.cos(phi), y + reach * math.sin(phi)
            if abs(lx) > HALF or abs(ly) > HALF:
                x1 = lx
                break
        out.append((x, x + reach if x1 is None else x1, False))
    return out


@scene("x_track", "X 線の行き先", 720, [0, 240, 480], part=3)
def x_track(c, f, p):
    header(c, "X 線の行き先", "光電子 8 keV、AD から光電面側へ出た X 線")
    _side_view(c)
    rays, rx, lim = _rays(), 1000, 12
    n = int(min(f / 200, 1) * len(rays))
    for x0, x1, hit in rays[:n]:
        t = (math.copysign(lim, x1) - x0) / (x1 - x0) if abs(x1) > lim else 1      # 左右 ±12 mm で切る
        a = 0.35 if hit else (0.18, 0.08, 0.35)[p.pg]
        c.line(CX + x0 * MM, AD_Y, CX + (x0 + (x1 - x0) * t) * MM, AD_Y - GAP * MM * t, XRAY if hit else SIM, a)
        if hit:
            c.circle(CX + x1 * MM, CATHODE_Y - 3, 1.6, XRAY, 0.6)
    legend_row(c, rx, 150, XRAY, "光電面に入った")
    legend_row(c, rx, 180, SIM, "外へ抜けた")
    c.text(f"描いたのは {n} 本", rx, 220, 14, DIM)
    c.text(f"届く割合 約 {val('reach_pct')}%", rx, 270, 22, XRAY, p(1), True)
    c.text(f"({val('n8')} 個の計算から)", rx, 296, 14, DIM, p(1))
    c.text("距離と面の大きさで決まる", rx, 330, 17, FG, p(2))
    c.text("抜けた X 線の横向きは描画用", rx, 420, 13, DIM, p(2))


# ------------------------------------------------ 数・エネルギー・深さ・遅れ
@scene("x_rate", "X 線の数", 1440, list(range(0, 1440, 240)), part=3)
def x_rate(c, f, p):
    header(c, "X 線の数", "光電子 8 keV、光電子 1 万個あたり (Geant4)")
    x0, k, a = 420, 640 / 14, p(0, 5, 20)            # k = 1 個ぶんの長さ
    c.text("光電子 1 万個あたりの数", x0, 118, 16, FG, a, True)
    for v in (0, 5, 10):
        c.text(str(v), x0 + v * k, 150, 14, DIM, a, al="C")
        c.line(x0 + v * k, 160, x0 + v * k, 470, GRID, 0.4 * a)
    for i, (name, stage, key) in enumerate([("AD から光電面側へ出る", "escape", "esc8"), ("光電面に入る", "enter", "ent8"), ("光電面で吸収", "absorb", "abs8")]):
        a, y, v = p(i + 1), 180 + i * 100, rate(8, stage)
        c.text(name, x0 - 20, y + 40, 20, FG, a, True, "R")
        if stage == "absorb" and p.pg >= 4:         # 特性 X 線と制動 X 線に分ける
            ch, b = rate(8, stage, "char") * k, p(4)
            c.rect(x0, y + 10, ch, 50, XRAY, 0.85)
            c.rect(x0 + ch, y + 10, v * k - ch, 50, SIM, 0.85)
            c.text("特性 X 線", x0 + 10, y + 42, 15, BG, b, True)
            c.text(f"{val('char_pct')}%", x0 + ch - 10, y + 42, 15, BG, b, True, "R")
            c.text("制動", x0 + (ch + v * k) / 2, y + 80, 14, SIM, b, al="C")
        else:
            c.rect(x0, y + 10, v * k * a, 50, XRAY if i else DIM, 0.75 * a)
        c.text(val(key), x0 + v * k + 12, y + 44, 24, FG, a, True)
    if p.pg == 3:
        c.text("30 μm の Cs では、入った X 線のほぼすべてが吸収される", 640, 520, 18, FG, p(3, 20), al="C")
    boxed(c, 340, 500, 600, 80, [f"光電子 約 {val('one_in')} 個に 1 回、光電面で吸収"], XRAY, p(5), 24)
    c.text(f"試行: 光電子 {val('n8')} 個 (8 keV)。光電面 Cs 30 μm・距離 3 mm は仮の値", 60, 606, 13, DIM)


@scene("x_energy", "エネルギーと X 線", 960, [0, 240, 480, 720], part=3)
def x_energy(c, f, p):
    header(c, "光電子のエネルギーと X 線", "光電面で吸収される X 線 (Geant4)")
    P, rx, pts = Plot(150, 120, 700, 390, 0, 14, 0, 15), 890, [(e, rate(e, "absorb")) for e in ENERGIES]
    P.axes(c, "光電子のエネルギー = 光電面の電圧 (keV / kV)", "光電面で吸収 (光電子 1 万個あたり)", range(0, 13, 4), range(0, 16, 5), p(0, 5))
    slope = sum(x * y for x, y in pts) / sum(x * x for x, _ in pts)     # 原点を通る直線 (最小二乗)
    P.line(c, [(0, 0), (13.5, 13.5 * slope)], DIM, p(2), 1.5)
    P.line(c, pts, XRAY, p(1), 2.5, p(1, 0, 60))
    P.points(c, pts, XRAY, p(1), 6)
    legend_row(c, rx, 160, XRAY, "X 線の吸収 (Geant4)", a=p(1))
    c.text(f"4 keV: {val('abs4')}", rx, 210, 18, FG, p(1), True)
    c.text(f"12 keV: {val('abs12')}", rx, 238, 18, FG, p(1), True)
    legend_row(c, rx, 290, DIM, "原点を通る直線", a=p(2))
    if (b := p(3)) > 0:                             # 打ち込みゲインは右の目盛り (0〜2,500)
        P.line(c, [(x, y / 2500 * 15) for x, y in hpd("ebgain_vs_voltage").xy("energy_keV", "sim_linear")], SIM2, b, 2.5)
        c.text("2,500", P.x + P.w + 8, P.py(15) + 5, 14, SIM2, b)
        c.text("0", P.x + P.w + 8, P.py(0) + 5, 14, SIM2, b)
        legend_row(c, rx, 340, SIM2, "打ち込みゲイン (右の目盛り、計算)", a=b)
        c.text("ゲインと X 線は一緒に増える", rx, 380, 18, FG, b, True)


@scene("x_spectrum", "X 線のエネルギー", 720, [0, 240, 480], part=3)
def x_spectrum(c, f, p):
    header(c, "光電面に入る X 線のエネルギー", "光電子 8 keV (Geant4)")
    t, a, P = hpd("xray_spectrum_8keV"), p(0, 5), Plot(150, 120, 760, 380, 0, 9, -0.5, 3)
    lows = t.num("E_low_keV")
    width = lows[1] - lows[0]
    P.axes(c, "X 線のエネルギー (keV)", "数 (光電子 100 万個あたり、0.1 keV ごと、対数)", range(0, 9, 2), {0: "1", 1: "10", 2: "100", 3: "1,000"}, a)
    for col, name in ((SIM, "brem"), (XRAY, "char")):
        for lo, v in zip(lows, t.num(name)):
            if v > 0:                               # 0 のビンは描かない
                y = P.py(max(math.log10(v), P.y0))
                c.rect(P.px(lo), y, max(P.px(lo + width) - P.px(lo), 1.5), P.y + P.h - y, col, 0.8 * a)
    legend_row(c, 940, 160, XRAY, "特性 X 線", a=a)
    legend_row(c, 940, 190, SIM, "制動 X 線", a=a)
    P.vmark(c, hpd_num(3, "si_ka"), XRAY, p(1), f"Si Kα {val('si_ka')} keV")
    P.vmark(c, 8, SIM2, p(2), "8 keV")
    c.text("制動 X 線は光電子の", 940, 250, 17, SIM, p(2), True)
    c.text("エネルギーまで", 940, 276, 17, SIM, p(2), True)
    c.text("0 付近の山は、Si の L 殻などの低いエネルギーの X 線", P.x, P.y + P.h + 70, 13, DIM, a)


@scene("x_depth", "吸収の深さ", 1200, list(range(0, 1200, 240)), part=3)
def x_depth(c, f, p):
    header(c, "光電面のどの深さで吸収されたか", "光電子 8 keV、Cs 30 μm (Geant4)")
    t, a, end = hpd("xray_depth_8keV"), p(0, 5), math.log10(30)
    P, thin = Plot(150, 120, 760, 380, -3, end, 0, 100), math.log10(0.03)
    P.axes(c, "表面からの深さ (μm、対数)", "その深さまでに吸収された割合 (%)", {-3: "0.001", -2: "0.01", -1: "0.1", 0: "1", 1: "10", end: "30"}, range(0, 101, 25), a)
    c.rect(P.x, P.y, P.px(thin) - P.x, P.h, SIM2, 0.08 * p(2))
    P.line(c, [(math.log10(x), y) for x, y in t.xy("depth_um", "cumulative_percent") if x > 0], XRAY, a, 3, p(0, 10, 80))
    c.text(f"吸収された X 線 {t.note_num('X 線', ' 個'):.0f} 個から", 940, 160, 15, DIM, a)
    P.vmark(c, math.log10(hpd_num(3, "depth_med")), XRAY, p(1))
    c.text(f"半分: {val('depth_med')} μm まで", 940, 210, 20, XRAY, p(1), True)
    P.vmark(c, thin, SIM2, p(2))
    c.text(f"30 nm まで: 約 {val('depth30_pct')}%", 940, 250, 20, SIM2, p(2), True)
    if p.pg == 3:
        boxed(c, 930, 300, 310, 90, ["光電面が薄ければ", "吸収はずっと少ない"], SIM, p(3), 18)
    elif p.pg == 4:
        boxed(c, 930, 300, 310, 110, ["ハンドブック:", "光電面が薄いアルカリ光電面", "の方が少ない"], PAPER, p(4), 17)


# ハンドブックの製品の値 (『光電子増倍管 その基礎と応用 第4版』12.3.7 節。字幕と同じ)
PRODUCT_RATE, PRODUCT_DELAY = 1, 500


@scene("x_timing", "遅れ", 1680, list(range(0, 1680, 240)), part=3)
def x_timing(c, f, p):
    header(c, "大きなパルスの遅れ", "元の信号からどれだけ遅れて出るか")
    tx, tp = hpd_num(3, "t_xray"), hpd_num(3, "t_pe")
    P, bar = Plot(150, 140, 900, 300, -50, 650, 0, 1), 245
    P.axes(c, "元の信号からの時間 (ps)", "", range(0, 601, 100), [], p(0, 5))

    def wave(t0, h, col, a):                        # ピークが t0 に来るパルス (高さはイメージ)
        c.polyline([(P.px(t), P.py(0.05) - pulse_shape((t - t0 + 20) / 40) * h) for t in (i * 3.5 - 50 for i in range(201))], col, a, 2)
    wave(0, 50, SIM, p(0, 5))
    c.text("元の信号", P.px(0), P.py(0.3), 15, SIM, p(0, 5), True, "C")
    c.rect(P.px(0), bar, max(P.px(tx) - P.px(0), 3), 26, XRAY, 0.85 * p(1))
    c.text(f"X 線 {tx:.0f} ps", P.px(0), bar - 8, 15, XRAY, p(1), True)
    c.rect(P.px(tx), bar + 34, P.px(tp) - P.px(0), 26, ELEC, 0.85 * p(2))
    c.text(f"光電子の戻り {tp:.0f} ps (−8 kV、3 mm)", P.px(tx + tp) + 8, bar + 54, 15, ELEC, p(2), True)
    P.vmark(c, tx + tp, XRAY, p(3), f"この形: 約 {val('t_delay')} ns")
    wave(tx + tp, 110, XRAY, 0.8 * p(3))
    c.text("大きなパルス (イメージ)", P.px(tx + tp) + 80, P.py(0.05) - 40, 14, XRAY, p(3))
    c.text("一様な電界・初速 0 として計算", P.x, P.y + P.h + 70, 14, DIM, p(3))
    P.vmark(c, PRODUCT_DELAY, PAPER, p(4))
    c.text(f"製品の高速 HPD: 約 {PRODUCT_DELAY} ps", P.px(PRODUCT_DELAY) - 8, P.y + 20, 14, PAPER, p(4), True, "R")
    if p.pg == 5:
        boxed(c, 250, 525, 780, 70, ["信号との区別が難しい。遅れは光電面と AD の距離・電界で変わる"], SIM2, p(5), 18)
    elif p.pg == 6:
        boxed(c, 250, 525, 780, 70, ["別のハイブリッド PMT でも、走行時間に応じた遅れたパルス (Sun ほか 2009)"], PAPER, p(6), 18)


@scene("x_compare", "製品と比べる", 960, [0, 240, 480, 720], part=3)
def x_compare(c, f, p):
    header(c, "製品と比べる", "光電子 1 万個あたりの回数")
    P, rx = Plot(180, 120, 640, 380, 0, 3, 0, 8), 870
    P.axes(c, "", "光電子 1 万個あたり", [], range(0, 9, 2), p(0, 5))
    for x, v, name, col, pg in [(0.5, val("abs8"), "計算 (Cs 30 μm)", XRAY, 0), (1.5, str(PRODUCT_RATE), "製品 (ハンドブック)", PAPER, 0),
                                (2.5, val("thin_abs"), "計算 (表面 30 nm まで)", SIM, 2)]:
        b, top = p(pg), P.py(float(v))
        c.rect(P.px(x) - 70, top, 140, P.y + P.h - top, col, 0.8 * b)
        c.text(f"約 {v}", P.px(x), top - 10, 22, FG, b, True, "C")
        c.text(name, P.px(x), P.y + P.h + 26, 16, FG, b, al="C")
    boxed(c, rx, 150, 360, 90, ["計算の方が数倍多い", "光電面を 30 μm と厚くしたため?"], XRAY, p(1), 18)
    boxed(c, rx, 260, 360, 90, ["表面 30 nm までなら", "製品と同じ桁"], SIM, p(2), 18)
    boxed(c, rx, 370, 360, 110, ["入っていないもの", "光電子の数・窓での吸収・形", "→ 目安として使う"], DIM, p(3), 17)


@scene("x_effect", "波高分布への影響", 960, [0, 240, 480, 720], part=3)
def x_effect(c, f, p):
    header(c, "波高分布への影響", "大きなパルスは右に離れて現れる")
    badge(c, "イメージ図")
    # 1 光電子の山と、1 万分の 1 の高さで約 100 倍 (仮定) の所にある山
    P, a, rx = Plot(150, 120, 720, 360, -0.7, 2.6, -5, 0), p(0, 5), 900
    P.axes(c, "波高 (光電子の数、対数)", "事象の割合 (対数、イメージ)", {0: "1", 1: "10", 2: "100"}, [], a)

    def height(x):
        return math.log10(max(math.exp(-(x / 0.08) ** 2 / 2) + 1e-4 * math.exp(-((x - 2) / 0.12) ** 2 / 2), 1e-9))
    P.line(c, [(x, height(x)) for x in (i / 100 - 0.7 for i in range(331))], SIM, a, 2.5, p(0, 10, 60))
    c.text("1 光電子の山", P.px(0.35), P.py(-0.6), 16, SIM, a, True)
    c.text("X 線 (約 100 倍、仮定)", P.px(2), P.py(-3.6), 16, XRAY, p(0, 60), True, "C")
    c.text("発生は光電子の数に比例", rx, 170, 18, FG, p(1), True)
    c.text("強い光では回数が増える", rx, 198, 17, FG, p(1))
    boxed(c, rx, 240, 330, 90, ["計算で確かめたこと", "光電子のエネルギーとの関係"], SIM3, p(2), 17)
    boxed(c, rx, 350, 330, 90, ["光電子の数と発生確率は", "光電面の種類で変わる"], PAPER, p(3), 17)


@scene("x_check", "確かめること", 1200, list(range(0, 1200, 240)), part=3)
def x_check(c, f, p):
    header(c, "実機で確かめること", "計算は X 線の吸収まで")
    if p.pg == 0:
        c.text("Geant4 で計算したのは、X 線が光電面で吸収されるところまで", 640, 300, 22, FG, p(0, 10), True, "C")
        c.text("その先は、実機で確かめる", 640, 340, 22, FG, p(0, 30), al="C")
    stack(c, f, 240, 110, 800, 100, 14, [
        (240, ["① 光電面の実際の材料と厚さ", "吸収がどれだけ減るか"], XRAY),
        (480, ["② X 線 1 個の吸収で出る光電子の数", "ここでは約 100 個と仮定"], SIM2),
        (720, ["③ 大きなパルスの波高分布と遅れ時間"], SIM),
        (960, ["④ 後方散乱した電子が AD に戻って作る X 線"], SIM3)], 22)


# ------------------------------------------------ 7 章 まとめ
@scene("s_flow", "振り返り", 1200, list(range(0, 1200, 240)), part=3)
def s_flow(c, f, p):
    header(c, "振り返り", "ゲインの内訳で、第 1〜3 部をたどる")
    for k, (lines, col) in enumerate([(["光子 1 個"], PHOTON), (["光電面", "→ 光電子 1 個"], CATHODE),
                                      (["打ち込み", f"× {tick_text(hpd_num(3, 'meb'))} (−8 kV、実測)"], GOLD), (["なだれ", "× 数十 → 合計 約 5 万"], IONIZE)]):
        a, x = p(k, 0 if k else 5), 50 + k * 300
        boxed(c, x, 200, 260, 110, lines, col if p.pg == k else DIM, a, 22)
        if k:
            arrow(c, x - 38, 255, x - 4, 255, DIM, a, 2)
    boxed(c, 240, 380, 800, 110, ["初段がゆらぎの小さい打ち込み", "→ 光電子を 1 個ずつ数えられる"], SIM, p(4), 24)


@scene("s_design", "設計の勘所", 1890, list(range(0, 1890, 270)), part=3)
def s_design(c, f, p):
    header(c, "設計の勘所", "動かせるパラメータと、その効果")
    xs = (70, 380, 820)
    for x, s in zip(xs, ("パラメータ", "良くなる", "悪くなる")):
        c.text(s, x, 120, 18, DIM, p(0, 5), True)
    c.line(60, 132, 1220, 132, GRID, p(0, 5))
    for k, (what, good, bad, col) in enumerate([
            ("光電面の電圧 ↑", "打ち込みゲイン (4.2 kV より上でほぼ直線)", "", GOLD),
            ("デッド層 (p+ 層) を薄く", "ゲイン ↑、0 付近の事象 ↓", "", SIM3),
            ("AD の電圧 ↑", "なだれゲイン ↑、分解能 21% → 11%", "", IONIZE),
            ("", "", "電子入射時のゲインの低下 ↑", IONIZE),
            ("光電子のエネルギー ↑", "", "X 線フィードバック ↑", XRAY)], 1):
        a, y, on = p(k), 113 + k * 62, p.pg == k
        c.text(what, xs[0], y, 19, col if on else FG, a, True)
        c.text(good, xs[1], y, 18, SIM3 if on else FG, a, on)
        c.text(bad, xs[2], y, 18, SIM2 if on else FG, a, on)
        c.line(60, y + 18, 1220, y + 18, GRID, 0.5 * a)
    boxed(c, 290, 510, 700, 80, ["どれも一長一短。ゲイン・分解能・雑音のつり合いで決める"], GOLD, p(6), 20)


@scene("s_know", "分かること・分からないこと", 1620, list(range(0, 1620, 270)), part=3)
def s_know(c, f, p):
    header(c, "シミュレーションで分かること・分からないこと")
    for x, title, col, items in [
            (60, "分かる", SIM3, [(1, ["深さごとの付与", "後方散乱", "打ち込みゲインの平均"]), (2, ["X 線の発生と吸収の確率", "(形と材料を決めれば)"])]),
            (460, "実測に合わせて決めた", GOLD, [(3, ["デッド層の実効的な厚さ W", "空間電荷の定数"])]),
            (860, "分からない", SIM2, [(4, ["波高分布の広がりの一部", "(約 4%)"]), (4, ["X 線 1 個あたりの", "光電子の数"])])]:
        c.text(title, x + 180, 125, 22, col, p(items[0][0]), True, "C")
        for k, (pg, lines) in enumerate(items):
            boxed(c, x, 150 + k * 150, 360, 130, lines, col if p.pg == pg else DIM, p(pg, k * 20), 19)
    boxed(c, 340, 480, 600, 80, ["分からない値は、実機の測定で決める"], SIM, p(5), 22)


@scene("s_assume", "数値の注意", 1350, list(range(0, 1350, 270)), part=3)
def s_assume(c, f, p):
    header(c, "数値を使うときの注意", "シミュレーションの数値")
    stack(c, f, 200, 105, 880, 105, 12, [
        (270, ["空間電荷の式はデータに合わせた経験式", "論文の式ではない。AD 245〜382 V の外では使えない"], IONIZE),
        (540, ["回路雑音 (ENC) は合わせ込みで決めた値", "測定値ではない"], SIM),
        (810, ["W は実効値", "p+ 層の実際の厚さとは限らない"], SIM3),
        (1080, ["X 線 1 個あたり約 100 個の光電子は仮定", "計算していない"], XRAY)], 21)
