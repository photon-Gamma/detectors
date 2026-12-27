"""PMT: 光電面で光電子にし、真空中のダイノードで段ごとに増やす"""

import math

from ..theme import *
from ..widgets import clamp, hash01, photon, scope, trace
from .base import Figure

SEED = 303
STAGES, DELTA = 6, 4        # 段の数と、1 段の平均の倍率 (模式図)
HOP, RUN = 12, 125          # 1 段進むフレーム数、1 回のフレーム数


def node(i):
    """0 = 光電面, 1〜6 = ダイノード, 7 = アノード"""
    if i == 0:
        return 92, 265
    if i > STAGES:
        return 712, 265
    return 175 + (i - 1) * 98, 335 if i % 2 else 195


def gauss(i):
    u1, u2 = max(hash01(SEED, i), 1e-6), hash01(SEED + 1, i)
    return math.sqrt(-2 * math.log(u1)) * math.cos(math.tau * u2)


def one_run(r):
    """段ごとの電子の数。平均 δn、分散 δn (ポアソン分布を正規分布で近似、1 以上)"""
    n = [1]
    for k in range(STAGES):
        m = n[-1] * DELTA
        n.append(int(max(round(m + math.sqrt(m) * gauss(r * 10 + k)), 1)))
    return n


class Pmt(Figure):
    key = "pmt"
    name = "光電子増倍管 (PMT)"
    what = "光電面で出た光電子 1 個を、真空中のダイノードに次々ぶつけて、段ごとに増やす"
    source = "模式図。参考: 浜松ホトニクス PMT ハンドブック 第 4 版 (2017)、同 技術解説 PMT_4-15 (段数)"
    view = (36, 112, 750, 520)
    length, still = 3 * RUN, 69

    def __init__(self, loop=True):
        super().__init__(loop)
        self.first, self.count = (16, 3) if loop else (40, 4)
        self.runs = [one_run(r) for r in range(self.count)] * (3 if loop else 1)
        self.events = [(self.first + r * RUN + HOP * (STAGES + 1), n[-1] / DELTA**STAGES * 6) for r, n in enumerate(self.runs)]

    def draw(self, c, f):
        c.rect(50, 130, 720, 270, PANEL, 0.8)
        c.frame(50, 130, 720, 270, FRAME, 1, 1.5)
        c.text("真空のガラス管", 62, 150, 12, DIM)
        c.polyline([(82 + 30 * s * s, 265 + s * 200) for s in (k / 10 - 0.5 for k in range(11))], CATHODE, 1, 6)
        c.text("光電面", 82, 390, 13, FG, al="C")
        for i in range(1, STAGES + 1):
            (x, y), dy = node(i), 1 if i % 2 else -1
            c.polyline([(x - 30, y + dy * 6), (x, y + dy * 16), (x + 30, y + dy * 6)], GRID, 1, 6)
            c.text(f"D{i}", x, y + dy * 40 + 5, 12, DIM, al="C")
        ax, ay = node(STAGES + 1)
        c.rect(ax, ay - 40, 10, 80, GRID)
        c.text("アノード", ax + 5, ay + 60, 12, DIM, al="C")
        c.text("電圧: kV 級 (段ごとに分圧)", 760, 392, 12, DIM, al="R")
        for r, n in enumerate(self.runs):
            dt = f - self.first - r * RUN
            if -14 <= dt < 0:
                photon(c, 70 + dt * 2.5, 265 + dt * 4, 0.53, 0.85)
            if 0 <= dt < RUN:
                hop = dt // HOP
                if hop <= STAGES:
                    self._swarm(c, n[hop], hop, dt % HOP / HOP)
                # 電子が進んだ段までの数だけを出す
                c.text(f"{r % self.count + 1} 回目: {' → '.join(map(str, n[:hop + 1]))}", 60, 440, 15, FG)
        c.text("1 段で約 4 倍 × 6 段 → 約 4000 倍 (模式図)", 60, 470, 14, DIM)
        c.text("実機は 9〜12 段で 100 万倍ほど", 60, 494, 14, DIM)
        scope(c, 450, 420, 320, 180, trace(self.events, f, 200, 3, 0.25, SEED + 7, self.period), 12, DET_COLORS[2], "出力")
        c.text("高さのばらつきは", 60, 540, 15, FG)
        c.text("APD より小さい", 60, 564, 15, FIELD, 1, True)

    def _swarm(self, c, count, hop, k):
        """hop 段目から次へ飛ぶ電子の群れ (点は 40 個まで)"""
        (xa, ya), (xb, yb) = node(hop), node(hop + 1)
        x, y, dots = xa + (xb - xa) * k, ya + (yb - ya) * k, int(clamp(count, 1, 40))
        spread = 4 + math.sqrt(dots) * 3
        for j in range(dots):
            a, rr = hash01(SEED + 5, j) * math.tau, spread * math.sqrt(hash01(SEED + 6, j))
            c.circle(x + rr * math.cos(a), y + rr * math.sin(a), 2.6, ELEC, 0.95)
        c.text(str(count), x, y - spread - 8, 13, FG, 1, True, "C")
