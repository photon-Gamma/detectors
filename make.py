#!/usr/bin/env python3
"""光検出器の動画と素材を作る。

    python make.py                     動画・素材・ページの画像をすべて作る
    python make.py video [名前 …]      動画だけ  (history detectors hpd1 hpd2 hpd3。hpd は 3 部まとめて)
    python make.py assets [名前 …]     素材だけ  (GIF・MP4・PNG。pd apd pmt mppc hpd …)
    python make.py pages [名前 …]      ページごとの画像と、説明文の Markdown
    python make.py page history 5 12   そのページを字幕つきの PNG で確認する (out/check/)
    python make.py check [名前 …]      台本・表・データの書き方を確かめ、台本の {名前} の値を表示する
    python make.py geant4-copy         Geant4 の結果を geant4_results/ にコピーする (--from で場所を指定)
    python make.py hpd-data            geant4_results/ から script/hpd_data/ を作り直す

動画を作るときは geant4/ を読まず、コピーもしない。コピーは geant4-copy を実行したときだけ。
"""

import argparse
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEMES = ("dark", "light")
ASSET_SCALE, PAGE_SCALE = 1.0, 1.5


# ------------------------------------------------ 1 つぶんの仕事 (別のプロセスで動く)
def _scene_job(video, scene, dst):
    from pdanim import encode
    from pdanim.canvas import Canvas
    from pdanim.scenes import SCENES, VIDEOS
    v, c = VIDEOS[video], Canvas()
    v.pages()

    def frames():
        for f in range(SCENES[scene].frames):
            v.paint(c, scene, f)
            yield c.rgb()
    encode.encode(frames(), c.w, c.h, dst)
    return f"{video}: {scene}"


def _asset_job(key, theme, out):
    from pdanim import encode
    from pdanim.canvas import Canvas
    from pdanim.figures import FIGURES
    fig, d = FIGURES[key](), Path(out) / theme
    c = Canvas(fig.view, ASSET_SCALE, theme)

    def frames():
        for k in range(fig.length):
            fig.export(c, k)
            yield c.rgb()
    with tempfile.TemporaryDirectory() as t:
        raw = Path(t) / "raw.mp4"                    # GIF の色がにごらないよう、劣化のない動画から作る
        encode.encode(frames(), c.w, c.h, raw, encode.LOSSLESS)
        encode.gif(raw, d / f"{key}.gif")
        mp4 = Path(t) / "v.mp4"
        encode.ffmpeg("-i", raw, *encode.HIGH, mp4)
        encode.move(mp4, d / f"{key}.mp4")
    big = Canvas(fig.view, 2, theme)
    fig.export(big, fig.still)
    encode.png(big, d / f"{key}.png")
    return f"素材: {key} ({theme})"


def page_name(p):
    return f"{p.number:02d}_{p.scene}.png"


def _pages_job(video, scene, theme, out):
    """ページの最後 (全部の要素が出たところ) を、字幕なしの画像にする。下の行に出典を入れる"""
    from pdanim import encode
    from pdanim.canvas import Canvas
    from pdanim.scenes import SCENES, VIDEOS
    from pdanim.theme import DIM, WIDTH
    c = Canvas((0, 0, WIDTH, 640), PAGE_SCALE, theme)
    for p in VIDEOS[video].pages():
        if p.scene == scene:
            SCENES[scene].paint(c, p.end - 1)
            if p.source:
                c.text(f"出典: {p.source}", WIDTH - 20, 632, 12, DIM, al="R")
            encode.png(c, Path(out) / video / theme / page_name(p))
    return f"ページ: {video} {scene} ({theme})"


def run(jobs, workers):
    """jobs = [(関数, 引数…)] を並べて動かし、進みぐあいを表示する"""
    t0 = time.time()
    with mp.get_context("spawn").Pool(min(workers, len(jobs))) as pool:
        left = [pool.apply_async(fn, args) for fn, *args in jobs]
        for k, r in enumerate(left, 1):
            print(f"[{k}/{len(left)}] {r.get()}  ({time.time() - t0:.0f} 秒)", flush=True)


# ------------------------------------------------ コマンド
def pick(names, known, what):
    names = [n for x in names for n in ([k for k in known if k.startswith("hpd")] if what == "動画" and x == "hpd" else [x])]
    bad = [n for n in names if n not in known]
    if bad:
        sys.exit(f"{what}の名前が違います: {', '.join(bad)} (使えるのは {', '.join(known)})")
    return list(dict.fromkeys(names)) or list(known)


def cmd_video(names, out, workers):
    from pdanim import encode
    from pdanim.scenes import SCENES, VIDEOS
    names = pick(names, VIDEOS, "動画")
    for n in names:
        VIDEOS[n].pages()                             # 台本の誤りは、書き出す前に知らせる
    with tempfile.TemporaryDirectory() as t:
        part = lambda n, s: Path(t) / f"{n}_{s}.mp4"
        jobs = sorted(((_scene_job, n, s, part(n, s)) for n in names for s in VIDEOS[n].scenes), key=lambda j: -SCENES[j[2]].frames)
        run(jobs, workers)
        for n in names:
            parts = [part(n, s) for s in VIDEOS[n].scenes]
            encode.concat(parts, out / f"{n}.mp4")
            for k, (s, p) in enumerate(zip(VIDEOS[n].scenes, parts), 1):      # スライドから場面ごとに開くため
                encode.move(p, out / "scenes" / n / f"{k:02d}_{s}.mp4")
            print(f"{out / n}.mp4  {VIDEOS[n].total_frames / 30:.0f} 秒")


def cmd_assets(names, out, workers):
    from pdanim.figures import FIGURES
    names = pick(names, FIGURES, "素材")
    run([(_asset_job, n, t, out / "assets") for n in names for t in THEMES], workers)
    lines = ["# 素材一覧", "", "`python make.py assets` で作り直せる。`dark/` は暗い背景、`light/` は白い背景で、中身は同じ。",
             "動画の中でも同じ図を使っている。どれもしくみを見せる模式図で、寸法・時間・電子の数は実物の縮尺ではない。", "",
             "| ファイル | 名前 | 説明文 | 1 周 (MP4) | 出典 |", "|---|---|---|---|---|"]
    lines += [f"| {k} | {F.name} | {F.what} | {F.length / 30:.1f} 秒 | {F.source} |" for k, F in FIGURES.items()]
    for k, F in FIGURES.items():
        lines += ["", f"## {F.name}", "", f"![{F.name}](light/{k}.gif)", "", F.what, "", f"出典: {F.source}"]
    (out / "assets" / "素材一覧.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_pages(names, out, workers):
    from pdanim.scenes import SCENES, VIDEOS
    names = pick(names, VIDEOS, "動画")
    for n in names:
        VIDEOS[n].pages()
    run([(_pages_job, n, s, t, out / "pages") for n in names for s in VIDEOS[n].scenes for t in THEMES], workers)
    for n in names:
        v = VIDEOS[n]
        lines = [f"# {v.title}", "", f"動画 `{n}.mp4` のページごとの画像と説明文。画像は字幕なしで、出典が入っている。",
                 "白い背景の画像を並べた。暗い背景は `dark/` に同じ名前である。"]
        starts, t = {}, 0
        for s in v.scenes:
            starts[s], t = t, t + SCENES[s].frames
        for p in v.pages():
            sec = (starts[p.scene] + p.start) // 30
            lines += ["", f"## {p.number}. {p.title} ({sec // 60}:{sec % 60:02d})", "", f"![{p.title}](light/{page_name(p)})", ""]
            lines += ["  \n".join(p.text(SCENES[p.scene].values()))] + (["", f"出典: {p.source}"] if p.source else [])
        (out / "pages" / n / f"{n}_pages.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_page(names, out):
    from pdanim import encode
    from pdanim.canvas import Canvas
    from pdanim.scenes import VIDEOS
    if len(names) < 2 or names[0] not in VIDEOS or not all(n.isdigit() for n in names[1:]):
        sys.exit(f"python make.py page 動画の名前 ページ番号 … の形で書いてください (動画: {', '.join(VIDEOS)})")
    v, c = VIDEOS[names[0]], Canvas(scale=1.5)
    pages = v.pages()
    for n in map(int, names[1:]):
        if not 1 <= n <= len(pages):
            sys.exit(f"{names[0]} は 1〜{len(pages)} ページです: {n}")
        p = pages[n - 1]
        v.paint(c, p.scene, max(p.end - 14, p.start))
        dst = out / "check" / f"{names[0]}_{n:02d}.png"
        encode.png(c, dst)
        print(dst)


def cmd_check(names):
    from pdanim import data
    from pdanim.scenes import SCENES, VIDEOS
    for n in pick(names, VIDEOS, "動画"):
        v = VIDEOS[n]
        print(f"{n}: {len(v.pages())} ページ、{v.total_frames / 30:.0f} 秒  {v.title}")
        part = max(SCENES[s].part for s in v.scenes)
        for name, value in (data.hpd_values(part) if part else {}).items():
            print(f"    {{{name}}} = {value}")


def cmd_geant4_copy(source):
    from pdanim import geant4
    n, size = geant4.copy(source or geant4.DEFAULT_SOURCE)
    print(f"{n} 個 ({size / 1e6:.0f} MB) を {geant4.RESULTS} にコピーしました。\n動画に使うには python make.py hpd-data を実行してください。")


def cmd_hpd_data():
    from pdanim import geant4
    lack = geant4.missing()
    if lack:
        sys.exit(f"geant4_results/ に {len(lack)} 個足りません (例: {lack[0].relative_to(ROOT)})。\n先に python make.py geant4-copy を実行してください。")
    if subprocess.run([sys.executable, ROOT / "tools" / "make_hpd_data.py"]).returncode:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="all", choices=["all", "video", "assets", "pages", "page", "check", "geant4-copy", "hpd-data"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", type=Path, default=ROOT / "out", help="出力先 (はじめは out)")
    ap.add_argument("--workers", type=int, default=max(os.cpu_count() or 1, 1), help="同時に動かす数")
    ap.add_argument("--from", dest="source", type=Path, help="geant4-copy のコピー元 (はじめは ../geant4)")
    a = ap.parse_args()
    from pdanim.encode import EncodeError
    from pdanim.geant4 import CopyError
    from pdanim.script import ScriptError
    try:
        if a.command in ("all", "video"):
            cmd_video(a.names, a.out, a.workers)
        if a.command in ("all", "assets"):
            cmd_assets(a.names if a.command == "assets" else [], a.out, a.workers)
        if a.command in ("all", "pages"):
            cmd_pages(a.names, a.out, a.workers)
        if a.command == "page":
            cmd_page(a.names, a.out)
        if a.command == "check":
            cmd_check(a.names)
        if a.command == "geant4-copy":
            cmd_geant4_copy(a.source)
        if a.command == "hpd-data":
            cmd_hpd_data()
    except (ScriptError, EncodeError, CopyError) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
