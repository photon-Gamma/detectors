"""1 フレームの画像と描画。中身は Skia (skia-python)。

座標はすべて 1280×720 のレイアウトで書く。素材や部品は `place` で好きな位置と大きさに置ける。
図形も文字も、拡大してから描くのでぼやけない。
"""

import math
import os
import sys
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
import skia

from .theme import BG, HEIGHT, WIDTH, light

FONT_FILES = [
    "/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "C:/Windows/Fonts/YuGothM.ttc",
    "C:/Windows/Fonts/meiryo.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
FONT_NAMES = ["Hiragino Sans", "Yu Gothic", "Meiryo", "IPAPGothic", "Noto Sans CJK JP"]


@lru_cache(None)
def typeface():
    """日本語のフォント。環境変数 PD_FONT でファイルを指定できる"""
    want = os.environ.get("PD_FONT")
    if want:
        tf = skia.Typeface.MakeFromFile(want) if Path(want).exists() else None
        if tf is None:
            raise SystemExit(f"PD_FONT のフォントを読めません: {want}")
        return tf
    for f in FONT_FILES:
        if Path(f).exists():
            tf = skia.Typeface.MakeFromFile(f)
            if tf is not None and tf.unicharToGlyph(ord("光")):
                return tf
    for n in FONT_NAMES:
        tf = skia.Typeface.MakeFromName(n, skia.FontStyle.Normal())
        if tf is not None and tf.unicharToGlyph(ord("光")):
            return tf
    raise SystemExit("日本語のフォントが見つかりません。環境変数 PD_FONT にフォントのファイルを指定してください")


@lru_cache(None)
def _font(px, bold):
    f = skia.Font(typeface(), px)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    f.setEmbolden(bold)
    return f


_missing = set()


@lru_cache(4096)
def _runs(s, px, bold):
    """(文字列, 大きさ, 持ち上げ, 横位置) に分ける。上付きの ⁺ はフォントにないことが多いので、+ を縮めて持ち上げる"""
    runs, x = [], 0.0
    for part in _split(s):
        size, lift, t = (px * 0.62, px * 0.42, "+") if part == "⁺" else (px, 0.0, part)
        for ch in t:
            if ch not in _missing and not typeface().unicharToGlyph(ord(ch)):
                _missing.add(ch)
                print(f"警告: フォントに「{ch}」(U+{ord(ch):04X}) がありません", file=sys.stderr)
        runs.append((t, size, lift, x))
        x += _font(size, bold).measureText(t)
    return runs, x


def _split(s):
    out, cur = [], ""
    for ch in s:
        if ch == "⁺":
            out += [cur, ch] if cur else [ch]
            cur = ""
        else:
            cur += ch
    return out + ([cur] if cur else [])


def missing_glyphs():
    return set(_missing)


def _path(pts, close):
    p = skia.Path()
    p.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close)
    return p


class Canvas:
    """view = (左, 上, 幅, 高さ) を scale 倍で描く。theme="light" は白い背景の色にする"""

    def __init__(self, view=(0, 0, WIDTH, HEIGHT), scale=1.0, theme="dark"):
        x, y, w, h = view
        # H.264 の yuv420p は縦横とも偶数でないといけない
        self.w, self.h = (int(round(v * scale / 2)) * 2 for v in (w, h))
        self._buf = np.zeros((self.h, self.w, 4), np.uint8)
        self._surface = skia.Surface(self._buf, colorType=skia.kRGBA_8888_ColorType)
        self._c = self._surface.getCanvas()
        self._c.scale(scale, scale)
        self._c.translate(-x, -y)
        self._map = light if theme == "light" else (lambda c: c)
        self.theme = theme

    # ---- 出力
    def rgb(self):
        self._surface.flushAndSubmit()
        return self._buf[:, :, :3]

    def clear(self, col=BG):
        self._c.clear(skia.Color(*self._map(col)))

    def fade(self, k):
        """全体を暗くする。1 でそのまま、0 で真っ黒"""
        if k < 1:
            self._c.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, 1 - max(k, 0.0))))

    @contextmanager
    def place(self, x, y, scale=1.0, origin=(0, 0), clip=None):
        """この中で描いたもの (origin を左上とする座標) を、(x, y) に scale 倍で置く"""
        self._c.save()
        self._c.translate(x, y)
        self._c.scale(scale, scale)
        if clip:
            self._c.clipRect(skia.Rect.MakeWH(*clip), True)
        self._c.translate(-origin[0], -origin[1])
        try:
            yield self
        finally:
            self._c.restore()

    # ---- 図形
    def _paint(self, col, a, lw=None):
        r, g, b = self._map(tuple(col))
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(r / 255, g / 255, b / 255, min(max(a, 0.0), 1.0)))
        if lw is not None:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(lw)
        return p

    def rect(self, x, y, w, h, col, a=1.0):
        if a > 0 and w > 0 and h > 0:
            self._c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), self._paint(col, a))

    def frame(self, x, y, w, h, col, a=1.0, lw=1.0):
        if a > 0:
            self._c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), self._paint(col, a, lw))

    def circle(self, x, y, r, col, a=1.0):
        if a > 0 and r > 0:
            self._c.drawCircle(x, y, r, self._paint(col, a))

    def ring(self, x, y, r, col, a=1.0, lw=1.0):
        if a > 0 and r > 0:
            self._c.drawCircle(x, y, r, self._paint(col, a, lw))

    def polyline(self, pts, col, a=1.0, lw=1.0):
        pts = [p for p in pts if math.isfinite(p[0]) and math.isfinite(p[1])]
        if a <= 0 or len(pts) < 2:
            return
        p = self._paint(col, a, lw)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        self._c.drawPath(_path(pts, False), p)

    def line(self, x0, y0, x1, y1, col, a=1.0, lw=1.0):
        self.polyline([(x0, y0), (x1, y1)], col, a, lw)

    def dashed(self, x0, y0, x1, y1, col, a=1.0, lw=1.0, on=6.0, off=5.0):
        if a > 0:
            p = self._paint(col, a, lw)
            p.setPathEffect(skia.DashPathEffect.Make([on, off], 0))
            self._c.drawPath(_path([(x0, y0), (x1, y1)], False), p)

    def polygon(self, pts, col, a=1.0):
        if a > 0 and len(pts) >= 3:
            self._c.drawPath(_path(pts, True), self._paint(col, a))

    # ---- 文字 (y はベースライン)
    def text_width(self, s, px, bold=False):
        return _runs(s, px, bold)[1]

    def text(self, s, x, y, px, col, a=1.0, bold=False, al="L"):
        if a <= 0 or not s:
            return
        runs, w = _runs(s, px, bold)
        x -= {"L": 0, "C": w / 2, "R": w}[al]
        paint = self._paint(col, a)
        for t, size, lift, dx in runs:
            self._c.drawString(t, x + dx, y - lift, _font(size, bold), paint)
