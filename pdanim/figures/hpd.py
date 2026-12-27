"""HPD: 光電面の光電子を高電圧で半導体 (AD) に打ち込み、1 段目で一気に約 1500 倍にする"""

import math

from ..theme import *
from ..widgets import clamp, hash01, photon, scope, trace
from .base import Figure

SEED = 505
EVERY, FLIGHT = 85, 18              # 1 回のフレーム数、光電子が飛ぶフレーム数
CATH_X, CHIP_X, MID_Y = 100, 455, 265


class Hpd(Figure):
    key = "hpd"
    name = "ハイブリッド光検出器 (HPD)"
    what = "光電子を −8 kV で加速して半導体に打ち込み (約 1500 倍)、なだれでさらに増やす (約 80 倍)"
    source = "模式図。参考: 浜松ホトニクス HPD TPMH1361E03、Suyama ほか, IEEE TNS 51, 1056 (2004)"
    view = (36, 112, 758, 322)
    length, still = 3 * EVERY, 58

    def __init__(self, loop=True):
        super().__init__(loop)
        first, count, laps = (14, 3, 3) if loop else (40, 4, 1)
        self.times = [first + r * EVERY for r in range(count * laps)]
        self.events = [(t + FLIGHT + 10, 6 * (1 + 0.04 * (hash01(SEED, r % count) * 2 - 1))) for r, t in enumerate(self.times)]

    def draw(self, c, f):
        c.rect(50, 130, 470, 270, PANEL, 0.8)
        c.frame(50, 130, 470, 270, FRAME, 1, 1.5)
        c.text("真空", 62, 150, 12, DIM)
        c.polyline([(CATH_X - 10 + 30 * s * s, MID_Y + s * 200) for s in (k / 10 - 0.5 for k in range(11))], CATHODE, 1, 6)
        c.text("光電面", CATH_X - 5, 392, 13, FG, al="C")
        for y in range(190, 341, 50):
            c.line(150, y, 420, y, GRID, 0.7)
            c.polygon([(428, y), (418, y - 5), (418, y + 5)], GRID, 0.7)
        c.text("−8 kV で加速", 285, 170, 15, IONIZE, 1, True, "C")
        chip = CHIP_X, MID_Y - 60, 30, 120
        c.rect(*chip, ELEC, 0.35)
        c.frame(*chip, ELEC, 1, 1.5)
        c.text("AD", CHIP_X + 15, MID_Y + 82, 13, FG, 1, True, "C")
        c.text("(アバランシェ", CHIP_X + 15, MID_Y + 99, 11, DIM, al="C")
        c.text("ダイオード)", CHIP_X + 15, MID_Y + 113, 11, DIM, al="C")
        for t in self.times:
            dt = f - t
            if -12 <= dt < 0:
                photon(c, CATH_X - 30 + dt * 2.5, MID_Y + dt * 4, 0.53, 0.85)
            elif 0 <= dt < FLIGHT:
                c.circle(CATH_X + (CHIP_X - CATH_X) * (dt / FLIGHT) ** 2, MID_Y, 5, ELEC)   # だんだん速くなる
            elif FLIGHT <= dt < EVERY:
                self._impact(c, dt - FLIGHT, chip)
        scope(c, 545, 130, 235, 170, trace(self.events, f, 180, 3, 0.2, SEED + 7, self.period), 10, DET_COLORS[4], "出力")
        c.text("高さがほぼそろう", 662, 330, 15, FIELD, 1, True, "C")
        c.text("合計 約 12 万倍", 662, 356, 14, DIM, al="C")

    def _impact(self, c, age, chip):
        """打ち込み (①) と、なだれ (②)"""
        k, fade = min(age / 10, 1), clamp(1 - (age - 30) / 30)
        for j in range(120):
            a, rr = hash01(SEED + 3, j) * math.tau, 26 * k * math.sqrt(hash01(SEED + 4, j))
            c.circle(CHIP_X + 15 + rr * math.cos(a) * 0.5, MID_Y + rr * math.sin(a) * 1.6, 1.6, ELEC, 0.85 * fade)
        c.text("① 打ち込み 約 1500 倍", 300, 330, 14, FG, fade, True, "C")
        if age > 12:
            g = min((age - 12) / 10, 1) * fade
            c.rect(*chip, IONIZE, 0.45 * g)
            c.text("② なだれ 約 80 倍", 300, 356, 14, IONIZE, g, True, "C")
