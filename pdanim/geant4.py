"""Geant4 の結果を geant4_results/ にコピーする (make.py geant4-copy を実行したときだけ動く)。

動画の作成は script/hpd_data/ を読み、make.py hpd-data は geant4_results/ だけを読む。
シミュレーションのフォルダ (geant4/) を読むのは、この copy() だけ。
"""

import datetime
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "geant4_results"
DEFAULT_SOURCE = ROOT.parent / "geant4"
LOG = "コピーの記録.md"

ENERGIES_XRAY = (4, 6, 8, 10, 12)
# (geant4/ の中のフォルダ, geant4_results/ の中のフォルダ, ファイル)
FILES = [
    ("geant4_build/hpd/test/result", "hpd/result", [f"depth_{e}keV.csv" for e in (4, 6, 8, 10)]),
    ("geant4_build/hpd/test/gain", "hpd/gain", [f"events_{e}keV.npy" for e in range(1, 13)]
     + ["ebgain.csv", "table_6_1.csv", "broadening.csv", "spectra_sim.csv"]),
    ("geant4_build/hpd/test/reference", "hpd/reference", [
        "avalanche_space_charge.csv", "fig_6_3_measured_gain.csv", "fig_6_11_spectra.csv", "fig_6_13_spectra.csv",
        "fig_a1_1_digitized.csv", "fig_a1_5_gain.csv", "table_6_1_resolution.csv"]),
    ("geant4_build/hpd/test/analysis", "hpd/analysis", ["ebgain.py"]),
    ("geant4_build/xray/test/runs", "xray/runs", [f"e{e}{s}" for e in ENERGIES_XRAY for s in (".csv", "_meta.txt")]),
]


class CopyError(Exception):
    pass


def pairs(source, results):
    return [(source / a / n, results / b / n) for a, b, names in FILES for n in names]


def missing(results=RESULTS):
    """geant4_results/ に足りないファイル"""
    return [d for _, d in pairs(Path(), Path(results)) if not d.is_file()]


def copy(source=DEFAULT_SOURCE, results=RESULTS):
    """必要な結果だけをコピーする。1 つでも足りなければ、何もコピーしない。(コピーした数, 合計バイト) を返す"""
    source, results = Path(source).expanduser(), Path(results)
    todo = pairs(source, results)
    lack = [s for s, _ in todo if not s.is_file()]
    if lack:
        names = "\n".join(f"  {p}" for p in lack[:10])
        raise CopyError(f"Geant4 の結果が {len(lack)} 個見つかりません。何もコピーしていません。\n{names}")
    for s, d in todo:
        d.parent.mkdir(parents=True, exist_ok=True)
        part = d.with_name(d.name + ".part")
        shutil.copy2(s, part)
        os.replace(part, d)
    total = sum(d.stat().st_size for _, d in todo)
    lines = ["# Geant4 の結果のコピーの記録", "", f"- コピーした日時: {datetime.datetime.now():%Y-%m-%d %H:%M}",
             f"- コピー元: `{os.path.relpath(source, results.parent)}` (detectors フォルダから見た場所)",
             f"- {len(todo)} 個、{total / 1e6:.0f} MB", "", "| ファイル | コピー元での更新日時 | バイト |", "|---|---|---|"]
    lines += [f"| {d.relative_to(results).as_posix()} | {datetime.datetime.fromtimestamp(d.stat().st_mtime):%Y-%m-%d %H:%M} | {d.stat().st_size:,} |"
              for _, d in todo]
    (results / LOG).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(todo), total
