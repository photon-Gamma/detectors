#!/usr/bin/env python3
"""HPD の動画 (hpd1〜hpd3) 用のデータを、geant4_results/ の Geant4 の計算結果から作る。

使い方: python make.py hpd-data
    (直接なら python tools/make_hpd_data.py [--results geant4_results] [--out script/hpd_data])

入力 (geant4_results/ の中。make.py geant4-copy でコピーしたもの)
  hpd/result/    depth_{4,6,8,10}keV.csv (Fig. A1.1 の計算)
  hpd/gain/      events_*keV.npy、ebgain.csv、compare_spectra.py の出力 (table_6_1、broadening、spectra_sim)
  hpd/reference/ 須山論文の読み取り値
  hpd/analysis/  ebgain.py (関数を使う)
  xray/runs/     HPD_Xray の run_all.sh の出力 (e{4,6,8,10,12}.csv と e*_meta.txt)
出力 (--out)
  hpd1_values.csv, hpd2_values.csv, hpd3_values.csv : 台本の {名前} に入れる値 (name,value,unit,note)
  そのほかの CSV : シーンが描くグラフのデータ
どのファイルも、先頭の # 行に、どの計算から作ったかを書く。
必要: numpy と matplotlib (ebgain.py が読み込む)
"""
import argparse
import csv
import datetime
import importlib.util
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent

# 計算の条件 (HPD_Xray の hpd_xray.cc と同じ値)。遅れ時間の計算に使う
GAP_M = 3e-3            # 光電面と AD の距離
V_PC = 8000.0           # 光電面の電圧の大きさ
THIN_NM = 30.0          # 「表面から 30 nm まで」の比較に使う厚さ
W_NOW_NM = 265          # 現行製品に合う W (設計資料 9.6 節。深澤論文 図 2-4 に合わせた値)
ME, QE, C = 9.1093837e-31, 1.602176634e-19, 2.99792458e8


def fail(msg):
    sys.exit(f"make_hpd_data: {msg}")


def read_csv(path, comment="#"):
    """# 行を除いて、見出しつき CSV を {列名: 配列} で読む"""
    if not path.exists():
        fail(f"ファイルがありません: {path}")
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l and not l.startswith(comment)]
    head = lines[0].split(",")
    rows = [l.split(",") for l in lines[1:]]
    for i, r in enumerate(rows, 2):
        if len(r) != len(head):
            fail(f"{path} の {i} 行目の列の数が見出しと違います")
    cols = {}
    for j, h in enumerate(head):
        vals = [r[j] for r in rows]
        try:
            cols[h] = np.array([float(v) for v in vals])
        except ValueError:
            cols[h] = np.array(vals)
    return cols


def per1e4(count, n):
    """1 万光電子あたりを小数 1 けたで、四捨五入 (12.15 → 12.2)。数えた数から正確に計算する"""
    from decimal import Decimal, ROUND_HALF_UP
    return str((Decimal(int(count)) * 10000 / Decimal(int(n))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def comma(x):
    return f"{x:,.0f}"


def man(x):
    """10000 以上を「23 万」の形にする (IPA P ゴシックに上付き数字がないため)"""
    return f"{x / 1e4:.0f} 万" if x >= 1e4 else comma(x)


def sig2(x):
    """有効数字 2 けた (1427 → 1,400)"""
    return comma(float(f"{x:.2g}"))


def write(path, header, cols, rows):
    """先頭に # 行、続けて CSV。カンマを含む値 ("2,222" など) は二重引用符で囲む"""
    with open(path, "w", encoding="utf-8", newline="") as f:
        for h in header:
            f.write(f"# {h}\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description="HPD の動画用のデータを作る")
    ap.add_argument("--results", type=Path, default=ROOT / "geant4_results")
    ap.add_argument("--out", type=Path, default=ROOT / "script" / "hpd_data")
    a = ap.parse_args()
    a.hpd, a.xray = a.results / "hpd", a.results / "xray" / "runs"
    a.out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()

    spec = importlib.util.spec_from_file_location("ebgain", a.hpd / "analysis" / "ebgain.py")
    if spec is None or spec.loader is None:
        fail(f"ebgain.py が読めません: {a.hpd / 'analysis'}")
    eb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eb)
    ref = a.hpd / "reference"
    gain = a.hpd / "gain"

    # ---- 第 1 部: Fig. A1.1 (20 nm 幅にまとめ、論文の読み取り値との差の RMS。compare_fig_a1_1.py と同じ方法)
    dig = np.loadtxt(ref / "fig_a1_1_digitized.csv", delimiter=",", skiprows=2)
    rms_a11, a11_rows, bs = [], [], {}
    for e in (4, 6, 8, 10):
        p = a.hpd / "result" / f"depth_{e}keV.csv"
        meta = {}
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                k, v = line[1:].strip().split("=", 1)
                meta[k] = float(v)
        body = [l for l in p.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
        d = np.array([[float(x) for x in l.split(",")] for l in body[1:]])  # 先頭は見出し (depth_um, ...)
        k = round(0.02 / (d[1, 0] - d[0, 0]))
        n = len(d) // k
        z = d[: n * k, 0].reshape(n, k).mean(1)
        y = d[: n * k, 1].reshape(n, k).mean(1)
        r = dig[dig[:, 0] == e]
        rms_a11.append(float(np.sqrt(np.mean((y[: len(r)] - r[:, 2]) ** 2))))
        bs[e] = (meta["backscatter_probability"], int(meta["events"]))
        a11_rows += [(e, f"{zz:.3f}", f"{yy:.3f}") for zz, yy in zip(z, y)]
    write(a.out / "fig_a1_1_sim.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_FigA1_1 の Fig. A1.1 の計算 (result/depth_*keV.csv、各 {bs[8][1]} 電子) を 20 nm 幅にまとめた",
           "論文の読み取り値は HPD_FigA1_1/reference/fig_a1_1_digitized.csv"],
          ["energy_keV", "depth_um", "edep_eV_per_nm"], a11_rows)

    # ---- 平均ゲイン: W を実測 (Fig. 6.3) に合わせる (ebgain.py と同じ方法)
    meas = np.loadtxt(ref / "fig_6_3_measured_gain.csv", delimiter=",", skiprows=2)
    files = {}
    for f in gain.glob("events_*keV.npy"):
        m = re.fullmatch(r"events_([\d.]+)keV\.npy", f.name)
        if m:
            files[float(m[1])] = f
    if 8.0 not in files:
        fail(f"{gain}/events_8keV.npy がありません")
    energies = np.array(sorted(files))
    prof = {e: np.asarray(np.load(files[e], mmap_mode="r", allow_pickle=False)[:, : eb.NB + 1], dtype=float).mean(0)
            for e in energies}
    gains = lambda eta: np.array([eb.mean_gain(prof[e], eta, 3.6) for e in energies])
    common = [(i, g) for i, e in enumerate(energies) for v, g in meas if v == e]
    idx = np.array([c[0] for c in common], dtype=int)
    target = np.array([c[1] for c in common])
    rms = lambda eta: float(np.sqrt(np.mean((gains(eta)[idx] - target) ** 2)))
    w = float(min(np.arange(50, eb.NB * eb.BIN + 1), key=lambda x: rms(eb.eta_linear(x))))
    g_lin, g_step = gains(eb.eta_linear(w)), gains(eb.eta_step(235.0))
    mrow = {v: g for v, g in meas}
    eg = read_csv(gain / "ebgain.csv")  # ebgain.py の出力。後方散乱の確率 (電子の数の割合)
    back = {float(e): float(b) for e, b in zip(eg["energy_keV"], eg["backscatter"])}
    write(a.out / "ebgain_vs_voltage.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_FigA1_1 の gain/events_*keV.npy に収集効率を掛けた平均ゲイン",
           f"sim_linear: eta = z/W (Finkelstein 式 2.47)、W = {w:.0f} nm は実測に合わせた値。sim_step235: 論文と同じ階段の形 (照合用)",
           "measured: 須山論文 Fig. 6.3 の読み取り値 (ない電圧は空欄)。backscatter_percent: Geant4 の後方散乱の確率 (gain/ebgain.csv)"],
          ["energy_keV", "measured", "sim_linear", "sim_step235", "backscatter_percent"],
          [(f"{e:g}", f"{mrow[e]:g}" if e in mrow else "", f"{gl:.1f}", f"{gs:.1f}", f"{back[e] * 100:.1f}" if e in back else "")
           for e, gl, gs in zip(energies, g_lin, g_step)])

    # ---- 波高分布 (8 keV)。ebgain.py の pulse_height.png と同じ乱数の順番で作る
    raw8 = np.asarray(np.load(files[8.0], mmap_mode="r", allow_pickle=False), dtype=float)
    rng = np.random.default_rng(1)
    pulses = {}
    for wn in (W_NOW_NM, 453):
        q = eb.collected(raw8, eb.eta_linear(wn), 3.6, 0.12, rng)
        pulses[wn] = eb.avalanche(q, 1.0, 1.0, 0, rng)
    pk = {wn: eb.resolution(q) for wn, q in pulses.items()}
    # 光電面の電圧の違い (W = 453 nm)。ebgain.py の pulse_height.png の右の図と同じ乱数の続き
    by_v = {}
    for e in (8.0, 10.0, 12.0):
        if e in files:
            q = eb.collected(np.asarray(np.load(files[e], mmap_mode="r", allow_pickle=False), dtype=float), eb.eta_linear(w), 3.6, 0.12, rng)
            by_v[e] = eb.avalanche(q, 1.0, 1.0, 0, rng)
    edges = np.arange(0, 3600, 25)
    hist = {wn: np.histogram(q, edges)[0] / len(q) * 100 for wn, q in pulses.items()}
    write(a.out / "pulse_height_8keV.csv",
          [f"作成 {stamp}: make_hpd_data.py。8 keV、{len(raw8)} 電子の収集電子数の分布 (なだれ増倍と回路雑音なし)",
           f"eta = z/W。W = {W_NOW_NM} nm (現行製品に合う値) と 453 nm (須山論文の HPD)。値は 25 個幅のビンあたりの %"],
          ["electrons_low", f"percent_W{W_NOW_NM}nm", "percent_W453nm"],
          [(f"{lo:.0f}", f"{h1:.3f}", f"{h2:.3f}") for lo, h1, h2 in zip(edges[:-1], hist[W_NOW_NM], hist[453])])

    keys = sorted(by_v)
    hv = {e: np.histogram(q, edges)[0] / len(q) * 100 for e, q in by_v.items()}
    stat = ", ".join(f"{e:g} keV: ピーク {eb.resolution(q)[0]:.0f} 個、分解能 {eb.resolution(q)[1] * 100:.1f}%、50 個未満 {np.mean(q < 50) * 100:.1f}%"
                     for e, q in by_v.items())
    write(a.out / "pulse_height_by_voltage.csv",
          [f"作成 {stamp}: make_hpd_data.py。光電面の電圧を変えたときの収集電子数の分布 (W = {w:.0f} nm、なだれ増倍と回路雑音なし)",
           f"値は 25 個幅のビンあたりの %。{stat}"],
          ["electrons_low"] + [f"percent_{e:g}keV" for e in keys],
          [(f"{lo:.0f}", *(f"{hv[e][i]:.3f}" for e in keys)) for i, lo in enumerate(edges[:-1])])
    pap = read_csv(ref / "fig_a1_1_digitized.csv")
    write(a.out / "fig_a1_1_paper.csv",
          [f"作成 {stamp}: make_hpd_data.py。須山論文 Fig. A1.1 の画像から読み取った値 (HPD_FigA1_1/reference/fig_a1_1_digitized.csv を写した。誤差 約 0.2 eV/nm)"],
          ["energy_keV", "depth_um", "edep_eV_per_nm"],
          [(f"{e:g}", f"{z:g}", f"{v:g}") for e, z, v in zip(pap["energy_keV"], pap["depth_um"], pap["edep_eV_per_nm"])])

    hpd1 = [
        ("a11_rms", f"{max(rms_a11):.1f}", "eV/nm", f"Fig. A1.1 との差の RMS の最大 ({max(rms_a11):.2f})"),
        ("bs8", f"{bs[8][0] * 100:.0f}", "%", f"8 keV の後方散乱の確率 ({bs[8][0] * 100:.1f}%、{bs[8][1]} 電子)"),
        ("w", f"{w:.0f}", "nm", "eta = z/W の W。Fig. 6.3 に合わせた値"),
        ("w_rms", f"{rms(eb.eta_linear(w)):.0f}", "", "1〜9 kV の実測との差の RMS"),
        ("step_rms", f"{rms(eb.eta_step(235.0)):.0f}", "", "階段の形 (235 nm) の差の RMS"),
        ("ideal", comma(8000 / 3.6), "個", "8000 eV ÷ 3.6 eV"),
        ("pk453", comma(round(pk[453][0], -1)), "個", f"8 keV、W = 453 nm のピーク ({pk[453][0]:.0f})"),
        ("res453", f"{pk[453][1] * 100:.0f}", "%", f"同、分解能 ({pk[453][1] * 100:.1f}%)"),
        ("w_now", f"{W_NOW_NM}", "nm", "現行製品に合う W (設計資料 9.6 節、入力値)"),
        ("res265", f"{pk[W_NOW_NM][1] * 100:.1f}", "%", f"8 keV、W = {W_NOW_NM} nm の分解能"),
    ]

    # ---- 第 2 部: 空間電荷 (ebgain.py と同じ方法・乱数)
    sc = np.loadtxt(ref / "avalanche_space_charge.csv", delimiter=",", skiprows=2)
    q8 = eb.collected(raw8, eb.eta_linear(w), 3.6, 0.12, np.random.default_rng(2))
    ns = eb.fit_ns(q8, sc)
    gen = np.random.default_rng(3)
    qs = np.tile(q8, 10)
    tot, resn = {}, {}
    for n in (0.0, ns):                 # ebgain.py と同じ順で乱数を使う (回路雑音 0 の正規乱数も引く)
        tot[n], resn[n] = [], []
        for _, m0, f0, _, _ in sc:
            out = eb.avalanche(qs, m0, f0, n, gen) + 0.0 * gen.standard_normal(len(qs))
            tot[n].append(out.mean())
            resn[n].append(eb.resolution(out)[1] * 100)
    write(a.out / "space_charge.csv",
          [f"作成 {stamp}: make_hpd_data.py。8 keV、W = {w:.0f} nm の収集電子数に、なだれ増倍 (光で測った M0, F_AD) を掛けた (ebgain.py と同じ計算)",
           f"空間電荷は経験式 1/M = 1/M0 + q/Ns (論文の式ではない)。Ns = {ns:.3g} は合計ゲインの実測に合わせた値。回路雑音は入れていない",
           "M0, F_AD, total_meas, res_meas: 須山論文 (Table 6.1、6.2、6.1.3 節)"],
          ["ad_V", "M0", "F_AD", "total_meas", "res_meas", "total_without", "total_with", "res_without", "res_with"],
          [(f"{r[0]:g}", f"{r[1]:g}", f"{r[2]:g}", f"{r[3]:g}", f"{r[4]:g}", f"{t0:.4g}", f"{t1:.4g}", f"{r0:.1f}", f"{r1:.1f}")
           for r, t0, t1, r0, r1 in zip(sc, tot[0.0], tot[ns], resn[0.0], resn[ns])])
    tg_err = max(abs(t / r[3] - 1) * 100 for t, r in zip(tot[ns], sc))
    m0_of = {int(r[0]): r[1] for r in sc}
    m_at = lambda v: 1 / (1 + m0_of[v] * pk[453][0] / ns)
    t61 = read_csv(gain / "table_6_1.csv")
    new = "res_sim" in t61
    rs, rb = (t61["res_sim"], t61["res_broadened"]) if new else (t61["res_base"], t61["res_tuned"])
    key = lambda pc, v: int(np.flatnonzero((t61["photocathode_kV"] == pc) & (t61["ad_V"] == v))[0])
    fit_rows = [i for i in range(len(rs)) if not (t61["photocathode_kV"][i] == -7 and t61["ad_V"][i] == 245)]
    fit_err = max(abs(rb[i] - t61["res_meas"][i]) for i in fit_rows)
    br = read_csv(gain / "broadening.csv")
    # 単一光子の波高分布: 計算 (compare_spectra.py の出力) と論文の読み取り値
    sp = gain / "spectra_sim.csv"
    if not sp.exists():
        fail(f"{sp} がありません (analysis/compare_spectra.py gain を実行し直す)")
    spt = read_csv(sp)
    note = [l[1:].strip() for l in sp.read_text(encoding="utf-8").splitlines() if l.startswith("#")]
    write(a.out / "spectra_sim.csv", [f"作成 {stamp}: make_hpd_data.py。HPD_FigA1_1 の gain/spectra_sim.csv を写した", *note],
          ["figure", "photocathode_kV", "ad_V", "case", "channel", "height"],
          list(zip([f"{x:g}" for x in spt["figure"]], [f"{x:g}" for x in spt["photocathode_kV"]],
                   [f"{x:g}" for x in spt["ad_V"]], spt["case"], [f"{x:g}" for x in spt["channel"]], [f"{x:g}" for x in spt["height"]])))
    s11 = np.loadtxt(ref / "fig_6_11_spectra.csv", delimiter=",", skiprows=2)
    s13 = np.loadtxt(ref / "fig_6_13_spectra.csv", delimiter=",", skiprows=2)
    prow = [("6.11", f"{kv:g}", "245", f"{ch:g}", f"{h:g}") for kv, ch, h in s11]
    for v in np.unique(s13[:, 0]):
        m = s13[s13[:, 0] == v]
        prow += [("6.13", "8", f"{v:g}", f"{ch:g}", f"{cnt / m[:, 2].max():.4f}") for _, ch, cnt in m]
    write(a.out / "spectra_paper.csv",
          [f"作成 {stamp}: make_hpd_data.py。須山論文 Fig. 6.11 (AD 245 V) と Fig. 6.13 (光電面 −8 kV) の画像からの読み取り値 (HPD-16x2)",
           "height はピークを 1 とした値 (Fig. 6.13 は計数の最大で割った)。読み取り誤差 約 ±10 ch"],
          ["figure", "photocathode_kV", "ad_V", "channel", "height"], prow)
    write(a.out / "table_6_1.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_FigA1_1 の analysis/compare_spectra.py の出力 (gain/table_6_1.csv) を写した",
           "res_meas: 須山論文 Table 6.1。res_sim: 広がりなし。res_broadened: 回路雑音と比例する広がりを加えた計算 (合わせ込み)"],
          ["photocathode_kV", "ad_V", "res_meas", "res_sim", "res_broadened"],
          [(f"{t61['photocathode_kV'][i]:g}", f"{t61['ad_V'][i]:g}", t61["res_meas"][i], rs[i], rb[i]) for i in range(len(rs))])
    hpd2 = [
        ("ns", man(ns), "電子", f"空間電荷の定数 Ns ({ns:.3g})。合計ゲインの実測に合わせた値"),
        ("tg_err", f"{tg_err:.0f}", "%", f"合計ゲインの実測との差の最大 ({tg_err:.1f}%)"),
        ("mm245", f"{m_at(245):.2f}", "", f"ピーク ({pk[453][0]:.0f} 個) での M/M0、245 V (M0 = {m0_of[245]:g})"),
        ("mm382", f"{m_at(382):.2f}", "", f"同、382 V (M0 = {m0_of[382]:g})"),
        ("res_b245", f"{rs[key(-8, 245)]:.1f}", "%", "広がりなしの計算、-8 kV、245 V"),
        ("res_b382", f"{rs[key(-8, 382)]:.1f}", "%", "同、382 V"),
        ("res_9_382", f"{rb[key(-9, 382)]:.1f}", "%", "広がりありの計算、-9 kV、382 V"),
        ("enc", f"{br['enc_e'][0]:.0f}", "電子 rms", f"回路雑音 ({br['how'][0]})"),
        ("prop", f"{br['spread_percent'][0]:.0f}", "%", f"出力に比例する広がり ({br['how'][0]})"),
        ("fit_err", f"{fit_err:.1f}", "ポイント", "-7 kV/245 V を除く 7 条件での実測との差の最大"),
    ]

    # ---- 第 3 部: X 線フィードバック (HPD_Xray)
    rates, ph = [], {}
    for e in (4, 6, 8, 10, 12):
        meta_p = a.xray / f"e{e}_meta.txt"
        if not meta_p.exists():
            fail(f"{meta_p} がありません (run_all.sh が最後まで終わったか確認)")
        info = dict(l.split() for l in meta_p.read_text(encoding="utf-8").splitlines() if l.strip())
        d = read_csv(a.xray / f"e{e}.csv")
        if "lines" in info and len(d["kind"]) != int(info["lines"]):
            fail(f"e{e}.csv が欠けています (書いた行 {info['lines']}、読めた行 {len(d['kind'])})。e{e} を計算し直す")
        n = int(info["electrons"])
        ph[e] = (n, d)
        for stage in ("escape", "enter", "absorb"):
            for o in ("char", "brem", "all"):
                c = int(np.sum((d["kind"] == stage) & ((d["origin"] == o) if o != "all" else True)))
                rates.append((e, n, stage, o, c, f"{c / n:.4e}", f"{np.sqrt(c) / n:.2e}"))
    write(a.out / "xray_rates.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_Xray (Geant4 11.3.2) の run_all.sh の出力を数えた",
           "光電面 Cs 30 um、AD との距離 3 mm (仮の値)。per_electron は光電子 1 個あたり、err はポアソンの標準誤差"],
          ["E0_keV", "electrons", "stage", "origin", "count", "per_electron", "err"], rates)
    R = {(r[0], r[2], r[3]): r[4] / r[1] for r in rates}
    K = {(r[0], r[2], r[3]): (r[4], r[1]) for r in rates}
    n8, d8 = ph[8]
    ent = (d8["kind"] == "enter")
    absb = (d8["kind"] == "absorb")
    bins = np.arange(0, 8.01, 0.1)
    hc = np.histogram(d8["E_keV"][ent & (d8["origin"] == "char")], bins)[0]
    hb = np.histogram(d8["E_keV"][ent & (d8["origin"] == "brem")], bins)[0]
    write(a.out / "xray_spectrum_8keV.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_Xray、光電子 8 keV、{n8} 個。光電面に入った X 線のエネルギー",
           "値は 100 万光電子あたり、0.1 keV 幅のビンあたりの数"],
          ["E_low_keV", "char", "brem"],
          [(f"{lo:.1f}", f"{c * 1e6 / n8:.2f}", f"{b * 1e6 / n8:.2f}") for lo, c, b in zip(bins[:-1], hc, hb)])
    depth = np.sort(-3000.0 - d8["z_um"][absb])
    grid = np.geomspace(1e-3, 30, 120)
    write(a.out / "xray_depth_8keV.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_Xray、光電子 8 keV。光電面で吸収された X 線 {len(depth)} 個の深さ (表面から)",
           "cumulative_percent: その深さまでに吸収された割合"],
          ["depth_um", "cumulative_percent"],
          [(f"{g:.4g}", f"{np.searchsorted(depth, g, side='right') / len(depth) * 100:.2f}") for g in grid])
    # AD から出た X 線の道すじ (動画の x_track で描く)。光電面に入ったものは入った位置も
    esc = np.flatnonzero(d8["kind"] == "escape")[:400]
    ent_at = {int(ev): (x, y) for ev, x, y, k in zip(d8["event"], d8["x_mm"], d8["y_mm"], d8["kind"]) if k == "enter"}
    trk = []
    for i in esc:
        ev = int(d8["event"][i])
        ex, ey = ent_at.get(ev, (np.nan, np.nan))
        trk.append((d8["origin"][i], f"{d8['E_keV'][i]:.3f}", f"{d8['x_mm'][i]:.3f}", f"{d8['y_mm'][i]:.3f}", f"{d8['dirz'][i]:.4f}",
                    "" if np.isnan(ex) else f"{ex:.3f}", "" if np.isnan(ey) else f"{ey:.3f}"))
    write(a.out / "xray_tracks_8keV.csv",
          [f"作成 {stamp}: make_hpd_data.py。HPD_Xray、光電子 8 keV。AD から光電面側へ出た X 線のうち最初の {len(trk)} 個",
           "x_mm, y_mm: AD の表面で出た位置。dirz: 向きの z 成分 (光電面へ向かうと負)。enter_*: 光電面に入った位置 (入らなければ空欄)"],
          ["origin", "E_keV", "x_mm", "y_mm", "dirz", "enter_x_mm", "enter_y_mm"], trk)
    ka = d8["E_keV"][ent & (d8["origin"] == "char") & (d8["E_keV"] > 1.0)]
    vals, cnt = np.unique(np.round(ka, 2), return_counts=True)
    thin = float(np.mean(depth < THIN_NM / 1000))
    t_x = GAP_M / C * 1e12
    t_pe = 2 * GAP_M / np.sqrt(2 * QE * V_PC / ME) * 1e12
    abs8 = R[(8, "absorb", "all")]
    hpd3 = [
        ("si_ka", f"{vals[cnt.argmax()]:.2f}", "keV", "光電面に入った特性 X 線で最も多いエネルギー (Geant4 の原子データ)"),
        ("n8", man(n8), "個", "8 keV の電子の数"),
        ("reach_pct", f"{R[(8, 'enter', 'all')] / R[(8, 'escape', 'all')] * 100:.0f}", "%", "8 keV、光電面に入る ÷ AD から出る"),
        ("esc8", per1e4(*K[(8, 'escape', 'all')]), "個/1 万光電子", "8 keV、AD から光電面側へ出る"),
        ("ent8", per1e4(*K[(8, 'enter', 'all')]), "個/1 万光電子", "8 keV、光電面に入る"),
        ("abs8", per1e4(*K[(8, 'absorb', 'all')]), "個/1 万光電子", "8 keV、光電面で吸収"),
        ("char_pct", f"{R[(8, 'absorb', 'char')] / abs8 * 100:.0f}", "%", "8 keV、吸収のうち特性 X 線"),
        ("one_in", sig2(1 / abs8), "個", f"1 ÷ 吸収の確率 ({1 / abs8:.0f})"),
        ("abs4", per1e4(*K[(4, 'absorb', 'all')]), "個/1 万光電子", "4 keV、光電面で吸収"),
        ("abs12", per1e4(*K[(12, 'absorb', 'all')]), "個/1 万光電子", "12 keV、光電面で吸収"),
        ("depth_med", f"{np.median(depth):.2f}", "um", "8 keV、吸収の深さの中央値"),
        ("depth30_pct", f"{thin * 100:.0f}", "%", f"8 keV、表面 {THIN_NM:.0f} nm までの吸収 ({thin * 100:.1f}%)"),
        ("thin_abs", f"{abs8 * thin * 1e4:.1f}", "回/1 万光電子", "表面 30 nm までの吸収だけを数えた場合"),
        ("t_xray", f"{t_x:.0f}", "ps", "距離 ÷ 光速"),
        ("t_pe", f"{t_pe:.0f}", "ps", "2d/v、v = sqrt(2eV/m)。一様な電界、初速 0"),
        ("t_delay", f"{(t_x + t_pe) / 1000:.2f}", "ns", "t_xray + t_pe"),
        ("meb", f"{mrow[8.0]:.0f}", "倍", "須山論文 Fig. 6.3、-8 kV の実測 (読み取り値)"),
    ]

    src = {"hpd1": f"HPD_FigA1_1 (Fig. A1.1 の計算と gain/events_*keV.npy)",
           "hpd2": "HPD_FigA1_1 (gain/events_8keV.npy、compare_spectra.py の table_6_1.csv と broadening.csv)",
           "hpd3": "HPD_Xray (run_all.sh の出力) と須山論文 Fig. 6.3"}
    for name, vals_ in (("hpd1", hpd1), ("hpd2", hpd2), ("hpd3", hpd3)):
        write(a.out / f"{name}_values.csv",
              [f"作成 {stamp}: make_hpd_data.py。{name}.md の {{名前}} に入れる値",
               f"元: {src[name]}。シミュレーションの値で、実機の値ではない"],
              ["name", "value", "unit", "note"], [(k, v, u, nt) for k, v, u, nt in vals_])
        for k, v, _, _ in vals_:
            print(f"{name:5} {{{k}}} = {v}")
    print(f"\n書き出し: {a.out}")


if __name__ == "__main__":
    main()
