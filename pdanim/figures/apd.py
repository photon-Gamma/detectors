"""APD: 増倍層で電子がなだれのように増える。パルスは雑音より大きいが、高さが毎回ちがう"""

import math

from ..theme import *
from ..widgets import clamp, hash01, legend_carriers, photon, scope, trace
from .base import Figure

SEED = 202
EVERY = 68
MEAN_GAIN = 50                          # 平均の利得 (模式図)
LOOP_GAINS = [22, 95, 48, 35]           # 平均がちょうど 50 倍になる代表例
X0, X1, TOP, P_END, M_START, M_END, BOT = 110, 470, 140, 166, 330, 400, 430
HOLE_SPEED = 4


class Hit:
    """光子 1 個"""

    def __init__(self, no, t, gain):
        i = no - 1
        self.no, self.t, self.gain = no, t, gain
        self.x = X0 + 50 + (X1 - X0 - 100) * hash01(SEED, i)
        self.d = P_END + 10 + (M_START - P_END - 30) * hash01(SEED + 1, i)
        self.t_mult = t + (M_START - self.d) / 6          # 電子が増倍層に入るフレーム


class Apd(Figure):
    key = "apd"
    name = "アバランシェ・フォトダイオード (APD)"
    what = "増倍層の強い電界で、電子がなだれのように増える。増える数は光子ごとにちがう"
    source = "模式図。参考: 浜松ホトニクス Si APD S12053 データシート KAPD1001E08、McIntyre (1966)"
    view = (16, 84, 788, 444)
    length, still = 4 * EVERY, 116

    def __init__(self, loop=True):
        super().__init__(loop)
        if loop:
            self.hits = [Hit(i + 1, 14 + i * EVERY + k * self.length, g) for k in range(3) for i, g in enumerate(LOOP_GAINS)]
        else:
            # 右に裾を引く分布 (指数分布)。模式図なので、極端な値は抑える
            self.hits = [Hit(i + 1, 40 + i * EVERY, clamp(-math.log(max(1 - hash01(SEED + 2, i), 1e-3)) * MEAN_GAIN, 4, 190)) for i in range(8)]
        self.events = [(int(h.t_mult + 12), h.gain / MEAN_GAIN * 6) for h in self.hits]

    def _holes(self, c, h, f):
        """正孔: 吸収で 1 個、増倍層での衝突電離でたくさんでき、電子と逆向きに p⁺ 側へ進む"""
        y = h.d - (f - h.t) * HOLE_SPEED
        if y > P_END:
            c.circle(h.x - 6, y, 5, HOLE)
        for j in range(1, int(clamp(round(h.gain), 1, 70))):
            k = math.sqrt(hash01(SEED + 11, h.no * 100 + j))   # 増倍層の中で生まれる時刻と深さ (0〜1)
            born = h.t_mult + 14 * k
            y = M_START + (M_END - M_START) * k - (f - born) * HOLE_SPEED
            if f >= born and y > P_END:
                c.circle(h.x + (hash01(SEED + 12, h.no * 100 + j) * 2 - 1) * 70 * k, y, 3, HOLE, 0.9)

    def _electrons(self, c, h, f):
        i = (h.no - 1) * 100
        if f < h.t_mult:
            c.circle(h.x, h.d + (f - h.t) * 6, 5, ELEC)
        elif f < h.t_mult + 14:
            # 増倍層の中で扇形に広がる (点の数は利得に比例, 上限 70)
            k = (f - h.t_mult) / 14
            for j in range(int(clamp(round(h.gain * k), 1, 70))):
                y = M_START + (M_END - M_START) * k * (0.4 + 0.6 * hash01(SEED + 10, i + j))
                c.circle(h.x + (hash01(SEED + 9, i + j) * 2 - 1) * 70 * k, y, 3, ELEC, 0.9)
            c.ring(h.x, M_START + 8, 6 + k * 20, IONIZE, 1 - k, 2)

    def draw(self, c, f):
        c.rect(X0, TOP, X1 - X0, P_END - TOP, HOLE, 0.35)
        c.rect(X0, P_END, X1 - X0, M_START - P_END, PANEL)
        c.rect(X0, M_START, X1 - X0, M_END - M_START, IONIZE, 0.16)
        c.rect(X0, M_END, X1 - X0, BOT - M_END, ELEC, 0.35)
        c.frame(X0, TOP, X1 - X0, BOT - TOP, FRAME, 1, 1.5)
        c.text("p⁺", X0 - 10, (TOP + P_END) / 2 + 6, 15, FG, 1, True, "R")
        c.text("吸収層", X0 - 10, (P_END + M_START) / 2, 15, FG, 1, True, "R")
        c.text("増倍層", X0 - 10, (M_START + M_END) / 2 + 5, 15, IONIZE, 1, True, "R")
        c.text("n⁺", X0 - 10, (M_END + BOT) / 2 + 6, 15, FG, 1, True, "R")
        c.text("逆バイアス: 約 100〜200 V", (X0 + X1) / 2, BOT + 30, 14, DIM, al="C")
        last = None
        for h in self.hits:
            if h.t - 12 <= f < h.t:
                photon(c, h.x, h.d - (h.t - f) * (h.d - 95) / 12, 0, 1)
            if f >= h.t:
                self._holes(c, h, f)
                self._electrons(c, h, f)
                if f >= h.t_mult:
                    last = h
        scope(c, 500, 130, 280, 190, trace(self.events, f, 200, 3, 0.5, SEED + 7, self.period), 16, DET_COLORS[1], "出力 (アンプの雑音を含む)")
        if last:
            c.text(f"{last.no} 個目の光子: 約 {last.gain:.0f} 倍", 640, 350, 16, FG, 1, True, "C")
        c.text("パルスの高さが毎回ちがう", 640, 376, 15, IONIZE, al="C")
        c.text("= 増倍のゆらぎ (過剰雑音)", 640, 398, 15, IONIZE, al="C")
        c.text("※ 模式図 (平均 50 倍)", 640, 425, 12, DIM, al="C")
        legend_carriers(c, 500, 470, True)
