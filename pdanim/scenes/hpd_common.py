"""HPD の説明動画 (hpd1〜hpd3) に共通: 章の扉と、データの注記。"""

from ..data import count_text, hpd
from ..scene import scene
from ..theme import *
from ..widgets import ramp

TITLE, CARD = 150, 120      # タイトル・おわり / 章の扉 のフレーム数


def card(part, name, big, sub, small="", frames=CARD):
    """章番号と題だけの画面"""
    @scene(name, big, frames, part=part)
    def draw(c, f):
        cx, a, b = WIDTH / 2, ramp(f, 0, 25), ramp(f, 18, 25)
        w = max(c.text_width(big, 56, True), 300)
        c.text(big, cx, 290, 56, FG, a, True, "C")
        c.line(cx - w / 2, 318, cx + w / 2, 318, GOLD, 0.7 * b, 2)
        c.text(sub, cx, 370, 28, FG, b, al="C")
        c.text(small, cx, 412, 20, DIM, b, al="C")


def trials(c, table, x, y, a=1.0):
    """「試行: 3 万個 (Geant4)」 (数はデータの説明の行から)"""
    c.text(f"試行: {count_text(hpd(table).note_num('keV、', ' 電子'))} 個 (Geant4)", x, y, 15, DIM, a)


def hist(name, *cols):
    """波高分布の表: ビンの左端, ビンの幅, 列ごとの値"""
    t = hpd(name)
    lows = t.num("electrons_low")
    return lows, lows[1] - lows[0], [t.num(k) for k in cols]
