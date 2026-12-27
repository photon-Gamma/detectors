"""Si PIN フォトダイオード: 光子 1 個 → 電子と正孔 1 組。増倍しないので、弱い光はアンプの雑音に埋もれる"""

from ..theme import *
from ..widgets import hash01, legend_carriers, photon, scope, trace
from .base import Figure, repeat3

SEED = 101
X0, X1, TOP, P_END, N_START, BOT = 110, 470, 140, 170, 430, 462   # 層の位置


class Pd(Figure):
    key = "pd"
    name = "Si PIN フォトダイオード (PD)"
    what = "光子 1 個から、電子と正孔が 1 組できる。1 個の信号は雑音に埋もれ、光が多いと電流として測れる"
    source = "模式図。参考: 浜松ホトニクス Si フォトダイオード カタログ KIRD0001E24"
    view = (16, 84, 788, 444)
    length, still = 410, 268

    def __init__(self, loop=True):
        super().__init__(loop)
        # 強い光に切り替えるフレーム
        self.strong = 200 if loop else 390
        times = [20, 80, 140, *range(200, 280)] if loop else [*range(40, 390, 66), *range(390, 600)]
        # (吸収のフレーム, 横位置, 深さ)
        one = [(t, X0 + 30 + (X1 - X0 - 60) * hash01(SEED, i), P_END + 10 + (N_START - P_END - 20) * hash01(SEED + 1, i))
               for i, t in enumerate(times)]
        self.abs = repeat3(one, self.length) if loop else one
        # 光子 1 個ぶんの電荷 = 高さ 1。強い光の間は、描いた 1 個が 3 個分を表す
        self.events = [(t + 6, 1 if self.weak(t) else 3) for t, _, _ in self.abs]

    def weak(self, f):
        return (f % self.period if self.loop else f) < self.strong

    def draw(self, c, f):
        mid, weak = (X0 + X1) / 2, self.weak(f)
        c.rect(X0, TOP, X1 - X0, P_END - TOP, HOLE, 0.35)
        c.rect(X0, P_END, X1 - X0, N_START - P_END, PANEL)
        c.rect(X0, N_START, X1 - X0, BOT - N_START, ELEC, 0.35)
        c.frame(X0, TOP, X1 - X0, BOT - TOP, FRAME, 1, 1.5)
        c.text("p⁺", X0 - 10, (TOP + P_END) / 2 + 6, 16, FG, 1, True, "R")
        c.text("i 層", X0 - 10, (P_END + N_START) / 2, 16, FG, 1, True, "R")
        c.text("(空乏層)", X0 - 10, (P_END + N_START) / 2 + 20, 12, DIM, al="R")
        c.text("n⁺", X0 - 10, (N_START + BOT) / 2 + 6, 16, FG, 1, True, "R")
        c.text("逆バイアス: 数 V", mid, BOT + 30, 14, DIM, al="C")
        for ta, x, d in self.abs:
            dt = f - ta
            if -12 <= dt < 0:
                photon(c, x, d + dt * (d - 95) / 12, 0, 1)
            elif dt >= 0:
                if d + dt * 6 < N_START:
                    c.circle(x + 5, d + dt * 6, 5, ELEC)
                if d - dt * 4 > P_END:
                    c.circle(x - 5, d - dt * 4, 5, HOLE)
                if dt < 8 and weak:
                    c.ring(x, d, 6 + dt * 2, PHOTON, 1 - dt / 8, 1.5)
        samples = trace(self.events, f, 110 if self.loop else 200, 3, 2.6, SEED + 7, self.period)
        scope(c, 500, 130, 280, 190, samples, 30, DET_COLORS[0], "出力 (アンプの雑音を含む)")
        if weak:
            c.text("光子 1 個の信号は", 640, 350, 15, FG, al="C")
            c.text("雑音に埋もれて見えない", 640, 372, 15, IONIZE, 1, True, "C")
        else:
            c.text("光子がたくさん来ると", 640, 350, 15, FG, al="C")
            c.text("電流としてはっきり測れる", 640, 372, 15, FIELD, 1, True, "C")
        legend_carriers(c, 540, 440)
