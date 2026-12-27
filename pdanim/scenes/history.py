"""歴史の動画 (history): 光検出器が理想に近づいてきた流れ。

検出器の動く図は素材 (figures/) を埋め込み、年・できごと・値は script/history_table.md から描く。
"""

import math

from ..data import history
from ..figures import FIGURES
from ..scene import scene
from ..theme import *
from ..widgets import Plot, appear, header, hash01, photon, wave

ERA_STEP = 150


def _moments(c, f, name, x, w, y=100, h=112):
    """できごとの札を、出るページの順に縦に並べる。いま話しているものを強調する"""
    items = history().eras[name]
    latest = max((k for k, m in enumerate(items) if f >= m.page * ERA_STEP), default=-1)
    for k, m in enumerate(items):
        a, on = appear(f, m.page * ERA_STEP + 8, 20), k == latest
        y0 = y + k * (h + 14)
        c.rect(x, y0, w, h, PANEL, 0.95 * a)
        c.rect(x, y0, 5, h, GOLD if on else FRAME, a)
        c.frame(x, y0, w, h, GOLD if on else FRAME, a * (0.9 if on else 0.6), 1.5)
        c.text(m.year, x + 20, y0 + (37 if h >= 100 else 34), 26, GOLD if on else DIM, a, True)
        # 札が低いときは、できごとを年の右に置く
        tx, ty = (x + 20, y0 + 67) if h >= 100 else (x + 100, y0 + 33)
        c.text(m.what, tx, ty, 17, FG, a * (1 if on else 0.75), True)
        c.text(m.meaning, x + 20, y0 + (94 if h >= 100 else 66), 14, DIM, a)


def _fig(c, f, key, x, y, w, h, a=1.0):
    """素材を (x, y, w, h) の中央に、入る大きさで置く"""
    fig = FIGURES[key]()
    _, _, vw, vh = fig.view
    k = min(w / vw, h / (vh - 24))
    x0, y0 = x + (w - vw * k) / 2, y + (h - (vh - 24) * k) / 2
    fig.place(c, f, x0, y0, k)
    if a < 1:
        c.rect(x0 - 2, y0 - 2, vw * k + 4, (vh - 24) * k + 4, BG, 1 - a)


@scene("hist_title", "タイトル", 150)
def title(c, f):
    cx = WIDTH / 2
    c.text("理想の光検出器への道のり", cx, 185, 26, GOLD, appear(f, 0, 25), al="C")
    c.text("光検出器の歴史", cx, 270, 60, FG, appear(f, 0, 25), True, "C")
    c.text("8 つの指標が、いつ・どの検出器で・どこまで達成されたか", cx, 335, 25, DIM, appear(f, 15, 25), al="C")
    c.text("理想: 光子が 1 個来たら、必ず・すぐに・正確な時刻で・1 個と数えられる", cx, 420, 22, FIELD, appear(f, 40, 25), al="C")


# ------------------------------------------------ 理想の検出器
@scene("hist_ideal", "理想の検出器とは", 660, [0, 180, 480])
def ideal(c, f, p):
    header(c, "理想の検出器とは", "何を目指してきたか")
    if p.pg == 0:
        x, w = 200, 880
        for y, name, col in ((190, "光子", PHOTON), (420, "信号", SIM)):
            c.rect(x, y - 60, w, 120, SCOPE_BG)
            c.frame(x, y - 60, w, 120, FRAME, 1, 1.5)
            c.text(name, x - 20, y + 6, 20, col, 1, True, "R")
        hits, now = (0.12, 0.3, 0.38, 0.66, 0.85), min(f / 140, 1)
        for h in hits:
            if h <= now:
                c.line(x + h * w, 160, x + h * w, 222, PHOTON, 1, 4)
        pts = [(x + i / 440 * w, 462 - 80 * max((math.exp(-((i / 440 - h) / 0.006) ** 2) for h in hits), default=0))
               for i in range(int(440 * now) + 1)]
        c.polyline(pts, SIM, 1, 2.5)
        c.text("光子が来た時刻に、来た数だけ、同じ高さの信号。光がなければ何も出ない (イメージ図)", 640, 530, 19, FG, p(0, 90, 20), al="C")
        return
    xs = (90, 400, 680)
    for x, s in zip(xs, ("指標", "理想", "意味")):
        c.text(s, x, 112, 16, DIM, p(1, 0, 15), True)
    for k, (name, best, mean) in enumerate(history().ideal):
        a, y = p(1, 10 + k * 28, 18), 126 + k * 46
        c.rect(70, y, 1140, 40, PANEL, 0.9 * a)
        c.rect(70, y, 5, 40, LANE_COLORS[k % 8], a)
        c.text(name, xs[0], y + 27, 19, FG, a, True)
        c.text(best, xs[1], y + 27, 19, FIELD, a, True)
        c.text(mean, xs[2], y + 26, 16, DIM, a)
    for k, (s, x) in enumerate((("APD: 増倍を上げると、増倍のゆらぎも増える", 70), ("超伝導: 性能は理想に近いが、冷却が必要", 650))):
        a = p(2, 10 + k * 40, 20)
        c.rect(x, 520, 560, 64, HOLE, 0.12 * a)
        c.frame(x, 520, 560, 64, HOLE, a, 1.5)
        c.text(s, x + 280, 559, 19, FG, a, True, "C")


# ------------------------------------------------ 光を測りはじめる
def _thermometer(c, x, y, w, h, f):
    """赤の外側に置いた温度計の目盛りが上がる"""
    for i in range(24):                      # プリズムで分けた光
        t = i / 23
        col = tuple(int(v) for v in (90 + 165 * t, 110 + 100 * math.sin(math.pi * t), 255 - 215 * t))
        c.rect(x + 20 + i * 6, y + h - 40, 6.4, 22, col)
    rise = appear(f, 30, 80)
    for tx, up, lab in ((x + 95, 0.25, "可視"), (x + 205, 0.85, "赤外")):
        c.rect(tx - 6, y + 20, 12, h - 70, SCOPE_BG)
        c.frame(tx - 6, y + 20, 12, h - 70, GLASS, 1, 1.5)
        top = (h - 78) * (0.12 + (up - 0.12) * rise)
        c.rect(tx - 3, y + h - 54 - top, 6, top, HOLE)
        c.circle(tx, y + h - 48, 10, HOLE)
        c.text(lab, tx + 14, y + 34, 13, DIM)


def _emission(c, x, y, w, h, f, start, col, label, out=True):
    """金属の板に光が当たって電子が出る"""
    c.rect(x + w - 60, y + 14, 16, h - 28, CATHODE)
    c.text(label, x + w - 52, y + h - 0, 12, DIM, al="C")
    for k in range(3):
        t = (f - start + k * 24) % 72
        yy = y + 34 + k * (h - 70) / 2
        if t < 36:
            x1 = x + 20 + (w - 80) * t / 36
            c.polyline([(xx, yy + 5 * math.sin((xx - x) * 0.3)) for xx in
                        [max(x + 14, x1 - 42) + j * 2.1 for j in range(21)] if xx <= x1], col, 1, 2.2)
        elif out:
            s = (t - 36) / 36
            c.circle(x + w - 62 - s * 110, yy - 22 * s - 6, 5.5, ELEC, 1 - s * 0.6)


@scene("hist_eras", "光を測りはじめる", 600, [0, 150, 300, 450])
def eras(c, f, p):
    header(c, "光を測りはじめる", "1800 年〜1905 年")
    w, h, x0, gap = 290, 490, 40, 13
    for k, m in enumerate(history().eras["hist_eras"]):
        a, on, x, y = p(k, 5, 20), p.pg == k, x0 + k * (w + gap), 100
        if a <= 0:
            continue
        c.rect(x, y, w, h, PANEL, 0.95 * a)
        c.rect(x, y, w, 5, GOLD if on else FRAME, a)
        c.frame(x, y, w, h, GOLD if on else FRAME, a * (0.9 if on else 0.6), 1.5)
        c.text(m.year if k != 2 else "1889〜93", x + 18, y + 48, 32, GOLD if on else DIM, a, True)
        c.text(m.what, x + 18, y + 82, 17, FG, a, True)
        lines = _wrap(c, m.meaning, 15, w - 36)
        for j, s in enumerate(lines):
            c.text(s, x + 18, y + 110 + j * 22, 15, DIM, a)
        px, py, pw, ph = x + 14, y + 180, w - 28, 270
        c.rect(px, py, pw, ph, SCOPE_BG, a)
        if k == 0:
            _thermometer(c, px, py + 20, pw, ph - 40, f)
        elif k == 1:
            _emission(c, px, py + 30, pw, ph - 60, f, 150, PHOTON, "金属")
            c.text("紫外の光", px + 14, py + 26, 14, PHOTON, a)
        elif k == 2:
            _emission(c, px, py + 30, pw, ph - 60, f, 300, FIELD, "アルカリ金属")
            c.text("可視の光", px + 14, py + 26, 14, FIELD, a)
        else:
            t = (f - 450) % 75
            cx, cy = px + pw * 0.62, py + ph / 2
            c.rect(cx, py + 50, 16, ph - 100, CATHODE)
            if t < 35:
                photon(c, px + 20 + (cx - px - 20) * t / 35, cy, 1, 0)
            else:
                s = (t - 35) / 40
                c.circle(cx - 6 - 100 * s, cy - 60 * s, 6, ELEC, 1 - 0.5 * s)
            c.text("光子 1 個", px + 14, py + 26, 14, PHOTON, a)
            c.text("電子 1 個", px + 100, py + 26, 14, ELEC, a)
        c.text("イメージ図", x + w - 16, y + h - 14, 12, DIM, a, al="R")


def _wrap(c, s, px, w):
    """幅 w に入るように折り返す"""
    out = [""]
    for ch in s:
        if c.text_width(out[-1] + ch, px, False) > w and ch not in "。、)」":
            out.append("")
        out[-1] += ch
    return out


# ------------------------------------------------ 検出器ごとの時代 (素材を埋め込む)
FX, FY, FW, FH = 30, 90, 770, 515           # 図の場所
MX, MW = 820, 430                          # できごとの札


@scene("hist_vacuum", "真空管の時代", 600, [0, 150, 300, 450])
def vacuum(c, f, p):
    header(c, "真空の中で電子を増やす", "光電管から光電子増倍管 (PMT) へ")
    _fig(c, f, "pmt", FX, FY, FW, FH, appear(f, 150, 25))
    if p.pg == 0 or f < 175:
        _phototube(c, f, 1 - appear(f, 150, 25))
    _moments(c, f, "hist_vacuum", MX, MW)
    a = p(3, 10, 20)
    for k, (s, col) in enumerate([("できたこと: 光子 1 個を数える", FIELD), ("課題: 高い電圧・真空の管・磁場・量子効率", HOLE)]):
        c.text(s, MX + 20, 512 + k * 34, 18, col, a, True)


def _phototube(c, f, a):
    """光電管: 光電面から出た電子が、増えずに陽極へ届く"""
    if a <= 0:
        return
    x, y, w, h = 150, 190, 520, 270
    c.rect(x, y, w, h, GLASS, 0.08 * a)
    c.frame(x, y, w, h, GLASS, 0.9 * a, 2.5)
    c.rect(x + 60, y + 50, 14, h - 100, CATHODE, a)
    c.rect(x + w - 90, y + 80, 10, h - 160, GOLD, a)
    c.text("光電面", x + 67, y + h - 22, 15, CATHODE, a, al="C")
    c.text("陽極", x + w - 85, y + h - 52, 15, GOLD, a, al="C")
    c.text("真空", x + w / 2, y + 32, 15, DIM, a, al="C")
    for k in range(4):
        t = (f + k * 18) % 72
        yy = y + 90 + hash01(5, k) * (h - 180)
        if t < 24:
            photon(c, x - 90 + (150) * t / 24, yy, 1, 0, a)
        else:
            s = (t - 24) / 48
            c.circle(x + 80 + (w - 175) * s, yy + (y + h / 2 - yy) * s * 0.5, 6, ELEC, a)
    c.text("電子は増えない。小さな電流として測る", x + w / 2, y + h + 38, 18, FG, a, al="C")
    c.text("光電管 (模式図)", x, y - 14, 16, DIM, a)


@scene("hist_semi", "半導体の時代", 900, [0, 150, 300, 450, 600, 750])
def semi(c, f, p):
    header(c, "半導体で光を受ける", "フォトダイオード (PD) とアバランシェ・フォトダイオード (APD)")
    if f < 450:
        _fig(c, f, "pd", FX, FY, FW, FH)
    else:
        _fig(c, f - 450, "apd", FX, FY, FW, FH, appear(f, 450, 20))
    _moments(c, f, "hist_semi", MX, MW, h=106)
    c.text("次の課題: ゆらがずに増やす", MX + 20, 598, 18, FIELD, p(5, 10, 20), True)


@scene("hist_hybrid", "HPD の誕生", 750, [0, 150, 300, 450, 600])
def hybrid(c, f, p):
    header(c, "真空管と半導体を組み合わせる", "ハイブリッド光検出器 (HPD)")
    old = p.pg < 3
    _fig(c, f if old else f - 450, "hpd_tube" if old else "hpd", FX, FY, FW, 440, 1 if old else appear(f, 450, 20))
    cap = "図は現在の HPD の模式図 (当時の管の形ではない)" if old else "1 段目の打ち込みで一気に増やし、なだれでさらに増やす"
    c.text(cap, FX + FW / 2, 580, 16, DIM if old else FG, 1, al="C")
    _moments(c, f, "hist_hybrid", MX, MW, h=84)


# ------------------------------------------------ 撮像と赤外
def _pixels(c, x, y, nx, ny, s, col, a=1.0):
    for i in range(nx):
        for j in range(ny):
            c.rect(x + i * s, y + j * s, s - 6, s - 6, SCOPE_BG, a)
            c.frame(x + i * s, y + j * s, s - 6, s - 6, col, 0.8 * a, 1.5)


def _amp(c, x, y, r, a=1.0):
    c.polygon([(x - r, y - r), (x - r, y + r), (x + r, y)], GOLD, a)


def _ccd(c, f, a, em=False):
    """電荷を隣の井戸へ順に送り、右端の 1 か所で読む。em=True は読む前に電荷を増やす"""
    c.text("EMCCD: 読む前に増やす (模式図)" if em else "CCD: 電荷を順に送る (模式図)", 110, 130, 17, FG, a, True)
    n, s, x0, y0 = 8, 68, 90, 300
    for i in range(n):
        gain = em and i >= 4
        c.rect(x0 + i * s, y0, s - 6, 90, SCOPE_BG, a)
        c.frame(x0 + i * s, y0, s - 6, 90, IONIZE if gain else FRAME, a, 1.5)
    if em:
        c.text("増やす段", x0 + 6 * s - 3, y0 + 118, 16, IONIZE, a, True, "C")
    t = f % 150 / 150 * n
    for i, q in enumerate((3, 1, 2)):                          # 電荷のかたまり。位置は井戸ごとに止まりながら進む
        u = t + 2 - i * 2
        pos = math.floor(u) + min((u % 1) * 2, 1) - 0.0
        if not 0 <= pos <= n - 1:
            continue
        k = q * (1 + max(pos - 3, 0) * 1.1 if em else 1)
        for j in range(int(k)):
            c.circle(x0 + pos * s + 14 + (j % 4) * 11, y0 + 78 - (j // 4) * 13, 4.5, ELEC, a)
    _amp(c, x0 + n * s + 30, y0 + 45, 22, a)
    c.text("読み出し", x0 + n * s + 28, y0 + 92, 15, GOLD, a, al="C")
    c.text("ここだけで読む", x0 + n * s + 28, y0 + 112, 13, DIM, a, al="C")


def _cmos(c, f, a):
    """画素ごとにアンプがあり、行ごとに選んで読む"""
    c.text("CMOS: 画素ごとにアンプ (模式図)", 110, 130, 17, FG, a, True)
    nx, ny, s, x0, y0 = 7, 4, 82, 130, 165
    _pixels(c, x0, y0, nx, ny, s, FRAME, a)
    row = f // 25 % ny
    for i in range(nx):
        for j in range(ny):
            for k in range(1 + int(hash01(21, i * 9 + j) * 3)):
                c.circle(x0 + i * s + 16 + k * 13, y0 + j * s + 20, 4.5, ELEC, a)
            _amp(c, x0 + i * s + 54, y0 + j * s + 54, 10, a * (1 if j == row else 0.35))
    c.frame(x0 - 5, y0 + row * s - 5, nx * s + 4, s + 4, GOLD, a, 2)
    c.text("行を選んで読む", x0 + nx * s / 2, y0 + ny * s + 30, 16, GOLD, a, al="C")


def _qis(c, f, a):
    """読み出しの雑音が電子 1 個より小さいと、電子の数ごとに山が分かれる"""
    P = Plot(110, 170, 600, 320, -0.7, 4.7, 0, 1.1)
    P.axes(c, "読み出した信号 (電子の数)", "回数 (模式的)", range(5), [], a)
    s = 0.6 - 0.42 * appear(f, 20, 70)
    w = (0.45, 0.9, 0.9, 0.6, 0.3)
    P.line(c, [(x, sum(h * math.exp(-((x - k) / s) ** 2 / 2) for k, h in enumerate(w)) * min(1, s ** -0.2 * 0.72))
               for x in (i / 60 - 0.7 for i in range(325))], SIM, a, 3)
    c.text("雑音が大きい: 山が重なる" if s > 0.35 else "雑音が小さい: 電子 1 個ずつの山に分かれる", 110, 130, 17, HOLE if s > 0.35 else FIELD, a, True)


@scene("hist_image", "撮像の時代", 600, [0, 150, 300, 450])
def image(c, f, p):
    header(c, "画像をとる", "CCD から CMOS、光子計数へ")
    a = p(p.pg, 0, 20)
    [lambda: _ccd(c, p.lf, a), lambda: _cmos(c, p.lf, a), lambda: _ccd(c, p.lf, a, True), lambda: _qis(c, p.lf, a)][p.pg]()
    _moments(c, f, "hist_image", MX, MW)


@scene("hist_infrared", "赤外の時代", 480, [0, 150, 300])
def infrared(c, f, p):
    header(c, "赤外へ広げる", "波長の範囲と、冷却を減らすこと")
    if p.pg < 2:
        P = Plot(110, 150, 640, 330, math.log10(0.3), math.log10(20), 0, 1)
        P.axes(c, "波長 (μm、対数)", "", {math.log10(v): str(v) for v in (0.5, 1, 2, 5, 10)}, [])
        for y, name, lo, hi, col, pg in ((200, "Si", 0.3, 1.1, SIM, 0), (330, "HgCdTe", 0.3, 0, HOLE, 1)):
            a = p(pg, 5, 20)
            if not hi:                                      # 組成を変えると端が 0.8〜13 μm を動く
                hi = 10 ** (math.log10(0.8) + (math.log10(13) - math.log10(0.8)) * (0.5 - 0.5 * math.cos(p.lf / 45)))
            x0, x1 = P.px(math.log10(lo)), P.px(math.log10(hi))
            c.text(name, x0 + 10, y - 12, 18, col, a, True)
            c.rect(x0, y, x1 - x0, 46, col, 0.5 * a)
            c.line(x1, y - 6, x1, y + 52, col, a, 3)
            c.text("約 1.1 μm まで" if pg == 0 else "端を 0.8〜13 μm で選べる", x1 + 10 if pg == 0 else x0 + 10, y + 30 if pg == 0 else y + 78, 16, FG, a)
        c.text("色の帯: 吸収できる波長 (模式的。短い側の端は省いた)", P.x, P.y + P.h + 72, 13, DIM)
    else:
        a, s, x0, y0 = p(2, 0, 20), 62, 150, 150
        c.text("焦点面アレイ: 検出器の列を読み出し回路に重ねる (模式図)", 110, 130, 17, FG, a, True)
        for k, (dy, col, name) in enumerate(((0, HOLE, "赤外の検出器 (画素)"), (250, SIM, "読み出し回路"))):
            for i in range(6):
                for j in range(3):
                    x, y = x0 + i * s + j * 32, y0 + dy + 20 + j * 34
                    q = [(x, y), (x + s - 6, y), (x + s + 22, y + 28), (x + 26, y + 28)]
                    lit = (f // 12 + i + j * 6) % 18 == 0
                    c.polygon(q, col, a * (0.85 if lit else 0.35))
            c.text(name, x0 + 6 * s + 90, y0 + dy + 75, 17, col, a, True)
        for i in range(6):                                  # 画素ごとのつなぎ
            c.line(x0 + i * s + 90, y0 + 120, x0 + i * s + 90, y0 + 335, GOLD, 0.6 * a, 2)
    _moments(c, f, "hist_infrared", MX, MW)


def _nanowire(c, f, a):
    """SNSPD: 超伝導の細い線に光子が当たり、その場所だけ抵抗ができる"""
    x, y, n, w, gap = 130, 190, 9, 440, 30
    pts = []
    for k in range(n):
        ends = [(x, y + k * gap), (x + w, y + k * gap)]
        pts += ends if k % 2 == 0 else ends[::-1]
    c.polyline(pts, LANE_COLORS[5], a, 5)
    t, i = f % 75, (f // 75) % 4
    hx, k = x + 80 + hash01(9, i) * (w - 160), 2 + int(hash01(11, i) * 5)
    hy = y + k * gap
    if t < 25:
        s = t / 25
        photon(c, hx + 90 * (1 - s), hy - 170 * (1 - s), -0.47, 0.88, a)
    elif t < 55:
        s = 1 - (t - 25) / 30
        c.circle(hx, hy, 24 * s + 4, HOLE, 0.3 * a)
        c.line(hx - 10 * s - 3, hy, hx + 10 * s + 3, hy, HOLE, a, 6)
        c.text("ここだけ超伝導がこわれ、パルスが出る", x + w / 2, y + n * gap + 30, 17, HOLE, a, al="C")
    c.text("SNSPD: 超伝導の細い線 (イメージ図)", x, y - 26, 17, FG, a, True)


def _tes(c, f, a):
    """TES: 抵抗が急に変わる温度に置いた膜。光子の数だけ温度が上がる"""
    P = Plot(110, 170, 560, 300, 0, 300, 0, 4.4)
    P.axes(c, "時間 (模式的)", "信号の大きさ (模式的)", [], {1: "1 個", 2: "2 個", 3: "3 個"}, a)
    pts, counts = [], (1, 3, 2)
    for i in range(301):
        v = sum(n * (1 - math.exp(-(i - t0) / 2)) * math.exp(-(i - t0) / 22) * 1.38 for n, t0 in zip(counts, (20, 115, 210)) if i > t0)
        pts.append((i, v))
    P.line(c, pts, LANE_COLORS[4], a, 3, ((f % 150) + 1) / 110)
    c.text("TES: 光子の数だけ信号が大きくなる (イメージ図)", 110, 130, 17, FG, a, True)


@scene("hist_count", "光子を 1 個ずつ数える", 600, [0, 150, 300, 450])
def count(c, f, p):
    header(c, "光子を 1 個ずつ数える", "ガイガーモードの半導体と、超伝導")
    if p.pg < 2:
        _fig(c, f, "mppc", FX, FY, FW, 440)
        c.text("図は MPPC の模式図。1 つの画素が SPAD 1 個にあたる", FX + FW / 2, 560, 16, DIM, al="C")
    elif p.pg == 2:
        _nanowire(c, f - 300, p(2, 0, 20))
    else:
        _tes(c, f - 450, p(3, 0, 20))
    _moments(c, f, "hist_count", MX, MW)


# ------------------------------------------------ 年表
TX0, TX1, TY0, TY1 = 262, 1010, 118, 588    # 年表の枠
Y_FIRST, Y_BREAK, Y_LAST, FRAC = 1880, 1950, 2025, 0.25
SWEEP = 1140                                # 1880 年から今までを動くフレーム数


def _tx(year):
    if year <= Y_BREAK:
        k = (year - Y_FIRST) / (Y_BREAK - Y_FIRST) * FRAC
    else:
        k = FRAC + (year - Y_BREAK) / (Y_LAST - Y_BREAK) * (1 - FRAC)
    return TX0 + (TX1 - TX0) * k


def _year_at(k):
    if k <= FRAC:
        return Y_FIRST + k / FRAC * (Y_BREAK - Y_FIRST)
    return Y_BREAK + (k - FRAC) / (1 - FRAC) * (Y_LAST - Y_BREAK)


def frame_of(year):
    """年表の縦の線が year に来るフレーム"""
    return (_tx(year) - TX0) / (TX1 - TX0) * SWEEP


@scene("hist_timeline", "年表", SWEEP + 120, [0, 285, 513, 855, 1050])
def timeline(c, f, p):
    header(c, "8 つの指標の移り変わり", "いつ・どの検出器で・どこまで")
    lanes = history().lanes
    lh = (TY1 - TY0) / len(lanes)
    cur = _year_at(min(f / SWEEP, 1))
    for i in range(0, len(lanes), 2):
        c.rect(20, TY0 + i * lh, WIDTH - 40, lh, PANEL, 0.7)
    for yr in (1880, 1900, 1920, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020):
        c.line(_tx(yr), TY0, _tx(yr), TY1, GRID, 0.5)
        c.text(str(yr), _tx(yr), TY1 + 17, 12, DIM, al="C")
    c.dashed(_tx(1950), TY0, _tx(1950), TY1, FRAME, 1, 1.5)
    ratio = (1 - FRAC) / (Y_LAST - Y_BREAK) / (FRAC / (Y_BREAK - Y_FIRST))
    c.text(f"1950 年から目盛りを {ratio:.1f} 倍に広げている", TX0, TY0 - 12, 12, DIM)
    c.text("その時点の到達点", 1026, TY0 - 12, 14, GOLD, 1, True)
    newest = None
    for i, (name, ideal, evs) in enumerate(lanes):
        y, col = TY0 + (i + 0.5) * lh, LANE_COLORS[i % 8]
        c.text(name, 34, y + 6, 17, col, 1, True)
        c.line(TX0, y, _tx(cur), y, col, 0.35, 2)
        status, since = "—", 999
        for e in evs:
            age = f - frame_of(e.year)
            if age < 0:
                continue
            a, x = appear(age, 0, 12), _tx(e.year)
            c.circle(x, y, 4.5 + 5 * math.exp(-age / 6), col)
            n = len(e.label)
            for k, s in enumerate(e.label):
                yy = y - 9 - (n - 1 - k) * 11.5 if e.side > 0 else y + 16 + k * 11.5
                c.text(s, min(x, 1016 - c.text_width(s, 11, False) / 2), yy, 11, FG, a, al="C")
            if e.status:
                status, since = e.status, age
            if newest is None or e.year >= newest.year:
                newest = e
        c.text(status, 1026, y + 1, 16 + 3 * math.exp(-since / 8), GOLD if since < 25 else FG, 1, True)
        c.text(f"理想: {ideal}", 1026, y + 20, 11, FIELD)
    if f < SWEEP:
        x = _tx(cur)
        c.line(x, TY0 - 4, x, TY1, GOLD, 1, 2)
        lab = str(int(cur))
        bw = 58
        c.rect(x - bw / 2, TY0 - 36, bw, 26, BG)
        c.text(lab, x, TY0 - 15, 22, GOLD, 1, True, "C")
        if newest:
            c.text(f"出典 {newest.source.replace(';', '、')}", WIDTH - 30, 613, 12, DIM, al="R")
    else:
        c.text("文献の一覧: script/history_table.md", WIDTH - 30, 613, 12, DIM, al="R")


# ------------------------------------------------ 検出効率・到達点・三つの道
KIND_COL = {"SPAD": LANE_COLORS[1], "SNSPD": LANE_COLORS[5], "TES": LANE_COLORS[4]}
LABEL_AT = {2008: (-12, 34, "R"), 2013: (0, 30, "L"), 2020: (-4, 44, "C"), 1996: (12, 24, "L"), 2001: (14, 5, "L")}


@scene("hist_eff", "検出効率の移り変わり", 420, [0, 160, 300])
def eff(c, f, p):
    header(c, "単一光子の検出効率", "各報告の値 (波長と冷却の温度は報告ごとにちがう)")
    data = history().eff
    P = Plot(90, 120, 740, 420, 1993, 2024, 0, 105)
    P.axes(c, "報告された年", "検出効率 (%)", {y: str(y) for y in range(1995, 2025, 5)}, range(0, 101, 20))
    c.dashed(P.x, P.py(100), P.x + P.w, P.py(100), FIELD, 1, 2)
    c.text("理想 100%", P.x + 10, P.py(100) + 20, 15, FIELD, 1, True)
    cur = 1993 + 31 * min(f / 250, 1)
    seen = [e for e in data if e[0] <= cur]
    best, pts = 0, []
    for yr, v, _, _ in seen:
        if v > best:
            pts += [(yr, best), (yr, v)] if best else [(yr, v)]
            best = v
    if pts:
        P.line(c, [*pts, (cur, best)], GOLD, 1, 3)
    P.points(c, [(yr, v) for yr, v, _, _ in seen], FG, 1, 6)
    for yr, v, kind, lab in seen:
        dx, dy, al = LABEL_AT.get(int(yr), (12, 22, "L"))
        P.points(c, [(yr, v)], KIND_COL.get(kind, ELEC), 1, 6)
        c.text(lab, P.px(yr) + dx, P.py(v) + dy, 15, KIND_COL.get(kind, ELEC), appear(cur - yr, 0, 1), al=al)
    c.text("その時点の最高値", 880, 190, 20, GOLD, 1, True)
    c.text(f"{best:.0f}%" if best else "—", 880, 280, 76, FG, 1, True)
    c.text(f"理想まで {100 - best:.0f}%", 880, 325, 22, FIELD, 1 if best else 0)
    a = p(2, 10, 20)
    for k, s in enumerate(["TES も SNSPD も", "極低温に冷やして使う"]):
        c.text(s, 880, 420 + k * 32, 20, HOLE, a, True)


@scene("hist_now", "現在の到達点", 330, [0, 180])
def now(c, f, p):
    header(c, "現在の到達点", "1 台ですべてを満たす検出器はまだない")
    cols, rows = (60, 400, 690, 900), history().now
    for x, s in zip(cols, ("指標", "最高の報告値", "検出器", "引き換えになるもの")):
        c.text(s, x + 14, 110, 16, DIM)
    h = 480 / len(rows)
    for k, r in enumerate(rows):
        a, y, b = appear(f, 8 + k * 20, 15), 122 + k * h, p(1, 0, 20)
        c.rect(60, y, 1160, h - 6, PANEL, 0.9 * a)
        c.text(r[0], cols[0] + 14, y + h / 2 + 3, 19, FG, a)
        c.text(r[1], cols[1] + 14, y + h / 2 + 4, 23, GOLD, a, True)
        c.text(r[2], cols[2] + 14, y + h / 2 + 3, 19, FG, a)
        c.text(r[3], cols[3] + 14, y + h / 2 + 3, 19, HOLE, a, b > 0.5)
        c.text(r[4], 1206, y + h - 14, 11, DIM, a, al="R")


@scene("hist_paths", "三つの道", 540, [0, 180, 360])
def paths(c, f, p):
    header(c, "理想へ近づく三つの道", "どの検出器も、このどれかで光子 1 個に近づいた")
    for k, (name, flow, aim, left) in enumerate(history().paths):
        a, on, y, col = p(k, 0, 20), p.pg == k, 92 + k * 172, [GOLD, FIELD, LANE_COLORS[5]][k]
        if a <= 0:
            continue
        c.rect(50, y, 1180, 160, PANEL, 0.95 * a)
        c.rect(50, y, 6, 160, col, a)
        c.frame(50, y, 1180, 160, col if on else FRAME, a * (0.9 if on else 0.5), 1.6)
        c.text(f"{k + 1}. {name}", 78, y + 40, 25, col, a, True)
        c.text(aim, 78, y + 142, 16, FG, a)
        c.text(f"残る課題: {left}", 1206, y + 142, 16, HOLE, a, al="R")
        x = 78
        for j, s in enumerate(flow):
            b = p(k, 25 + j * 16, 15)
            w = c.text_width(s, 20, True) + 44
            hot = s == "HPD" and p.pg == 2
            c.rect(x, y + 62, w, 46, HPD_COL if hot else col, (0.35 if hot else 0.16) * b)
            c.frame(x, y + 62, w, 46, HPD_COL if hot else col, 0.9 * b, 2 if hot else 1.4)
            c.text(s, x + w / 2, y + 92, 20, FG, b, True, "C")
            if j + 1 < len(flow):
                c.text("→", x + w + 18, y + 92, 20, DIM, p(k, 33 + j * 16, 15), al="C")
            x += w + 36
