"""シーンと動画の一覧。シーンは絵だけを描き、字幕・出典・ページ番号は台本から重ねる。"""

from dataclasses import dataclass
from functools import lru_cache

from . import data, script, widgets
from .script import ScriptError

FADE = 12          # シーンの最初と最後の暗転
SCENES = {}


@dataclass
class Scene:
    name: str
    title: str
    frames: int
    draw: object               # draw(c, f) か、pages があれば draw(c, f, p) (p は widgets.Pager)
    pages: list | None = None  # 絵が切り替わるフレーム。台本のページの始まりと同じでないといけない
    part: int = 0              # HPD の第何部か (台本の {名前} の値)

    def paint(self, c, f):
        c.clear()
        if self.pages:
            self.draw(c, f, widgets.Pager(f, self.pages))
        else:
            self.draw(c, f)

    def values(self):
        return data.hpd_values(self.part) if self.part else {}


def scene(name, title, frames, pages=None, part=0):
    """関数をシーンとして登録する"""
    def deco(fn):
        SCENES[name] = Scene(name, title, frames, fn, pages, part)
        return fn
    return deco


@dataclass
class Video:
    key: str
    title: str
    scenes: list

    @property
    def total_frames(self):
        return sum(SCENES[s].frames for s in self.scenes)

    @lru_cache(None)
    def pages(self):
        """台本を読み、シーンと合うか確かめる"""
        name = f"{self.key}.md"
        try:
            pages = script.parse(data.read(name))
            script.check(pages, [(s, SCENES[s].frames) for s in self.scenes])
            for s in self.scenes:
                want, got = SCENES[s].pages, [p.start for p in pages if p.scene == s]
                if want and want != got:
                    raise ScriptError(f"シーン {s} の絵は {want} で切り替わりますが、台本のページの始まりは {got} です")
            for p in pages:
                for line in p.lines:
                    try:
                        script.fill(line, SCENES[p.scene].values())
                    except ScriptError as e:
                        raise ScriptError(f"{p.line_no} 行目: {e}") from None
        except ScriptError as e:
            raise ScriptError(f"script/{name}: {e}") from None
        return pages

    def __hash__(self):
        return hash(self.key)

    def page_at(self, name, f):
        return next(p for p in self.pages() if p.scene == name and p.start <= f < p.end)

    def paint(self, c, name, f):
        """シーン name のフレーム f (字幕つき)"""
        s, p = SCENES[name], self.page_at(name, f)
        s.paint(c, f)
        a = min((f - p.start) / 10, (p.end - f) / 8, 1.0)
        widgets.caption(c, p.text(s.values()), a, p.source, p.number, len(self.pages()))
        c.fade(min(f, s.frames - 1 - f) / FADE)
