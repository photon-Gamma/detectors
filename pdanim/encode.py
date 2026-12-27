"""ffmpeg での書き出し。

エンコード中のファイルは一時フォルダに置き、できてから出力先へ移す
(OneDrive などの同期フォルダの中で書くと、途中で止まることがあるため)。
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from .theme import FPS

NORMAL = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
HIGH = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
LOSSLESS = ["-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0"]


class EncodeError(Exception):
    pass


def ffmpeg(*args, stdin=None):
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
    except FileNotFoundError:
        raise EncodeError("ffmpeg が見つかりません。インストールしてください (Mac: brew install ffmpeg か conda install ffmpeg)") from None
    if r.returncode:
        raise EncodeError(f"ffmpeg が失敗しました:\n{r.stderr.strip()}")


def move(src, dst):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_name(f"{dst.stem}.part{dst.suffix}")
    shutil.move(src, part)
    os.replace(part, dst)


def encode(frames, w, h, dst, quality=NORMAL):
    """frames (RGB の配列を順に返すもの) を mp4 にする"""
    with tempfile.TemporaryDirectory() as d:
        tmp, log = Path(d) / "v.mp4", open(Path(d) / "log", "w+")
        try:
            p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                  "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", *quality, str(tmp)], stdin=subprocess.PIPE, stderr=log)
        except FileNotFoundError:
            raise EncodeError("ffmpeg が見つかりません。インストールしてください (Mac: brew install ffmpeg か conda install ffmpeg)") from None
        try:
            for a in frames:
                p.stdin.write(a.tobytes())
            p.stdin.close()
        except BrokenPipeError:
            pass
        except BaseException:
            p.kill()
            raise
        if p.wait():
            log.seek(0)
            raise EncodeError(f"ffmpeg が途中で止まりました:\n{log.read().strip()}")
        log.close()
        move(tmp, dst)


def concat(parts, dst):
    """同じ設定の mp4 を、再エンコードせずにつなぐ"""
    with tempfile.TemporaryDirectory() as d:
        lst, tmp = Path(d) / "list.txt", Path(d) / "v.mp4"
        lst.write_text("".join("file '{}'\n".format(str(Path(p).resolve()).replace("'", "'\\''")) for p in parts), encoding="utf-8")
        ffmpeg("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", tmp)
        move(tmp, dst)


def gif(src, dst):
    """mp4 を GIF にする。256 色はその動画に合わせて選ぶ。GIF の 1 コマは 0.01 秒の整数倍なので 0.03 秒 (33.3 fps)"""
    with tempfile.TemporaryDirectory() as d:
        pal, tmp = Path(d) / "p.png", Path(d) / "v.gif"
        ffmpeg("-i", src, "-vf", "palettegen=stats_mode=full:reserve_transparent=0", "-update", "1", pal)
        ffmpeg("-i", src, "-i", pal, "-lavfi", "[0:v]setpts=N*0.03/TB[v];[v][1:v]paletteuse=dither=none:diff_mode=rectangle",
               "-r", "100/3", "-loop", "0", tmp)
        move(tmp, dst)


def png(canvas, dst):
    import skia
    canvas.rgb()
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    canvas._surface.makeImageSnapshot().save(str(dst), skia.kPNG)
