"""素材の土台。"""

from ..theme import DIM


class Figure:
    """1 つの素材。描く内容は draw(c, f) に書く (座標は 1280×720 のレイアウト)。

    loop=True は 1 周 length フレームのくり返し (素材)、False は比較動画の台本に合わせた進み方。
    """

    key = ""            # ファイル名
    name = ""
    what = ""           # 説明文 (1 行)
    source = ""
    view = (0, 0, 0, 0)  # 切り出す範囲: 左, 上, 幅, 高さ (下の 24 px は出典の行)
    length = 0          # 1 周のフレーム数
    still = 0           # PNG にするフレーム

    def __init__(self, loop=True):
        self.loop = loop
        self.period = self.length if loop else None

    def draw(self, c, f):
        raise NotImplementedError

    def draw_loop(self, c, k):
        # 出来事を 3 周ぶん並べた真ん中の周を使うので、終わりと始まりがつながる
        self.draw(c, self.length + k % self.length)

    def place(self, c, k, x, y, scale=1.0):
        """動画の中に、左上 (x, y)・scale 倍で埋め込む (出典の行は入れない)"""
        vx, vy, w, h = self.view
        with c.place(x, y, scale, (vx, vy), (w, h - 24)):
            self.draw_loop(c, k)

    def export(self, c, k):
        """素材として書き出す 1 フレーム (出典つき)"""
        c.clear()
        self.draw_loop(c, k)
        c.text(self.source, self.view[0] + 14, self.view[1] + self.view[3] - 10, 11, DIM)


def repeat3(one, length):
    """[(フレーム, …), …] を 3 周ぶん並べる"""
    return [(e[0] + k * length, *e[1:]) for k in range(3) for e in one]
