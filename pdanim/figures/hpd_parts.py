"""HPD の説明動画の部品と、その素材: 管の模式図、デッド層、なだれ増倍、X 線フィードバック"""

import math
from functools import lru_cache

from .. import data
from ..theme import *
from ..widgets import Plot, arrow, clamp, legend_row, scatter01, wave, xray
from .base import Figure


class Tube:
    """HPD の管 (左上 x, y と大きさ)"""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.cx = x + w * 0.09          # 光電面
        self.ax = x + w * 0.80          # AD の表面
        self.aw = w * 0.12              # AD の幅
        self.my = y + h / 2
        self.ay0, self.ay1 = self.my - h * 0.28, self.my + h * 0.28

    def draw(self, c, hi=0, a=1.0):
        """hi は強調する部品 (1 = 窓、2 = 光電面、3 = 真空、4 = AD)"""
        x, y, w, h, cx, ax, aw = self.x, self.y, self.w, self.h, self.cx, self.ax, self.aw
        ay, ah = self.ay0, self.ay1 - self.ay0
        c.rect(x, y, w, h, PANEL, 0.75 * a)
        c.frame(x, y, w, h, GOLD if hi == 3 else FRAME, a, 2.5 if hi == 3 else 2)
        c.rect(x, y, w * 0.03 + 6, h, GLASS, 0.35 * a)
        if hi == 1:
            c.frame(x, y, w * 0.03 + 6, h, GOLD, a, 2.5)
        c.line(cx, y + h * 0.08, cx, y + h * 0.92, CATHODE, a, 9 if hi == 2 else 6)
        for x0, x1, col in [(0, 0.12, SI_P), (0.12, 0.57, SI), (0.57, 0.79, SI_MULT), (0.79, 1, SI_N)]:
            c.rect(ax + aw * x0, ay, aw * (x1 - x0), ah, col, a)
        c.rect(ax + aw * 0.57, ay, aw * 0.22, ah, IONIZE, 0.15 * a)
        if hi == 4:
            c.frame(ax - 3, ay - 3, aw + 6, ah + 6, GOLD, a, 2.5)
        for k in range(4):
            yy = y + h * (0.25 + 0.5 * k / 3)
            arrow(c, cx + 40, yy, ax - 30, yy, DIM, 0.22 * a, 1)
        ly = y + h + 24
        for k, (s, lx, dy, al) in enumerate([("入射窓", x + 4, 0, "L"), ("光電面", cx, 22, "C"), ("真空 (加速空間)", (cx + ax) / 2, 0, "C"), ("AD", ax + aw / 2, 0, "C")], 1):
            c.text(s, lx, ly + dy, 15, GOLD if hi == k else FG, a, hi == k, al)
        c.text("光電面 −8 kV", cx + 12, y + 22, 13, GOLD, a)
        c.text("AD 0 V 付近", ax - 6, y + 22, 13, DIM, a, al="R")

    def fly(self, c, f, period=90):
        """光電子 1 個が、光電面から AD まで飛ぶ (period フレームごと)"""
        p, y = f % period, self.my
        if p < 20:
            wave(c, self.x - 20, self.x - 20 + (self.cx - self.x + 20) * p / 20, y)
        elif p < 60:
            x = self.cx + (self.ax - self.cx) * ((p - 20) / 40) ** 2
            c.circle(x, y, 8, ELEC, 0.3)
            c.circle(x, y, 5, ELEC)
        elif p < 80:
            k = (p - 60) / 20
            c.ring(self.ax + 4, y, 8 + 40 * k, IONIZE, 1 - k, 3)


class HpdTube(Figure):
    key = "hpd_tube"
    name = "HPD の構造と電子の動き"
    what = "光子が光電面に当たって光電子が 1 個出る。光電子は −8 kV で加速され、AD に打ち込まれる"
    source = "模式図。参考: 浜松ホトニクス『光電子増倍管 その基礎と応用 第4版』12.1 節、M. Suyama 博士論文 (2002)"
    view = (30, 120, 700, 400)
    length, still = 90, 48
    tube = Tube(60, 140, 640, 300)

    def draw(self, c, f):
        self.tube.draw(c)
        self.tube.fly(c, f)


# ------------------------------------------------ デッド層
@lru_cache(None)
def deposit_8kev():
    """8 keV の深さごとの付与 [(深さ μm, eV/nm)] (Geant4)"""
    return data.hpd("fig_a1_1_sim").series("energy_keV", 8, "depth_um", "edep_eV_per_nm")


@lru_cache(None)
def sample_depth(u):
    """付与の分布に従う深さ (μm)。u は 0〜1 の乱数"""
    s = deposit_8kev()
    target, acc = u * sum(max(v, 0) for _, v in s), 0.0
    for z, v in s:
        acc += max(v, 0)
        if acc >= target:
            return z
    return s[-1][0]


class DeadLayer(Figure):
    key = "hpd_deadlayer"
    name = "AD の表面のデッド層"
    what = "AD の表面の浅いところ (デッド層) でできた電子と正孔は、すぐ再結合して信号にならない"
    source = "模式図 (デッド層の厚さは説明のための値)。点の深さは 8 keV の付与の分布 (Geant4) から"
    view = (110, 74, 1080, 292)
    length, still = 160, 60
    DEAD_UM = 0.1                               # 描くデッド層の厚さ (説明のための値)
    plot = Plot(160, 105, 1000, 200, 0, 1.2, 0, 1)

    def draw(self, c, f):
        p = self.plot
        dx = p.px(self.DEAD_UM)
        c.rect(p.x, p.y, p.w, p.h, SI, 0.9)
        c.rect(p.x, p.y, dx - p.x, p.h, SI_P, 0.8)
        c.text("デッド層", (p.x + dx) / 2, p.y + p.h + 22, 15, SIM2, 1, True, "C")
        c.text("表面", p.x, p.y - 8, 14, DIM, al="C")
        c.text("Si の奥 →", p.x + p.w - 10, p.y + 22, 14, DIM, al="R")
        c.text("模式図 (点の深さは 8 keV の付与の分布から)", p.x + p.w, p.y - 8, 13, DIM, al="R")
        for i in range(60):
            t, z = (f - i * 13) % 160, sample_depth(scatter01(i * 11 + 5))
            x, y, k = p.px(z), p.y + 15 + scatter01(i * 13 + 7) * (p.h - 30), min(t / 15, 1)
            if z < self.DEAD_UM:                # 近づいて消える (再結合)
                sep, a = 6 * (1 - clamp((t - 30) / 40)), k if t <= 70 else max(1 - (t - 70) / 20, 0)
                c.circle(x + sep, y, 3, ELEC, a)
                c.circle(x - sep, y, 3, HOLE, a)
                if 70 <= t < 90:
                    c.ring(x, y, 4 + (t - 70) * 0.6, IONIZE, 1 - (t - 70) / 20, 1.5)
            else:                               # 電子は奥へ、正孔は表面へ
                u = clamp((t - 20) / 120)
                a = k * (1 - u * 0.5) * clamp((160 - t) / 15)
                c.circle(min(x + u * 160, p.x + p.w - 4), y, 3, ELEC, a)
                c.circle(x - u * (x - p.x) * 0.9, y, 3, HOLE, a)


# ------------------------------------------------ なだれ増倍
class Avalanche(Figure):
    key = "hpd_avalanche"
    name = "なだれ増倍"
    what = "高い電界で加速された電子が、ぶつかって新しい電子と正孔を作る。これをくり返して、ねずみ算に増える"
    source = "模式図。参考: M. Suyama 博士論文 (2002)、McIntyre, IEEE Trans. Electron Devices 13, 164 (1966)"
    view = (180, 120, 920, 480)
    length, still = 200, 150

    def draw(self, c, f, holes=True):
        x0, x1, y0, y1, gens = 200, 1080, 140, 520, 5
        c.rect(x0, y0, x1 - x0, y1 - y0, IONIZE, 0.07)
        c.frame(x0, y0, x1 - x0, y1 - y0, IONIZE, 0.5, 1.2)
        c.text("高い電界 →", x0 + 10, y0 + 24, 16, IONIZE)
        lf = f % 200
        t, out, mid = lf / 160, clamp((200 - lf) / 15), (y0 + y1) / 2
        for g in range(gens + 1):               # 1 → 2 → 4 → … → 32
            xg, k, n = x0 + 40 + g * 160, clamp(t * (gens + 1) - g) * out, 2**g
            for i in range(n):
                y = mid + (i - (n - 1) / 2) * min(300 / n, 40)
                c.circle(xg, y, 4.5, ELEC, k)
                if holes and g:
                    c.circle(xg - 30 * k, y + 6, 3.5, HOLE, 0.7 * k)
            if g:
                c.ring(xg - 50, mid, 10, IONIZE, 0.4 * k, 1.5)
            c.text(f"{n} 個", xg, y1 - 12, 14, FG, k, al="C")
        if holes:
            legend_row(c, x0, y1 + 40, ELEC, "電子 (電離しやすい)", True)
            legend_row(c, x0 + 300, y1 + 40, HOLE, "正孔 (Si では電離しにくい)", True)


# ------------------------------------------------ X 線フィードバック
class XrayFeedback(Figure):
    key = "hpd_xray"
    name = "HPD の X 線フィードバック"
    what = "AD で出た X 線が光電面に戻って吸収されると、光電子がまとめて出て、大きなパルスになる"
    source = "イメージ図 (光電子 約 100 個は仮定)。参考: 浜松ホトニクス『光電子増倍管 その基礎と応用 第4版』12.3.7 節"
    view = (56, 90, 1168, 460)
    length, still = 200, 165
    ASSUMED_PE = 100                            # X 線 1 個の吸収で出る光電子の数 (仮定。計算していない)
    LABELS = [("① 光電子 1 個を打ち込む", ELEC), ("② AD で X 線が出る", XRAY), ("③ 光電面で吸収", XRAY), ("④ 光電子 約 100 個 (仮定)", ELEC)]
    tube = Tube(80, 110, 1120, 300)

    def draw(self, c, f):
        lf = f % 200
        p = [clamp((lf - s * 45) / 45) for s in range(4)]
        now = min(lf // 45, 3)
        self.steps(c, p, [1 if k <= now else 0.3 for k in range(4)], now)

    def steps(self, c, p, label_a, bold):
        """p = 4 段階それぞれの進み具合 (0〜1)"""
        t = self.tube
        t.draw(c)
        cx, ax, my = t.cx, t.ax, t.my
        if 0 < p[0] < 1:
            c.circle(cx + (ax - cx) * p[0] ** 2, my, 6, ELEC)
        if p[1] > 0:
            c.ring(ax + 6, my, 6 + 20 * p[1], XRAY, max(1 - p[1], 0.2), 2)
            xray(c, ax, my, cx + 6, my - 60, 1, p[1])
            xray(c, ax, my, cx + 6, my + 90, 0.6, p[1])
        if p[2] > 0:
            c.ring(cx + 4, my - 60, 5 + 25 * p[2], XRAY, 1 - p[2] * 0.6, 3)
        if p[3] > 0:
            for i in range(self.ASSUMED_PE):
                r1, r2 = scatter01(i * 2 + 11), scatter01(i * 2 + 12) - 0.5
                s = clamp(p[3] - r1 * 0.2)
                y = my - 60 * (1 - s * 0.6) + r2 * 40 * (1 - s) + r2 * 20
                c.circle(cx + 8 + (ax - cx - 8) * s * s, y, 2.6, ELEC, 0.9)
        for k, (s, col) in enumerate(self.LABELS):
            c.text(s, 90 + k * 290, 500, 18, col, label_a[k], k == bold)
