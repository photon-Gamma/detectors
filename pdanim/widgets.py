"""どの動画でも使う部品: 動きの関数、見出し、字幕、グラフ、箱、矢印、波形。"""

import math
from functools import lru_cache

from .theme import *  # noqa: F403  (色の名前)

_M64 = (1 << 64) - 1


# ------------------------------------------------ 動き
def clamp(v, lo=0.0, hi=1.0):
    return min(max(v, lo), hi)


def ease(t):
    """0〜1 になめらかに上がる"""
    t = clamp(t)
    return t * t * (3 - 2 * t)


def appear(f, start, dur):
    """フレーム f が start から dur かけて 0 → 1 (なめらか)"""
    return ease((f - start) / max(dur, 1))


def ramp(f, start, dur):
    """フレーム f が start から dur かけて 0 → 1 (一定の速さ)"""
    return clamp((f - start) / max(dur, 1))


class Pager:
    """シーンの中のページ。pg = いまのページ (0 から)、lf = ページの中のフレーム、
    p(k, off, dur) = k ページ目の始まりから off フレーム後に現れる度合い"""

    def __init__(self, f, starts):
        self.f, self.starts = f, starts
        self.pg = max((i for i, s in enumerate(starts) if f >= s), default=0)
        self.lf = f - starts[self.pg]

    def __call__(self, k, off=0, dur=25):
        return ramp(self.f, self.starts[k] + off, dur)


# ------------------------------------------------ 決まった乱数 (同じ番号なら同じ値, [0, 1))
@lru_cache(None)
def hash01(seed, i):
    z = ((seed ^ (i * 0x9E3779B9 & _M64)) + 0x9E3779B97F4A7C15) & _M64
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9 & _M64
    z = (z ^ (z >> 27)) * 0x94D049BB133111EB & _M64
    return ((z ^ (z >> 31)) >> 40) / (1 << 24)


@lru_cache(None)
def scatter01(i):
    """HPD の動画の散らばり用"""
    z = (i + 0x9E3779B97F4A7C15 & _M64) * 0xBF58476D1CE4E5B9 & _M64
    z = (z ^ (z >> 31)) * 0x94D049BB133111EB & _M64
    z ^= z >> 29
    return (z >> 40) / (1 << 24)


# ------------------------------------------------ 画面の決まった部分
def header(c, title, sub=""):
    c.text(title, 40, 52, 32, FG, 1, True)
    c.text(sub, 40 + c.text_width(title, 32, True) + 18, 50, 18, DIM)
    c.line(40, 70, WIDTH - 40, 70, GRID)


def badge(c, text, col=DIM):
    """右上の札 (「模式図」など)"""
    x, y, w = WIDTH - 40, 50, c.text_width(text, 15, True) + 20
    c.rect(x - w, y - 20, w, 28, col, 0.18)
    c.frame(x - w, y - 20, w, 28, col, 0.8, 1.2)
    c.text(text, x - 10, y, 15, col, 1, True, "R")


def caption(c, lines, a, source, page, total):
    """字幕帯・字幕 (1〜2 行)・出典・ページ番号"""
    if lines:
        c.rect(0, 618, WIDTH, 102, (8, 11, 20), 0.85)
        a = clamp(a)
        if len(lines) == 1:
            c.text(lines[0], WIDTH / 2, 677, 27, FG, a, al="C")
        else:
            c.text(lines[0], WIDTH / 2, 664, 24, FG, a, al="C")
            c.text(lines[1], WIDTH / 2, 699, 24, FG, a, al="C")
    if source:
        c.text(source, WIDTH - 14, 636, 12, DIM, 0.9, al="R")
    c.text(f"p. {page} / {total}", 14, 637, 14, DIM, 1, True)


# ------------------------------------------------ 箱・矢印・凡例
def boxed(c, x, y, w, h, lines, col, a, size):
    """箱と中の文字 (中央寄せ)。1 行目が太字"""
    if a <= 0:
        return
    c.rect(x, y, w, h, col, 0.14 * a)
    c.frame(x, y, w, h, col, 0.85 * a, 1.6)
    n = len(lines)
    for k, s in enumerate(lines):
        yy = y + h / 2 + (k - (n - 1) / 2) * size * 1.35 + size * 0.35
        c.text(s, x + w / 2, yy, size, DIM if k else FG, a, k == 0, "C")


def stack(c, f, x, y, w, h, gap, items, size):
    """箱を縦に並べて 1 つずつ出す。items = [(出すフレーム, 行, 色)]。最後に出た箱を強調する"""
    latest = max((k for k, it in enumerate(items) if f >= it[0]), default=-1)
    for k, (start, lines, col) in enumerate(items):
        boxed(c, x, y + k * (h + gap), w, h, lines, col if k == latest else DIM, ramp(f, start, 20), size)


def arrow(c, x0, y0, x1, y1, col, a=1.0, lw=1.0):
    if a <= 0:
        return
    dx, dy = x1 - x0, y1 - y0
    n = max(math.hypot(dx, dy), 1e-3)
    ux, uy, s = dx / n, dy / n, 6 + lw * 2
    c.line(x0, y0, x1 - ux * s * 0.8, y1 - uy * s * 0.8, col, a, lw)
    c.polygon([(x1, y1), (x1 - ux * s - uy * s * 0.55, y1 - uy * s + ux * s * 0.55),
               (x1 - ux * s + uy * s * 0.55, y1 - uy * s - ux * s * 0.55)], col, a)


def legend_row(c, x, y, col, text, point=False, a=1.0):
    """凡例の 1 行 (点か線)"""
    if point:
        c.circle(x + 12, y - 5, 6.5, BG, a)
        c.circle(x + 12, y - 5, 5, col, a)
    else:
        c.line(x, y - 5, x + 24, y - 5, col, a, 3)
    c.text(text, x + 34, y, 15, FG, a)


def carrier(c, x, y, r, elec):
    """電子 (−) か正孔 (+) の丸"""
    col = ELEC if elec else HOLE
    c.circle(x, y, r * 1.375, col, 0.25)
    c.circle(x, y, r, col)
    c.line(x - r * 0.55, y, x + r * 0.55, y, WHITE, 1, r * 0.225)
    if not elec:
        c.line(x, y - r * 0.55, x, y + r * 0.55, WHITE, 1, r * 0.225)


def legend_carriers(c, x, y, ionize=False):
    """電子・正孔・光子 (・衝突電離) の凡例"""
    carrier(c, x, y - 6, 7, True)
    c.text("電子", x + 14, y, 15, FG)
    carrier(c, x + 70, y - 6, 7, False)
    c.text("正孔", x + 84, y, 15, FG)
    x += 140
    c.polyline([(x - 10 + k * 1.8, y - 6 + 3.5 * math.sin(k * 1.4)) for k in range(13)], PHOTON, 1, 2)
    c.text("光子", x + 18, y, 15, FG)
    if ionize:
        c.ring(x + 76, y - 6, 7, IONIZE, 1, 2)
        c.text("衝突電離", x + 90, y, 15, FG)


def photon(c, x, y, dx, dy, a=1.0):
    """飛んでくる光子 (点と尾)。(dx, dy) は進む向き"""
    c.line(x - dx * 18, y - dy * 18, x, y, PHOTON, 0.35 * a, 3)
    c.circle(x, y, 5, PHOTON, a)


def wave(c, x0, x1, y, a=1.0):
    """光子 (波線) を横向きに"""
    if x1 > x0:
        n = int((x1 - x0) / 3) + 1
        xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
        c.polyline([(x, y + 6 * math.sin((x - x0) * 0.25)) for x in xs], PHOTON, a, 2.2)


def xray(c, x0, y0, x1, y1, a=1.0, reveal=1.0):
    """X 線 (細かい波線)。reveal (0〜1) のところまで"""
    if a <= 0 or reveal <= 0:
        return
    dx, dy = x1 - x0, y1 - y0
    n_len = max(math.hypot(dx, dy), 1.0)
    nx, ny, n = -dy / n_len, dx / n_len, int(n_len / 2.5) + 2
    pts = []
    for k in range(int(n * min(reveal, 1.0)) + 1):
        t = k / n
        w = 4 * math.sin(t * n_len * 0.5)
        pts.append((x0 + dx * t + nx * w, y0 + dy * t + ny * w))
    c.polyline(pts, XRAY, a, 2)


# ------------------------------------------------ 波形
def pulse(dt, tau):
    """パルスの形 (dt フレーム後の高さ, 最大 1)"""
    return 0.0 if dt < 0 else dt / tau * math.exp(1 - dt / tau)


def pulse_shape(t):
    """パルスの形 (立ち上がり 0.4、減衰 2.5。最大は約 0.75)"""
    return 0.0 if t <= 0 else (1 - math.exp(-t / 0.4)) * math.exp(-t / 2.5)


def trace(events, f, n, tau, noise, seed, period=None):
    """直近 n フレームの波形 = Σ 高さ × パルス + 雑音。period があれば、雑音も period でくり返す"""
    out = []
    near = [(t0, amp) for t0, amp in events if f - n - tau * 12 < t0 <= f]
    for t in range(f - n + 1, f + 1):
        v = sum(amp * pulse(t - t0, tau) for t0, amp in near if 0 <= t - t0 < tau * 12)
        k = t % period if period else abs(t)
        out.append(v + noise * (hash01(seed, k) * 2 - 1))
    return out


def scope(c, x, y, w, h, samples, ymax, col, label):
    """出力波形の枠"""
    c.rect(x, y, w, h, SCOPE_BG)
    c.frame(x, y, w, h, FRAME, 1, 1.2)
    c.text(label, x + 8, y + 18, 12, DIM)
    base = y + h - 14
    c.line(x + 4, base, x + w - 4, base, GRID)
    n = len(samples) - 1
    c.polyline([(x + 6 + (w - 12) * i / n, base - clamp(v / ymax, -0.05, 1) * (h - 34)) for i, v in enumerate(samples)], col, 1, 1.6)


def peaks_chart(c, x, y, w, h, mean, width, col, k, title):
    """パルスの高さの分布 (光電子 n 個のピークを正規分布で重ねた模式図)。width(n) = ピークの標準偏差"""
    c.rect(x, y, w, h, SCOPE_BG)
    c.frame(x, y, w, h, FRAME, 1, 1.2)
    c.text(title, x + 8, y + 18, 12, DIM)
    x0, x1, base, top, xmax, steps = x + 14, x + w - 10, y + h - 22, y + 30, 7.0, 240
    c.line(x0, base, x1, base, GRID)
    for n in range(1, 7):
        c.text(str(n), x0 + (x1 - x0) * n / xmax, base + 15, 11, DIM, al="C")
    c.text("光電子の数 →", x1, base + 15, 10, DIM, al="R")

    def density(v):
        return sum(math.exp(-mean) * mean**n / math.factorial(n) * math.exp(-((v - n) / s) ** 2 / 2) / s
                   for n in range(1, 9) for s in [max(width(n), 0.02)])

    vals = [density(xmax * i / steps) for i in range(steps + 1)]
    peak = max(vals)
    line = [(x0 + (x1 - x0) * i / steps, base - v / peak * (base - top) * k) for i, v in enumerate(vals)]
    c.polygon([(x0, base), *line, (x1, base)], col, 0.35)
    c.polyline(line, col, 1, 1.8)


# ------------------------------------------------ グラフ
def tick_text(v):
    """目盛りの数を短く"""
    return f"{round(v):,}" if abs(v - round(v)) < 1e-9 else f"{v:.2f}".rstrip("0")


class Plot:
    """グラフの枠 (x, y, w, h) と軸の範囲"""

    def __init__(self, x, y, w, h, x0, x1, y0, y1):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    def px(self, v):
        return self.x + (v - self.x0) / (self.x1 - self.x0) * self.w

    def py(self, v):
        return self.y + self.h - (v - self.y0) / (self.y1 - self.y0) * self.h

    def _cy(self, v):
        return self.py(clamp(v, self.y0, self.y1))

    def axes(self, c, xlabel, ylabel, xt, yt, a=1.0):
        """枠・目盛り・軸の名前。目盛りは値の並びか {値: 文字}"""
        if a <= 0:
            return
        c.rect(self.x, self.y, self.w, self.h, PANEL, 0.55 * a)
        for v in xt:
            c.line(self.px(v), self.y, self.px(v), self.y + self.h, GRID, 0.35 * a)
            c.text(xt[v] if isinstance(xt, dict) else tick_text(v), self.px(v), self.y + self.h + 20, 14, DIM, a, al="C")
        for v in yt:
            c.line(self.x, self.py(v), self.x + self.w, self.py(v), GRID, 0.35 * a)
            c.text(yt[v] if isinstance(yt, dict) else tick_text(v), self.x - 8, self.py(v) + 5, 14, DIM, a, al="R")
        c.frame(self.x, self.y, self.w, self.h, FRAME, a, 1.5)
        c.text(xlabel, self.x + self.w / 2, self.y + self.h + 44, 15, FG, a, al="C")
        c.text(ylabel, self.x, self.y - 12, 15, FG, a)

    def _in(self, x, y):
        return math.isfinite(x) and math.isfinite(y) and self.x0 - 1e-9 <= x <= self.x1 + 1e-9

    def line(self, c, pts, col, a=1.0, lw=2.0, reveal=1.0):
        """折れ線 (計算)。reveal (0〜1) で左から順に描く"""
        n = math.ceil(len(pts) * clamp(reveal))
        c.polyline([(self.px(x), self._cy(y)) for x, y in pts[:n] if self._in(x, y)], col, a, lw)

    def points(self, c, pts, col, a=1.0, r=5.0):
        """点 (論文の値)"""
        for x, y in pts:
            if self._in(x, y):
                c.circle(self.px(x), self._cy(y), r + 1.5, BG, a)
                c.circle(self.px(x), self._cy(y), r, col, a)

    def stairs(self, c, lows, width, vals, col, a=1.0, lw=2.0, fill=0.0):
        """ヒストグラム。lows はビンの左端"""
        if a <= 0:
            return
        p = []
        for lo, v in zip(lows, vals):
            if lo + width <= self.x1 + 1e-9 and math.isfinite(v):
                p += [(self.px(lo), self._cy(v)), (self.px(lo + width), self._cy(v))]
        if p and fill > 0:
            base = self.y + self.h
            c.polygon([(p[0][0], base), *p, (p[-1][0], base)], col, fill * a)
        c.polyline(p, col, a, lw)

    def vmark(self, c, x, col, a=1.0, label=""):
        """縦の点線と小さな文字"""
        c.dashed(self.px(x), self.y, self.px(x), self.y + self.h, col, 0.8 * a, 1.5)
        c.text(label, self.px(x) + 6, self.y + 20, 14, col, a, True)
