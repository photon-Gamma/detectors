"""HPD の説明 第 2 部: なだれ増倍と波高分布。値とグラフは script/hpd_data/ から読む。"""

import math

from ..data import hpd, hpd_num, hpd_values
from ..figures.hpd_parts import Avalanche
from ..scene import scene
from ..theme import *
from ..widgets import Plot, arrow, badge, boxed, header, legend_row, ramp, scatter01, stack, tick_text
from .hpd1 import photoelectron_peaks
from .hpd_common import TITLE, card

card(2, "hpd2_title", "ハイブリッド光検出器 (HPD)", "第 2 部 なだれ増倍と波高分布", "須山論文 (2002) と Geant4 のシミュレーションで学ぶ", TITLE)
card(2, "hpd2_ch4", "4. なだれ増倍と空間電荷", "AD の構造、ゲイン、電子入射でのゲインの低下")
card(2, "hpd2_ch5", "5. 単一光子の波高分布", "分解能と雑音係数、計算との比較")
card(2, "hpd2_end", "第 2 部 おわり", "次は 第 3 部 X 線による大きなパルス", "", TITLE)

AD_TICKS = range(200, 401, 50)
AD_LABEL = "AD の電圧 (V)"


def val(k):
    return hpd_values(2)[k]


def sc(col):
    """空間電荷の表の (AD の電圧, 値)"""
    return hpd("space_charge").xy("ad_V", col)


# ------------------------------------------------ 4 章 なだれ増倍と空間電荷
def _ad_section(c, x, y, w, h, hi):
    """選んだ AD の断面 (左が裏面 = 電子の入る側)。幅は見せるためで、厚さの比ではない。hi: 1 = p+、2 = 厚さ、3 = 増倍層"""
    xx = x
    for k, (name, frac, col) in enumerate([("p+", 0.05, SI_P), ("p−", 0.62, SI), ("p", 0.15, SI_MULT), ("n+", 0.18, SI_N)]):
        lw, on = w * frac, (hi, k) in ((1, 0), (3, 2))
        c.rect(xx, y, lw, h, col)
        if on:
            c.frame(xx - 2, y - 2, lw + 4, h + 4, GOLD, 1, 2.5)
        c.text(name, xx + lw / 2, y + h + 24, 17, GOLD if on else FG, 1, True, "C")
        xx += lw
    for i in range(6):                              # 表側の画素
        c.rect(x + w + 4, y + 8 + i * (h - 16) / 6, 10, (h - 16) / 6 - 6, GOLD, 0.8)
    c.text("画素 (表側)", x + w + 20, y + 16, 14, GOLD)
    c.text("裏面", x - 8, y - 10, 14, DIM, al="C")
    if hi == 2:
        c.line(x, y - 24, x + w, y - 24, GOLD, 1, 2)
        c.text("50〜100 μm に薄くして全空乏化", x + w / 2, y - 34, 17, GOLD, 1, True, "C")


@scene("a_struct", "AD の構造", 1740, [0, 240, 480, 720, 960, 1200, 1470], part=2)
def a_struct(c, f, p):
    header(c, "AD の構造", "須山論文 4.2 節: 電子を増やすための APD")
    if p.pg <= 1:
        c.text("5 種類の APD の構造を比べた (論文 Table 4.1)", 640, 130, 22, FG, p(0, 5), True, "C")
        for k, s in enumerate(["電子入射でのゲイン", "電子への耐性", "画素に分けやすさ", "画素間の不感部", "量産性"]):
            boxed(c, 140 + k % 3 * 340, 200 + k // 3 * 120, 300, 90, [s], SIM, p(1, 10 + k * 20, 20), 22)
        return
    badge(c, "模式図")
    x, y, w, h = 240, 200, 700, 220
    _ad_section(c, x, y, w, h, {4: 2, 5: 3, 6: 1}.get(p.pg, 0))
    c.text("裏面入射のリーチスルー型 (p+/p−/p/n+)", 640, 130, 22, FG, 1, True, "C")
    if (a := p(3)) > 0:                             # 裏面から入る電子
        for i in range(4):
            yy = y + 40 + i * 45
            arrow(c, x - 160, yy, x - 10, yy, ELEC, 0.5 * a, 2)
            c.circle(x - 160 + 150 * ((p.lf + i * 20) % 80 / 80), yy, 5, ELEC, a)
        c.text("光電子", x - 160, y + 20, 16, ELEC, a, True)
    if p.pg == 5:
        boxed(c, 340, 480, 600, 100, ["目標: 300 V でなだれゲイン 30", "最大電界 3.8×10^5 V/cm (p の濃度で決めた)"], IONIZE, p(5, 5), 20)
    elif p.pg == 6:
        boxed(c, 340, 480, 600, 100, ["p+ 層: 空乏層の広がりを止める", "ここがデッド層になる (第 1 部)"], SIM2, p(6, 5), 20)


@scene("a_basic", "なだれ増倍", 1200, [0, 240, 480, 720, 960], part=2)
def a_basic(c, f, p):
    header(c, "なだれ増倍", "AD の高い電界で電子がねずみ算に増える")
    if p.pg <= 1:
        badge(c, "模式図")
        Avalanche(loop=False).draw(c, p.lf, holes=p.pg == 1)
        return
    a, rx = p(p.pg if p.pg == 4 else 2, 5), 900
    if p.pg <= 3:
        P = Plot(140, 120, 680, 380, 200, 400, 0, 140)
        P.axes(c, AD_LABEL, "なだれゲイン M0 (光で測定)", AD_TICKS, range(0, 121, 30), a)
        P.line(c, sc("M0"), PAPER, 0.6 * a, 1.5)
        P.points(c, sc("M0"), PAPER, a, 6)
        legend_row(c, rx, 160, PAPER, "須山論文 Table 6.2", True, a)
        c.text("電圧で急に増える", rx, 210, 20, FG, a, True)
        boxed(c, rx - 20, 260, 340, 110, ["ブレークダウン電圧は温度で動く", "製品で約 0.5 V/℃", "→ 温度の管理が要る"], SIM2, p(3, 5), 17)
        return
    P = Plot(140, 120, 680, 380, 200, 400, 0, 5)
    P.axes(c, AD_LABEL, "AD 単体の過剰雑音係数 F_AD", AD_TICKS, range(6), a)
    for v, y in sc("F_AD"):
        c.rect(P.px(v) - 16, P.py(y), 32, P.y + P.h - P.py(y), SIM2, 0.8 * a)
        c.text(f"{y:.2f}", P.px(v), P.py(y) - 8, 16, FG, a, True, "C")
    P.line(c, [(200, 1), (400, 1)], DIM, a, 1.5)
    c.text("理想 (ゆらぎなし) = 1", P.px(251), P.py(1) - 8, 14, DIM, a)
    c.text("ゆらぎは大きい", rx, 210, 20, SIM2, a, True)
    c.text("須山論文 Table 6.2", rx, 240, 15, DIM, a)


TARGET = 36000      # 須山論文の設計目標 (合計ゲイン)


@scene("a_total", "合計ゲイン", 780, [0, 240, 510], part=2)
def a_total(c, f, p):
    header(c, "合計ゲイン", "光電面 −8 kV、電子入射 (須山論文 6.1.3 節)")
    P, rx = Plot(160, 120, 680, 380, 200, 400, 0, 100000), 880
    P.axes(c, AD_LABEL, "合計ゲイン", AD_TICKS, range(0, 100001, 25000), p(0, 5))
    P.line(c, sc("total_meas"), PAPER, 0.6 * p(1), 1.5)
    P.points(c, sc("total_meas"), PAPER, p(1), 6)
    for v, g in sc("total_meas"):
        c.text(tick_text(g), P.px(v) - 10, P.py(g) - 10, 15, FG, p(1), True, "R")
    boxed(c, rx, 150, 340, 90, ["なだれゲイン 30 の目標", "電子入射でも AD 308 V で達成"], IONIZE, p(0, 5), 19)
    P.line(c, [(200, TARGET), (400, TARGET)], GOLD, p(2), 2)
    c.text("設計目標 3.6 万倍", P.px(205), P.py(TARGET) - 10, 15, GOLD, p(2), True)
    c.text("およそ 5 万倍で、目標を上回った", rx, 290, 19, GOLD, p(2), True)


@scene("a_drop", "ゲインの低下", 1440, list(range(0, 1440, 240)), part=2)
def a_drop(c, f, p):
    header(c, "電子入射でのゲインの低下", "光で測ったなだれゲインより下がる")
    if p.pg <= 1:           # 光で測った M0 と、電子入射での実効的な M (合計ゲイン ÷ 打ち込みゲイン)
        meb = hpd("ebgain_vs_voltage").series("energy_keV", 8, "energy_keV", "measured")[0][1]
        P, a, rx = Plot(160, 120, 680, 380, 200, 400, 0, 140), p(0, 5), 880
        P.axes(c, AD_LABEL, "なだれゲイン", AD_TICKS, range(0, 121, 30), a)
        for pts, col in ((sc("M0"), PAPER), ([(v, t / meb) for v, t in sc("total_meas")], SIM2)):
            P.line(c, pts, col, a)
            P.points(c, pts, col, a, 6)
        legend_row(c, rx, 160, PAPER, "光で測定 M0 (Table 6.2)", True, a)
        legend_row(c, rx, 190, SIM2, f"電子入射: 合計 ÷ 打ち込み {tick_text(meb)}", True, a)
        c.text("須山論文の実測から", rx, 220, 14, DIM, a)
        c.text("打ち込みゲインが大きいほど", rx, 280, 19, FG, p(1, 5), True)
        c.text("なだれゲインは下がる (Fig. 6.7、6.8)", rx, 308, 17, FG, p(1, 5))
        return
    badge(c, "模式図")
    # 打ち込みでできた電子の雲が、なだれ領域の電界を弱める。3 ページ目で動き、そのあとはなだれ領域に止まる
    x0, x1, y0, y1 = 200, 1080, 130, 470
    mx, cy = x0 + (x1 - x0) * 0.62, (y0 + y1) / 2
    c.rect(x0, y0, x1 - x0, y1 - y0, SI, 0.8)
    c.rect(mx, y0, 110, y1 - y0, IONIZE, 0.15)
    c.text("なだれ領域", mx + 55, y0 - 10, 16, IONIZE, 1, True, "C")
    t = 1 if p.pg >= 3 else min(p.lf % 180 / 120, 1)
    cx = x0 + 60 + (mx - 5 - x0) * t
    for i in range(160):
        ang, r = scatter01(i * 2 + 3) * math.tau, 30 * math.sqrt(scatter01(i * 2 + 4))
        c.circle(cx + r * math.cos(ang), cy + r * math.sin(ang), 2.2, ELEC, 0.9)
    tx = max(cx, x0 + 150)
    c.text("約 1,000 個の電子が数 μm に集まる", tx, cy + 60, 17, ELEC, 1, True, "C")
    c.text("電子の雲 (イメージ)", tx, cy - 44, 14, DIM, al="C")
    if (a := p(3, 5)) > 0:                          # 電界の強さ (なだれ領域で、雲のある所だけへこむ)
        base = y1 + 120

        def level(x):
            if mx <= x < mx + 110:
                return 70 - 25 * math.exp(-((x - mx - 55) / 40) ** 2)
            return 25 if x < mx else 15
        c.polyline([(x, base - level(x)) for x in (x0 + (x1 - x0) * i / 200 for i in range(201))], FIELD, a, 2.5)
        c.text("電界の強さ (模式)", x0, base - 80, 15, FIELD, a)
        c.text("電荷が電界を弱める → ゲインが下がる", mx + 130, base - 50, 16, SIM2, a, True)
    if p.pg == 4:
        boxed(c, 200, 140, 520, 80, ["論文でも「可能性の一つ」", "直接は確かめられていない"], DIM, p(4, 5), 18)
    elif p.pg == 5:
        boxed(c, 200, 140, 520, 80, ["LGAD でも、電荷の密度が高いほど", "ゲインが下がると測られている"], SIM, p(5, 5), 18)


@scene("a_model", "経験式", 1350, list(range(0, 1350, 270)), part=2)
def a_model(c, f, p):
    header(c, "空間電荷の経験式", "実測に合わせた式で、論文の式ではない")
    boxed(c, 340, 90, 600, 64, ["1/M = 1/M0 + q/Ns"], GOLD, p(0, 5), 28)
    if p.pg == 1:
        for k, (s, t) in enumerate([("M0", "光で測ったなだれゲイン"), ("q", "集まった電子の数 (1 光電子ごと)"), ("Ns", "定数 (実測に合わせる)")]):
            c.text(s, 420, 240 + k * 50, 26, GOLD, p(1, 10 + k * 20, 20), True, "R")
            c.text(t, 450, 240 + k * 50, 22, FG, p(1, 10 + k * 20, 20))
    elif p.pg == 2:
        P, a, rx = Plot(160, 200, 640, 320, 200, 400, 0, 160000), p(2, 5), 840
        P.axes(c, AD_LABEL, "合計ゲイン (−8 kV)", AD_TICKS, range(0, 150001, 50000), a)
        P.line(c, sc("total_without"), DIM, a)
        P.line(c, sc("total_with"), SIM, a, 2.5)
        P.points(c, sc("total_meas"), PAPER, a, 6)
        legend_row(c, rx, 220, PAPER, "実測 (須山論文)", True, a)
        legend_row(c, rx, 250, DIM, "計算: 空間電荷なし", a=a)
        legend_row(c, rx, 280, SIM, "計算: 経験式あり", a=a)
        c.text(f"Ns = {val('ns')} 個", rx, 330, 22, GOLD, a, True)
        c.text(f"4 点とも {val('tg_err')}% 以内", rx, 360, 18, FG, a)
    elif p.pg >= 3:                                 # Ns は、丸めていない値をデータの説明の行から読む
        ns, a = _ns(), p(3)
        P = Plot(160, 200, 640, 320, 0, 2500, 0, 1.1)
        P.axes(c, "集まった電子の数 q", "M / M0", range(0, 2501, 500), [0, 0.25, 0.5, 0.75, 1], a)
        for k, ((v, m), col) in enumerate(zip(sc("M0"), (SIM3, SIM, GOLD, SIM2))):
            P.line(c, [(q, 1 / (1 + m * q / ns)) for q in range(0, 2501, 25)], col, a, 2.2)
            legend_row(c, 840, 220 + k * 30, col, f"AD {v:.0f} V (M0 = {m:g})", a=a)
        P.vmark(c, hpd_num(1, "pk453"), DIM, a, "ピーク")
        c.text(f"245 V で {val('mm245')}、382 V で {val('mm382')}", 840, 370, 18, FG, a, True)
        c.text("電圧が高いほど、低下が大きい", 840, 398, 17, FG, a)
        boxed(c, 840, 430, 380, 80, ["論文の式ではない", "AD 245〜382 V の外では使えない"], SIM2, p(4, 5), 17)


def _ns():
    text = next(s for s in hpd("space_charge").notes if "Ns = " in s)
    return float(text.split("Ns = ")[1].split()[0])


@scene("a_self", "分解能への効果", 720, [0, 240, 480], part=2)
def a_self(c, f, p):
    header(c, "空間電荷は分解能を良くする", "大きな信号ほど強く抑えられる")
    a, bx, by, small, big = p(0, 5), 120, 470, 0.6, 1.0

    def held(s):            # 経験式と同じ形で抑える (0.8 は見せるための値)
        return s / (1 + 0.8 * s)
    for k, (s, name) in enumerate([(small, "小さい信号"), (big, "大きい信号")]):
        x = bx + k * 170
        c.rect(x, by - 300 * s, 60, 300 * s, DIM, 0.35 * a)
        c.rect(x + 70, by - 300 * held(s), 60, 300 * held(s), SIM, 0.8 * a)
        c.text(name, x + 65, by + 24, 15, FG, a, al="C")
    c.text(f"大 ÷ 小: {big / small:.2f} → {held(big) / held(small):.2f}", bx, by + 60, 17, SIM, a, True)
    c.text("差が縮む → 分布が細くなる", bx, by + 86, 16, FG, a)
    legend_row(c, bx, 110, DIM, "空間電荷なし", a=a)
    legend_row(c, bx, 136, SIM, "あり (イメージ)", a=a)
    P = Plot(560, 130, 560, 360, 200, 400, 0, 28)
    P.axes(c, AD_LABEL, "分解能 (%)、小さいほど良い", AD_TICKS, range(0, 29, 7), p(1))
    P.line(c, sc("res_without"), DIM, p(2), 2.2)
    P.line(c, sc("res_with"), SIM, p(2), 2.5)
    P.points(c, sc("res_meas"), PAPER, p(1), 6)
    legend_row(c, P.x + 14, P.y + P.h - 68, PAPER, "実測 (須山論文)", True, p(1))
    legend_row(c, P.x + 14, P.y + P.h - 42, DIM, "計算: 空間電荷なし", a=p(2))
    legend_row(c, P.x + 14, P.y + P.h - 16, SIM, "計算: 経験式あり", a=p(2))
    c.text("回路雑音なしの計算 (8 keV、W = 453 nm)", P.x, P.y + P.h + 70, 13, DIM, p(2))


# ------------------------------------------------ 5 章 単一光子の波高分布
def _pick(table, fig, kv, v, case=None):
    t = hpd(table)
    cases = t.text("case") if case else [None] * len(t.rows)
    return [(x, y) for g, k, a, x, y, s in zip(t.num("figure"), t.num("photocathode_kV"), t.num("ad_V"), t.num("channel"), t.num("height"), cases)
            if (g, k, a, s) == (fig, kv, v, case)]


def _spectrum(c, P, fig, kv, v, title, a, base=0.0, tuned=0.0):
    """波高分布の 1 枚 (論文の点と計算の線)"""
    step = max(round(P.x1 / 600), 1) * 100
    P.axes(c, "波高 (ch)", "", range(0, int(P.x1) + 1, step), [0, 0.5, 1], a)
    c.text(title, P.x + 8, P.y + 22, 16, FG, a, True)
    P.line(c, _pick("spectra_sim", fig, kv, v, "base"), DIM, base)
    P.line(c, _pick("spectra_sim", fig, kv, v, "tuned"), SIM, tuned, 2.5)
    P.points(c, _pick("spectra_paper", fig, kv, v), PAPER, a, 4)


def _spectrum_legend(c, x, y, a, base, tuned):
    rows = [(PAPER, "実測 (須山論文、読み取り)", True, a), (DIM, "計算: 広がりなし", False, base), (SIM, "計算: 広がりあり", False, tuned)]
    for k, r in enumerate(r for r in rows if r[3] is not None):
        legend_row(c, x, y + k * 28, *r)
        end = y + k * 28 + 22
    c.text(f"(回路雑音 {val('enc')} 電子", x + 34, end, 13, DIM, tuned)
    c.text(f" + 比例する広がり {val('prop')}%)", x + 34, end + 18, 13, DIM, tuned)


@scene("p_spec", "波高分布", 990, [0, 240, 510, 750], part=2)
def p_spec(c, f, p):
    header(c, "単一光子の波高分布", "光電子 1 個のときの出力の分布")
    if p.pg <= 1:
        badge(c, "模式図")
        P, a, b, s = Plot(200, 130, 760, 360, 0, 3, 0, 1.15), p(0, 5), p(1, 5), 0.2
        P.axes(c, "出力の大きさ (ピーク = 1)", "事象の数", range(4), [], a)
        P.line(c, [(i / 100, math.exp(-((i / 100 - 1) / s) ** 2 / 2)) for i in range(301)], SIM, a, 3, p(0, 5, 60))
        hw = s * 1.1774
        for x in (1 - hw, 1 + hw):
            arrow(c, P.px(1), P.py(0.5), P.px(x), P.py(0.5), GOLD, b, 2)
        c.text("半値全幅 (FWHM)", P.px(1 + hw) + 10, P.py(0.5) + 5, 17, GOLD, b, True)
        P.vmark(c, 1, SIM, b, "ピークの位置")
        boxed(c, 980, 200, 270, 110, ["分解能 =", "FWHM ÷ 2.355 ÷ ピーク", "小さいほど良い"], GOLD, b, 18)
        return
    for k, kv in enumerate((7, 8, 9)):
        _spectrum(c, Plot(70 + k * 400, 130, 350, 320, 0, 1000, 0, 1.2), 6.11, kv, 245, f"光電面 −{kv} kV", p(2, k * 20))
    legend_row(c, 70, 560, PAPER, "実測 (須山論文 Fig. 6.11、AD 245 V、読み取り)", True, p(2))
    c.text("電圧を上げるほど、山は細く、谷がはっきり →", 640, 600, 18, GOLD, p(3, 5), True, "C")


@scene("p_ad", "AD の電圧と波高分布", 720, [0, 240, 480], part=2)
def p_ad(c, f, p):
    header(c, "AD の電圧と波高分布", "光電面 −8 kV (須山論文 Fig. 6.13)")
    for k, (v, xmax) in enumerate([(245, 1000), (302, 1400), (354, 2000), (382, 3000)]):
        P = Plot(90 + k % 2 * 470, 95 + k // 2 * 260, 400, 180, 0, xmax, 0, 1.2)
        _spectrum(c, P, 6.13, 8, v, f"AD {v} V", p(0, 5 + k * 15), p(2), p(2))
    _spectrum_legend(c, 990, 140, p(0, 5), p(2), p(2))
    for k, s in enumerate(["電圧を上げるほど", "山は細く、谷は深く"]):
        c.text(s, 990, 290 + k * 26, 18, GOLD, p(1), True)


F_HPD = [(245, 1.15), (382, 1.02)]      # 須山論文 Table 6.2 (字幕と同じ)


@scene("p_noise", "雑音係数", 1230, [0, 270, 510, 750, 990], part=2)
def p_noise(c, f, p):
    header(c, "HPD 全体の雑音係数", "なだれのゆらぎは、打ち込みゲインで割られる")
    boxed(c, 290, 95, 700, 70, ["F_HPD = F_EB + (F_AD − 1) ÷ m_EB"], GOLD, p(0, 5), 28)
    c.text("F_AD = 2〜4 でも、m_EB ≈ 1,000 で割ると", 640, 215, 22, FG, p(1), al="C")
    c.text("(4 − 1) ÷ 1,000 ≈ 0.003 → なだれの寄与は小さい", 640, 250, 22, SIM3, p(1), True, "C")
    if (a := p(2)) > 0:
        P = Plot(300, 310, 520, 240, 0, 3, 0, 1.4)
        P.axes(c, "", "F_HPD (須山論文 Table 6.2)", [], [0, 0.5, 1], a)
        for k, (v, y) in enumerate(F_HPD, 1):
            c.rect(P.px(k) - 50, P.py(y), 100, P.y + P.h - P.py(y), SIM, 0.8 * a)
            c.text(f"{y:.2f}", P.px(k), P.py(y) - 8, 20, FG, a, True, "C")
            c.text(f"AD {v} V", P.px(k), P.y + P.h + 24, 16, FG, a, al="C")
        P.line(c, [(0, 1), (3, 1)], GOLD, a, 1.5)
        c.text("理想 = 1", P.px(2.7), P.py(1) - 8, 15, GOLD, a, True, "C")
    if p.pg == 3:
        boxed(c, 870, 330, 370, 110, ["初段で大きく増やしてから", "ゆらぎの大きい増倍をする", "(増倍ゆらぎの動画のサイコロ)"], SIM3, p(3), 17)
    elif p.pg == 4:
        boxed(c, 870, 330, 370, 110, ["HPD の工夫", "ゆらぎの大きい AD を", "大きな打ち込みの後ろに置く"], GOLD, p(4), 17)


def _t61(kv, col):
    """Table 6.1 と計算の、光電面 −kv の (AD の電圧, 分解能)"""
    return hpd("table_6_1").series("photocathode_kV", -kv, "ad_V", col)


@scene("p_adv", "分解能を良くする", 990, [0, 270, 510, 750], part=2)
def p_adv(c, f, p):
    header(c, "分解能を良くするには", "AD の電圧と分解能 (須山論文 Table 6.1)")
    P, a, b, rx = Plot(150, 120, 640, 380, 200, 400, 0, 28), p(0, 5), p(1), 830
    P.axes(c, AD_LABEL, "分解能 (%)、小さいほど良い", AD_TICKS, range(0, 29, 7), a)
    P.line(c, _t61(8, "res_broadened"), SIM, a, 2.5)
    P.points(c, _t61(8, "res_meas"), PAPER, a, 6)
    legend_row(c, rx, 150, PAPER, "実測 −8 kV", True, a)
    legend_row(c, rx, 178, SIM, "計算 −8 kV (広がりあり)", a=a)
    v, r = next(q for q in _t61(9, "res_meas") if q[0] == 382)
    P.points(c, [(v, r)], GOLD, b, 7)
    c.text(f"{r}%", P.px(v) - 12, P.py(r) + 26, 16, GOLD, b, True, "R")
    legend_row(c, rx, 206, GOLD, "実測 −9 kV", True, b)
    c.text(f"−9 kV、382 V: 実測 {r}%、計算 {val('res_9_382')}%", rx, 250, 17, GOLD, b, True)
    boxed(c, rx, 290, 400, 80, ["理由 1: 出力が大きくなり", "回路雑音が相対的に小さくなる"], SIM, p(2), 17)
    boxed(c, rx, 390, 400, 80, ["理由 2: 空間電荷で大きな信号ほど", "抑えられ、ばらつきが縮む"], SIM3, p(3), 17)


@scene("p_sim", "波高分布の計算", 1530, [0, 270, 540, 810, 1050, 1290], part=2)
def p_sim(c, f, p):
    header(c, "波高分布の計算", "Geant4 + 収集効率 + なだれ + 空間電荷 + 回路雑音")
    for k, (t, s, col) in enumerate([("Geant4", "付与 ΔE(z)", SIM), ("収集効率", "η = z/W", SIM3), ("なだれ", "M0、F_AD", IONIZE),
                                     ("空間電荷", "経験式", SIM2), ("回路雑音", "+ 広がり", GOLD)]):
        a, x = p(0, 5 + k * 15, 20), 40 + k * 245
        boxed(c, x, 95, 210, 70, [t, s], col if p.pg == 0 or (k == 4 and p.pg >= 2) else DIM, a, 18)
        if k < 4:
            arrow(c, x + 212, 130, x + 242, 130, DIM, a, 2)
    if 1 <= p.pg <= 3:                              # 分解能の表 (−8 kV)
        x, y, a, b = 200, 230, p(1), p(2)
        cols = [("AD の電圧", 0, FG, a), ("実測", 200, PAPER, a), ("計算 (広がりなし)", 380, DIM, a), ("計算 (広がりあり)", 640, SIM, b)]
        for s, dx, _, k in cols:
            c.text(s, x + dx, y, 17, DIM, k)
        for i, rows in enumerate(zip(*(_t61(8, k) for k in ("res_meas", "res_sim", "res_broadened")))):
            for (_, dx, col, k), s in zip(cols, [f"{rows[0][0]:.0f} V", *(f"{r[1]}%" for r in rows)]):
                c.text(s, x + dx, y + 40 + i * 36, 20, col, k, dx > 0)
        c.text("−8 kV。計算 (広がりなし) は実測より細い", x, y + 210, 17, FG, a)
        c.text(f"回路雑音 {val('enc')} 電子 + 比例する広がり {val('prop')}%。実測 7 条件と {val('fit_err')} ポイント以内", x, y + 240, 17, SIM, b, True)
        c.text("この 2 つは合わせ込みの値で、測定値ではない", x, y + 274, 18, SIM2, p(3), True)
    elif p.pg >= 4:
        stack(c, f, 240, 230, 800, 100, 20, [
            (p.starts[4], [f"{val('prop')}% の広がりの原因は分かっていない", "p+ 層の厚さのむらでは説明できなかった"], SIM2),
            (p.starts[5], ["次の候補: なだれゲインの面内のむら", "実機の測定が必要"], SIM)], 20)


@scene("p_match", "合う点・合わない点", 1200, list(range(0, 1200, 240)), part=2)
def p_match(c, f, p):
    header(c, "計算と実測: 合う点・合わない点", "点が実測、線が計算")
    a = p(0, 5)
    for k, (fig, kv, v, xmax) in enumerate([(6.11, 7, 245, 1000), (6.11, 9, 245, 1000), (6.13, 8, 382, 3000)]):
        P = Plot(60 + k * 400, 120, 360, 300, 0, xmax, 0, 1.2)
        _spectrum(c, P, fig, kv, v, f"−{kv} kV、{v} V", a, 0, a)
        if (p.pg, k) in ((0, 0), (3, 2)):
            c.frame(P.x - 4, P.y - 4, P.w + 8, P.h + 8, GOLD, a, 2.5)
        if p.pg == 2:                               # ピークの左側
            c.rect(P.x, P.y, P.w * 0.35, P.h, SIM2, 0.1 * p(2))
    _spectrum_legend(c, 60, 510, a, None, a)
    s, col = [("合う: −7 kV、245 V は山にならず台地になる", SIM3), ("合う: 谷の位置、0 付近の立ち上がり、電圧による変化", SIM3),
              ("合わない: ピークの左側は計算の方が低い (最大 1 割ほど)", SIM2), ("合わない: −8 kV、382 V は計算の方が右側に約 5% 広い", SIM2),
              ("入っていない: 2 個以上の光電子が同時に入る事象", DIM)][p.pg]
    c.text(s, 660, 530, 19, col, p(p.pg), True)


@scene("p_multi", "複数の光電子", 480, part=2)
def p_multi(c, f):
    header(c, "複数の光電子", "光電子 1〜5 個の山が分かれる")
    badge(c, "イメージ図")
    photoelectron_peaks(c, 380, 110, f, ramp(f, 5, 25))
    c.text("増倍のゆらぎが小さい → 光電子の数を数えられる", 640, 540, 22, GOLD, ramp(f, 240, 25), True, "C")


@scene("p_sum", "第 2 部のまとめ", 720, part=2)
def p_sum(c, f):
    header(c, "第 2 部のまとめ")
    stack(c, f, 240, 120, 800, 110, 24, [
        (5, ["なだれゲインは AD の電圧で決まる", "電子入射では空間電荷で下がる"], IONIZE),
        (240, ["HPD の雑音係数は 1 に近い", "光電子を 1 個ずつ数えられる"], SIM),
        (480, ["分解能: 光電面と AD の電圧を上げる", "ただしゲインの低下と温度に注意"], GOLD)], 22)
