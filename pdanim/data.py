"""script/ の表とデータを読む。コードに数値を書き写さず、ここから描く。

- detectors_table.md   比較表・選び方・容量
- history_table.md     歴史の年表・検出効率・現在の到達点・文献
- hpd_data/*.csv       HPD の計算と論文の値 (先頭の # 行は説明)
"""

import csv
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .script import ScriptError, strip_comments

SCRIPT_DIR = Path(__file__).resolve().parent.parent / "script"
DET_KEYS = ["PD", "APD", "PMT", "MPPC", "HPD"]


def read(name):
    path = SCRIPT_DIR / name
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        raise ScriptError(f"{path} を読めません: {e.strerror}") from e


# ------------------------------------------------ Markdown の表
def md_tables(name):
    """{見出し: [(行番号, [マス…]), …]}。1 行目 (列の名前) も含む"""
    out, sec = {}, None
    for n, line in enumerate(strip_comments(read(name)).splitlines(), 1):
        line = line.strip()
        if line.startswith("## "):
            sec = line[3:].strip()
        elif line.startswith("|") and sec:
            cells = [s.strip() for s in line.strip("|").split("|")]
            if not all(set(s) <= set("-:") and s for s in cells):
                out.setdefault(sec, []).append((n, cells))
    return out


def _rows(name, tables, sec, cols):
    rows = tables.get(sec)
    if not rows or len(rows) < 2:
        raise ScriptError(f"{name}: 「## {sec}」の表がありません")
    for n, r in rows:
        if len(r) != cols:
            raise ScriptError(f"{name} {n} 行目: 列が {len(r)} 個あります ({cols} 個にしてください)")
    return rows[1:]


def _num(name, n, s):
    try:
        return float(s)
    except ValueError:
        raise ScriptError(f"{name} {n} 行目: 「{s}」は数にしてください") from None


def _lines(s):
    return [p.strip() for p in s.split("<br>") if p.strip()]


@dataclass
class Row:
    """比較表の 1 行。cells = [(評価の記号, [値の行])]"""
    name: str
    ideal: str
    cells: list
    sources: str


@dataclass
class Cap:
    det: int
    model: str
    area_label: str
    area_mm2: float
    cap_pf: float
    condition: str


@lru_cache(None)
def detectors():
    """(比較表, 選び方 [(名前, 行)], 容量)"""
    name = "detectors_table.md"
    t = md_tables(name)
    rows = []
    for n, r in _rows(name, t, "比較表", len(DET_KEYS) + 3):
        for s in r[2:-1]:
            if s[:1] not in "◎○△×—" or not s:
                raise ScriptError(f"{name} {n} 行目: 「{s}」の先頭に評価の記号 (◎ ○ △ × —) がありません")
        rows.append(Row(r[0], r[1], [(s[0], _lines(s[1:])) for s in r[2:-1]], r[-1]))
    uses = [(r[1], _lines(r[2])) for _, r in _rows(name, t, "選び方", 3)]
    if len(uses) != len(DET_KEYS):
        raise ScriptError(f"{name}: 「## 選び方」には検出器 {len(DET_KEYS)} 行が必要です")
    caps = [Cap(DET_KEYS.index(r[0]), r[1], r[2], _num(name, n, r[3]), _num(name, n, r[4]), r[5])
            for n, r in _rows(name, t, "容量", 7)]
    return rows, uses, caps


@dataclass
class Event:
    year: float
    label: list      # 年表に出す 1〜2 行
    status: str      # 右の「その時点の到達点」。空なら変わらない
    side: int        # +1 = 線の上、-1 = 下
    source: str


@dataclass
class Moment:
    """時代の場面に出す、1 つのできごと"""
    page: int        # 0 から
    year: str
    what: str
    meaning: str


@dataclass
class History:
    eras: dict       # {シーン名: [Moment]}
    lanes: list      # [(指標, 理想, [Event])]
    eff: list        # [(年, %, 検出器, ラベル)]
    now: list        # [[指標, 値, 検出器, 引き換え, 出典]]
    paths: list      # [(道, [検出器], ねらい, 課題)]
    ideal: list      # [[指標, 理想, 意味]]


@lru_cache(None)
def history():
    name = "history_table.md"
    t = md_tables(name)
    refs = {r[0] for _, r in _rows(name, t, "文献", 2)}

    def src(n, s):
        for k in s.split(";"):
            if k.strip() not in refs:
                raise ScriptError(f"{name} {n} 行目: 出典「{k.strip()}」が「## 文献」の表にありません")
        return s

    eras, lanes = {}, []
    for n, r in _rows(name, t, "時代", 6):
        src(n, r[5])
        eras.setdefault(r[0], []).append(Moment(int(_num(name, n, r[1])) - 1, r[2], r[3], r[4]))
    for n, r in _rows(name, t, "年表", 7):
        if r[0]:
            lanes.append((r[0], r[1], []))
        if r[5] not in ("上", "下"):
            raise ScriptError(f"{name} {n} 行目: 位置は 上 か 下 にしてください")
        lanes[-1][2].append(Event(_num(name, n, r[2]), _lines(r[3]), "" if r[4] == "—" else r[4],
                                  1 if r[5] == "上" else -1, src(n, r[6])))
    eff = [(_num(name, n, r[0]), _num(name, n, r[1]), r[2], r[3]) for n, r in _rows(name, t, "検出効率", 5) if src(n, r[4])]
    now = [r for n, r in _rows(name, t, "現在の到達点", 5) if src(n, r[4])]
    paths = [(r[0], [s.strip() for s in r[1].split(">")], r[2], r[3]) for _, r in _rows(name, t, "三つの道", 4)]
    ideal = [r for _, r in _rows(name, t, "理想", 3)]
    return History(eras, lanes, eff, now, paths, ideal)


# ------------------------------------------------ HPD の CSV
class Table:
    def __init__(self, name):
        text = read(f"hpd_data/{name}.csv")
        self.notes = [s[1:].strip() for s in text.splitlines() if s.startswith("#")]
        rows = list(csv.reader(s for s in text.splitlines() if s.strip() and not s.startswith("#")))
        self.cols, self.rows = [s.strip() for s in rows[0]], rows[1:]
        for r in self.rows:
            if len(r) != len(self.cols):
                raise ScriptError(f"{name}.csv: 列の数が見出しと合わない行があります: {','.join(r)}")

    def text(self, col):
        if col not in self.cols:
            raise ScriptError(f"HPD のデータに列 {col} がありません (あるのは {', '.join(self.cols)})")
        i = self.cols.index(col)
        return [r[i].strip() for r in self.rows]

    def num(self, col):
        def conv(s):
            try:
                return float(s)
            except ValueError:
                return math.nan
        return [conv(s) for s in self.text(col)]

    def xy(self, x, y):
        return [(a, b) for a, b in zip(self.num(x), self.num(y)) if math.isfinite(a) and math.isfinite(b)]

    def series(self, key, v, x, y):
        """列 key が v の行の (x, y)"""
        return [(a, b) for k, a, b in zip(self.num(key), self.num(x), self.num(y)) if abs(k - v) < 1e-6]

    def note_num(self, before, after):
        """説明の行の「before 数 after」の数"""
        import re
        for s in self.notes:
            if m := re.search(re.escape(before) + r"\s*([\d.]+)" + re.escape(after), s):
                return float(m[1])
        raise ScriptError(f"データの説明の行に「{before}…{after}」がありません")


@lru_cache(None)
def hpd(name):
    return Table(name)


@lru_cache(None)
def hpd_values(part):
    """第 part 部の台本の {名前} の値"""
    t = hpd(f"hpd{part}_values")
    return dict(zip(t.text("name"), t.text("value")))


def hpd_num(part, name):
    return float(hpd_values(part)[name].replace(",", ""))


def count_text(n):
    """30000 → 「3 万」"""
    n = int(n)
    return f"{n // 10000} 万" if n >= 10000 and n % 10000 == 0 else str(n)
