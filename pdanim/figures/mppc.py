"""MPPC (SiPM): ガイガーモードの小さな画素をたくさん並べ、光った画素の数で光子を数える"""

from ..theme import *
from ..widgets import hash01, photon, scope, trace
from .base import Figure

SEED = 404
COLS, ROWS, CELL, GX, GY = 14, 9, 30, 90, 128
BURSTS = [1, 3, 2, 4, 1, 2, 5]      # 各回に来る光子の数
EVERY = 80
CROSSTALK_AT = 3                    # クロストークを見せる回 (0 から)


def cells_of(b):
    """b 回目に光る画素 (重ならないように選ぶ)"""
    cells, j = [], 0
    while len(cells) < BURSTS[b]:
        i = int(hash01(SEED, b * 100 + j) * COLS * ROWS)
        if i not in cells:
            cells.append(i)
        j += 1
    return cells


class Mppc(Figure):
    key = "mppc"
    name = "MPPC (SiPM)"
    what = "光子が当たった画素が光り、光った画素の数がパルスの高さになる。4 回目は、となりの画素も光る (クロストーク)"
    source = "模式図。参考: 浜松ホトニクス MPPC 技術資料 KAPD9008E04、S13360 データシート KAPD1052E05"
    view = (76, 92, 718, 356)
    length, still = 4 * EVERY, 256

    def __init__(self, loop=True):
        super().__init__(loop)
        first, count, laps = (12, 4, 3) if loop else (40, len(BURSTS), 1)
        self.bursts = []            # (フレーム, 何回目か, 光子が当たった画素, クロストークの画素)
        for k in range(laps * count):
            b = k % count
            cells, xt = cells_of(b), None
            if b == CROSSTALK_AT:
                xt = cells[0] + (1 if cells[0] % COLS + 1 < COLS else -1)
            self.bursts.append((first + k * EVERY, b + 1, cells, xt))
        self.events = [(t + 2, (len(cells) + (xt is not None)) * 2) for t, _, cells, xt in self.bursts]

    def draw(self, c, f):
        glow, xtalk, now = {}, {}, None
        for t, no, cells, xt in self.bursts:
            if f >= t:
                g = max(1 - (f - t) / 28, 0)
                for i in cells:
                    glow[i] = max(glow.get(i, 0), g)
                if xt is not None:
                    xtalk[xt] = max(xtalk.get(xt, 0), g)
                if f < t + EVERY:
                    now = no, len(cells), xt is not None
        for i in range(COLS * ROWS):
            box = GX + i % COLS * CELL + 2, GY + i // COLS * CELL + 2, CELL - 4, CELL - 4
            c.rect(*box, PANEL)
            c.rect(*box, IONIZE, glow.get(i, 0))
            c.rect(*box, HOLE, xtalk.get(i, 0))
            c.frame(*box, FRAME, 0.8)
        for t, _, cells, _ in self.bursts:
            if t - 10 <= f < t:
                for i in cells:
                    photon(c, GX + (i % COLS + 0.5) * CELL - (t - f) * 3, GY + (i // COLS + 0.5) * CELL - (t - f) * 6, 0.45, 0.9)
        c.text("1 マス = 1 画素 (実物は 3 mm 角に 3600 画素など)", GX, GY + ROWS * CELL + 18, 12, DIM)
        scope(c, 530, 128, 250, 170, trace(self.events, f, 180, 2.5, 0.12, SEED + 7, self.period), 13, DET_COLORS[3], "出力")
        if now:
            no, n, xt = now
            c.text(f"{no} 回目: 光子 {n} 個", 655, 325, 16, FG, 1, True, "C")
            if xt:
                c.text(f"+ クロストーク 1 画素 → 高さ {n + 1}", 655, 350, 14, HOLE, 1, True, "C")
            else:
                c.text(f"→ パルスの高さ {n}", 655, 350, 14, IONIZE, 1, True, "C")
        c.text("光った画素の数 = パルスの高さ", 655, 380, 14, DIM, al="C")
