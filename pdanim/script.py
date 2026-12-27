"""台本 (script/<動画>.md) を読む。

書式 (1 ページ = 1 つの ## 見出し):

    ## シーン名 開始-終了 見出し     ← フレーム範囲はシーンの中。0 から隙間なく並べ、最後は end
    字幕 (1〜2 行)                  ← {名前} は値に置き換わる
    出典: …                         ← 省略可
    <!-- メモ -->                   ← 動画には出ない

ページ番号はファイルの順に自動で振る。
"""

import re
from dataclasses import dataclass, field

MAX_LINES = 2


class ScriptError(Exception):
    """台本・表・データの誤り。利用者に見せる日本語の文を持つ"""


@dataclass
class Page:
    number: int
    scene: str
    start: int
    end: int | None      # None = end (シーンの終わり)。check のあとは必ず数
    title: str
    line_no: int
    lines: list = field(default_factory=list)
    source: str = ""

    def text(self, values):
        """値を入れた字幕"""
        return [fill(s, values) for s in self.lines]


def _err(n, msg):
    return ScriptError(f"{n} 行目: {msg}" if n else msg)


def strip_comments(text):
    """<!-- --> を消す。行番号は変えない"""
    if text.count("<!--") != text.count("-->"):
        raise _err(0, "<!-- と --> の数が合いません")
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)


def _range(s, n):
    m = re.fullmatch(r"(\d+)-(\d+|end)", s)
    if not m:
        raise _err(n, f"フレーム範囲は 0-120 や 120-end の形で書いてください: {s}")
    start, end = int(m[1]), None if m[2] == "end" else int(m[2])
    if end is not None and end <= start:
        raise _err(n, f"終了フレーム {end} が開始フレーム {start} 以下です")
    return start, end


def parse(text):
    pages = []
    for n, line in enumerate(strip_comments(text).splitlines(), 1):
        line = line.strip()
        if not line or re.match(r"# ", line):
            continue
        if line.startswith("## "):
            parts = line[3:].split(None, 2)
            if len(parts) < 2:
                raise _err(n, "## の後に「シーン名 開始-終了 見出し」を書いてください")
            pages.append(Page(len(pages) + 1, parts[0], *_range(parts[1], n), parts[2] if len(parts) > 2 else "", n))
        elif line.startswith("#"):
            raise _err(n, "ページは ## で始めてください (### は使えません)")
        elif not pages:
            raise _err(n, "最初の ## 見出しより前に字幕があります")
        elif m := re.match(r"出典[::]\s*(.*)", line):
            if pages[-1].source:
                raise _err(n, "1 ページに 出典: は 1 行までです")
            pages[-1].source = m[1]
        elif len(pages[-1].lines) >= MAX_LINES:
            raise _err(n, f"字幕は 1 ページ {MAX_LINES} 行までです。ページを分けてください")
        else:
            pages[-1].lines.append(line)
    if not pages:
        raise _err(0, "ページがありません (## の見出しが 1 つもありません)")
    return pages


def check(pages, scenes):
    """シーンの一覧 [(名前, フレーム数)] と合うか確かめ、end をフレーム数に直す"""
    frames, order = dict(scenes), [s for s, _ in scenes]
    for p in pages:
        if p.scene not in frames:
            raise _err(p.line_no, f"この動画に {p.scene} というシーンはありません (使えるのは {', '.join(order)})")
    seen = list(dict.fromkeys(p.scene for p in pages))
    if seen != order or any(a.scene != b.scene and order.index(a.scene) > order.index(b.scene) for a, b in zip(pages, pages[1:])):
        lack = [s for s in order if s not in seen]
        raise _err(0, f"シーンのページがありません: {', '.join(lack)}" if lack else f"シーンは再生順に書いてください: {', '.join(order)}")
    for s, n in scenes:
        want = 0
        ps = [p for p in pages if p.scene == s]
        for p in ps:
            if p.start != want:
                raise _err(p.line_no, f"このページは {want} から始めてください (前のページの終わり)。今は {p.start}")
            if p.end is None and p is not ps[-1]:
                raise _err(p.line_no, f"シーン {s} の end は最後のページだけに書いてください")
            if p.end is None:
                p.end = n
            elif p.end >= n:
                raise _err(p.line_no, f"終了フレーム {p.end} がシーン {s} の長さ {n} 以上です。最後のページは end と書いてください")
            elif p is ps[-1]:
                raise _err(p.line_no, f"シーン {s} の最後のページは end で閉じてください")
            want = p.end


def placeholders(s):
    return re.findall(r"\{\s*([^{}]+?)\s*\}", s)


def fill(s, values):
    def sub(m):
        if m[1] not in values:
            raise ScriptError(f"{{{m[1]}}} という値はありません (使えるのは {', '.join(values) or 'なし'})")
        return values[m[1]]
    return re.sub(r"\{\s*([^{}]+?)\s*\}", sub, s)
