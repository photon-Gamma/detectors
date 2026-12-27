#!/usr/bin/env python3
"""hpd_sim の events_*keV.npy から、電子打ち込みゲインと波高分布を計算する。

例:
  python3 analysis/ebgain.py result                      # 標準の式で計算し、実測 (Fig. 6.3) と比較
  python3 analysis/ebgain.py result --W 265              # p+層の実効厚さ W [nm] を指定 (省略時は実測に合わせる)
  python3 analysis/ebgain.py result --diff 460 1e7       # 表面再結合速度 S を有限にした拡散モデル。W[nm], S[cm/s]
  python3 analysis/ebgain.py result --step               # 階段モデル (完全なデッド層) も表示し、論文の計算 (Fig. A1.5-A1.7) と照合する
  python3 analysis/ebgain.py result --cce eta.csv        # 収集効率の表 (1行に z[nm],eta) を追加
  python3 analysis/ebgain.py result --avalanche 126 4.17 --enc 3000  # 波高分布になだれ増倍 M0, F_AD と回路雑音 [電子 rms] を加える
  python3 analysis/ebgain.py result --space-charge 2e5   # 空間電荷の定数 Ns を指定 (省略時は実測に合わせる。0 で無効)
出力: ebgain_vs_voltage.png, pulse_height.png, space_charge.png, ebgain.csv (--step のときは ebgain_dead_layer.png, pulse_height_step.png も)
必要: numpy, matplotlib

標準の収集効率は eta(z) = z/W (z < W)、1 (z >= W)。
H. Finkelstein, 博士論文, UC San Diego (2007), 式2.47 (p.96)。W は平均ゲインの実測 (Fig. 6.3) に合わせる。
"""
import argparse
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NB, BIN = 120, 5.0                      # 1電子ごとの出力の形 (HpdRun.hh と同じ)
Z = (np.arange(NB) + 0.5) * BIN         # ビン中央の深さ [nm]
COL = ["#7a9e3b", "#d99a1c", "#c2571a", "#1f6fb4", "#7b4ea3"]


# ---- 収集効率 eta(z) --------------------------------------------------------
def eta_step(d):
    """厚さ d [nm] までを完全なデッド層とする。境界のビンは面積で按分"""
    return np.clip(((Z + BIN / 2) - d) / BIN, 0, 1)


def eta_linear(w):
    """標準の式: eta = z/W。p+層に電界がなく、拡散長が W よりずっと長く、表面の電子はすべて再結合する場合 (Finkelstein 式2.47)"""
    return np.minimum(Z / w, 1.0)


def eta_diff(w, s, diff, length):
    """S を有限にした拡散モデル (S -> 無限大、length >> w で eta_linear と同じ)。w, length [nm]、s [cm/s]、diff [cm2/s]"""
    k = s / diff * 1e-7                 # S/D [1/nm]
    f = lambda x: np.cosh(x / length) + k * length * np.sinh(x / length)
    return np.where(Z < w, f(np.minimum(Z, w)) / f(w), 1.0)


def eta_table(path):
    t = np.loadtxt(path, delimiter=",")
    if t.ndim != 2 or t.shape[1] != 2 or (np.diff(t[:, 0]) <= 0).any() or (t[:, 1] < 0).any() or (t[:, 1] > 1).any():
        sys.exit("--cce の表は z[nm] の昇順、eta は 0-1 にしてください")
    if t[-1, 0] < Z[-1] and t[-1, 1] < 1:
        sys.exit(f"--cce の表は eta = 1 になる深さ、または {NB * BIN:.0f} nm まで必要です")
    return np.interp(Z, t[:, 0], t[:, 1])


# ---- ゲイン ------------------------------------------------------------------
def mean_gain(prof, eta, w_eh):
    return (prof[:NB] @ eta + prof[NB]) / w_eh


def collected(ev, eta, w_eh, fano, rng):
    """1電子ごとの収集電子数。対生成 (Fano) と、再結合するかどうか (二項分布) のゆらぎを含む"""
    n = ev[:, :NB] / w_eh
    deep = ev[:, NB] / w_eh
    mu = n @ eta + deep
    var = fano * (n @ eta**2 + deep) + n @ (eta * (1 - eta))
    return np.maximum(mu + np.sqrt(var) * rng.standard_normal(len(mu)), 0)


def avalanche(q, m0, f, ns, rng):
    """収集電子 q 個をなだれ増倍した出力電子数。
    空間電荷は、1電子ごとに 1/M = 1/M0 + q/Ns として扱う (実測に合わせた経験式。論文の式ではない)。
    M0, f: 光で測ったゲインと過剰雑音係数。ns = 0 なら空間電荷なし"""
    x = np.maximum(m0 * (q + np.sqrt(q * (f - 1)) * rng.standard_normal(len(q))), 0)
    return x / (1 + x / ns) if ns > 0 else x


def fit_ns(q, table):
    """合計ゲインの実測に合う Ns。電流で測った値なので、全事象の平均で比べる"""
    cand = np.geomspace(3e4, 3e6, 400)
    err = [sum((np.mean(m * q / (1 + m * q / n)) / tot - 1) ** 2 for _, m, _, tot, _ in table) for n in cand]
    return float(cand[int(np.argmin(err))])


def resolution(q):
    """ピーク位置と FWHM/2.355/ピーク (論文 6.2.1 節と同じ定義)。細かいヒストグラムをならしてから求める"""
    top = np.percentile(q, 99.9) * 1.15
    if not top > 0:
        return np.nan, np.nan
    n = 1000
    h0, e = np.histogram(q, n, (0, top))
    lo = n // 6                         # 0 付近の山を除く
    sigma, out = 3.0, (np.nan, np.nan)
    for _ in range(2):                  # 幅が広いピークは、幅の 1/8 以下の範囲で強めにならす
        t = np.arange(-60, 61)
        k = np.exp(-0.5 * (t / sigma) ** 2)
        h = np.convolve(h0, k / k.sum(), mode="same")
        p = lo + int(h[lo:].argmax())
        left = np.flatnonzero(h[lo:p] < h[p] / 2)
        right = np.flatnonzero(h[p:] < h[p] / 2)
        if not len(left) or not len(right):  # 片側で半分まで下がらない
            return (e[p] + e[p + 1]) / 2, np.nan
        a, b = lo + left[-1], p + right[0]
        xa = a + (h[p] / 2 - h[a]) / (h[a + 1] - h[a])
        xb = b - (h[p] / 2 - h[b]) / (h[b - 1] - h[b])
        out = ((e[p] + e[p + 1]) / 2, (xb - xa) / 2.355 / (p + 0.5))
        sigma = min(max((xb - xa) / 8, 3.0), 20.0)
    return out


def main():
    ap = argparse.ArgumentParser(description="電子打ち込みゲインと波高分布")
    ap.add_argument("result", nargs="?", default="result", type=Path)
    ap.add_argument("--step", type=float, nargs="?", const=235.0, help="階段モデルも表示し、論文の計算と照合する。厚さ [nm] (省略時は論文の 235)")
    ap.add_argument("--W", type=float, help="標準の式 eta = z/W の厚さ [nm] (省略時は実測に合わせる)")
    ap.add_argument("--diff", type=float, nargs=2, metavar=("W", "S"), help="標準の式の代わりに、S を有限にした拡散モデルを使う。厚さ [nm] と表面再結合速度 [cm/s]")
    ap.add_argument("--D", type=float, default=5.0, help="--diff の拡散係数 [cm2/s]")
    ap.add_argument("--L", type=float, default=1e5, help="--diff の拡散長 [nm]")
    ap.add_argument("--cce", type=Path, help="収集効率の表 (CSV)")
    ap.add_argument("--w", type=float, default=3.6, help="対生成エネルギー [eV]")
    ap.add_argument("--fano", type=float, default=0.12)
    ap.add_argument("--avalanche", type=float, nargs=2, metavar=("M", "F"), help="なだれゲインと過剰雑音係数")
    ap.add_argument("--space-charge", type=float, metavar="NS", help="空間電荷の定数 [電子] (省略時は実測に合わせる。0 で無効)")
    ap.add_argument("--enc", type=float, default=0.0, help="回路雑音 [電子 rms、AD出力換算]。space_charge.png と、--avalanche 指定時の波高分布に入る")
    a = ap.parse_args()

    # 読み込み
    files = {}
    for f in a.result.glob("events_*keV.npy"):
        m = re.fullmatch(r"events_([\d.]+)keV\.npy", f.name)
        if m:
            files[float(m[1])] = f
    if not files:
        sys.exit(f"結果が見つかりません: {a.result}/events_*keV.npy  (先に mac/ebgain.mac を実行)")
    energies = np.array(sorted(files))
    prof, backs = {}, {}
    for e in energies:
        ev = np.load(files[e], mmap_mode="r", allow_pickle=False)
        if ev.ndim != 2 or ev.shape[1] != NB + 2:
            sys.exit(f"形式が違います: {files[e]}")
        prof[e] = np.asarray(ev[:, : NB + 1], dtype=float).mean(0)
        backs[e] = (len(ev), float((ev[:, NB + 1] > 0).mean()))
    gains = lambda eta: np.array([mean_gain(prof[e], eta, a.w) for e in energies])

    # 実測 (Fig. 6.3) に合わせる
    meas = np.loadtxt(ROOT / "reference/fig_6_3_measured_gain.csv", delimiter=",", skiprows=2)
    common = [(i, g) for i, e in enumerate(energies) for v, g in meas if v == e]
    idx = np.array([c[0] for c in common], dtype=int)
    target = np.array([c[1] for c in common])
    rms = lambda eta: float(np.sqrt(np.mean((gains(eta)[idx] - target) ** 2)))
    if a.diff and a.W is not None:
        sys.exit("--W と --diff は同時に使えません")
    fitted = ""
    if a.diff:
        w, s = a.diff
    elif a.W is not None:
        w = a.W
    else:
        if len(idx) < 4:
            sys.exit("実測に合わせるには 1-9 keV のうち4点以上が必要です。--W で指定してください")
        w = float(min(np.arange(50, NB * BIN + 1), key=lambda x: rms(eta_linear(x))))
        fitted = " (fitted)"
    if not 0 < w <= NB * BIN or (a.step is not None and not 0 <= a.step <= NB * BIN):
        sys.exit(f"層の厚さは {NB * BIN:.0f} nm 以下にしてください")

    if a.diff:
        main_model = (f"diffusion W={w:g} nm, S={s:.0e} cm/s", eta_diff(w, s, a.D, a.L), COL[3], "-")
        short, col = f"diffusion W={w:g} nm", f"diffusion_W{w:g}nm"
    else:
        main_model = (f"z/W model, W={w:g} nm{fitted}", eta_linear(w), COL[3], "-")
        short, col = f"z/W model, W={w:g} nm", f"linear_W{w:g}nm"
    models = [main_model]
    if a.cce:
        models.append((f"table {a.cce.name}", eta_table(a.cce), COL[4], "-."))
    if a.step is not None:
        models.append((f"dead layer {a.step:g} nm", eta_step(a.step), COL[2], "--"))

    # 図1: ゲインと電圧
    fig, ax = plt.subplots(figsize=(7.5, 5), layout="constrained")
    ax.plot(meas[:, 0], meas[:, 1], "o", color="#222", label="measured (Suyama Fig. 6.3)")
    for name, eta, c, ls in models:
        ax.plot(energies, gains(eta), ls, color=c, lw=2, label=name)
        if len(idx):
            print(f"{name}: RMS difference from measurement {rms(eta):.0f}")
    ax.set(xlabel="Photoelectron energy (keV)", ylabel="Electron-bombarded gain", xlim=(0, None), ylim=(0, None),
           title="Electron-bombarded gain")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.savefig(a.result / "ebgain_vs_voltage.png", dpi=150)

    # 図2: 階段モデルと論文の計算の照合 (Fig. A1.5)。--step のときだけ
    if a.step is not None:
        paper = np.loadtxt(ROOT / "reference/fig_a1_5_gain.csv", delimiter=",", skiprows=2)
        fig, ax = plt.subplots(figsize=(7.5, 5), layout="constrained")
        ax.plot(energies, energies * 1000 / a.w, color="#999", lw=1, label="ideal (E / W)")
        ax.plot(energies, gains(np.ones(NB)), ":", color="#555", label="no dead layer")
        for i, d in enumerate((50, 100, 300)):
            ax.plot(energies, gains(eta_step(d)), color=COL[i], lw=2, label=f"{d} nm")
            ax.plot(paper[:, 0], paper[:, i + 1], "o", mfc="none", color=COL[i])
        ax.plot([], [], "o", mfc="none", color="#555", label="Suyama Fig. A1.5")
        ax.set(xlabel="Electron energy (keV)", ylabel="Electron-bombarded gain", xlim=(0, None), ylim=(0, None),
               title="Gain vs dead-layer thickness")
        ax.grid(alpha=0.25)
        ax.legend(frameon=False)
        fig.savefig(a.result / "ebgain_dead_layer.png", dpi=150)

    # 空間電荷の定数。標準の式 (または --diff) の 8 keV の分布を使い、合計ゲインの実測に合わせる
    sc_table = np.loadtxt(ROOT / "reference/avalanche_space_charge.csv", delimiter=",", skiprows=2)
    raw = lambda e: np.asarray(np.load(files[e], mmap_mode="r", allow_pickle=False), dtype=float)
    q8 = collected(raw(8.0), models[0][1], a.w, a.fano, np.random.default_rng(2)) if 8.0 in files else None
    if a.space_charge is not None:
        ns = a.space_charge
        if ns < 0:
            sys.exit("--space-charge は 0 以上にしてください")
    elif q8 is not None:
        ns = fit_ns(q8, sc_table)
    else:
        ns = 0.0
        print("8 keV の結果がないため、空間電荷は計算しません")

    # 図3: 波高分布 (Fig. A1.6, A1.7)
    rng = np.random.default_rng(1)
    m_av, f_av = a.avalanche or (1.0, 1.0)

    def pulse(e, eta):
        q = collected(raw(e), eta, a.w, a.fano, rng)
        # 横軸を打ち込みゲインにそろえるため、出力を M0 で割って表す
        out = avalanche(q, m_av, f_av, ns if a.avalanche else 0, rng)
        if a.avalanche:
            out = out + a.enc * rng.standard_normal(len(q))
        return out / m_av

    def draw(panels, name):
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
        print(f"\n{'pulse height':<34}{'mean':>7}{'peak':>7}{'resolution':>12}{'paper':>8}{'F(all)':>8}")
        for ax, (title, cases, top) in zip(axes, panels):
            for e, eta, label, c, ref in cases:
                if e not in files:
                    print(f"{label:<34} (no {e:g} keV data)")
                    continue
                q = pulse(e, eta)
                pk, r = resolution(q)
                mean = q.mean()
                print(f"{label:<34}{mean:7.0f}{pk:7.0f}{r * 100:11.1f}%{'' if ref is None or a.avalanche else f'{ref}%':>8}{(q**2).mean() / mean**2:8.2f}")
                width = 25
                h, edges = np.histogram(q, np.arange(0, 3600, width))
                ax.stairs(h / len(q) * 100, edges, color=c, lw=1.6, label=label)
            ax.set(xlabel="Collected electrons per photoelectron" + (" (output / M0)" if a.avalanche else ""),
                   ylabel=f"Events (% / {width} electrons)", title=title, xlim=(0, None), ylim=(0, top))
            ax.grid(alpha=0.25)
            ax.legend(frameon=False)
        fig.savefig(a.result / name, dpi=150)
        plt.close(fig)

    # 左: W の違い (現行製品 265 nm、須山論文の HPD 453 nm、指定した条件)、右: 入射エネルギーの違い
    left = [(8.0, eta_linear(265), "W=265 nm (current product)", COL[0], None), (8.0, eta_linear(453), "W=453 nm (Suyama HPD)", COL[3], None)]
    if a.diff or w not in (265, 453):
        left.append((8.0, models[0][1], short, COL[4], None))
    right = [(e, models[0][1], f"{e:g} keV", COL[i], None) for i, e in zip((3, 1, 2), (8.0, 10.0, 12.0))]
    draw((("8 keV", left, 8), (short, right, 8)), "pulse_height.png")
    if a.step is not None:
        left = [(8.0, eta_step(d), f"dead {d} nm", COL[i], p) for i, (d, p) in enumerate(((50, 0.9), (100, 2.5), (300, 10.2)))]
        right = [(e, eta_step(235), f"{e:g} keV, dead 235 nm", COL[i], p) for i, (e, p) in enumerate(((8.0, 7.2), (10.0, 4.6), (12.0, 3.3)))]
        draw((("8 keV", left, 12), ("Dead layer 235 nm", right, 12)), "pulse_height_step.png")

    # 図4: 空間電荷 (Table 6.1, 6.2, Fig. 6.14)
    if q8 is not None:
        gen = np.random.default_rng(3)
        qs = np.tile(q8, 10)            # 増倍のゆらぎを10回ずつ発生させ、揺れを減らす
        res = {}
        for key, n in (("without space charge", 0.0), (f"with space charge (Ns={ns:.2g})", ns)):
            rows = []
            for _, m0, f0, _, _ in sc_table:
                out = avalanche(qs, m0, f0, n, gen) + a.enc * gen.standard_normal(len(qs))
                rows.append((out.mean(), resolution(out)[1] * 100, (out**2).mean() / out.mean() ** 2))
            res[key] = np.array(rows)
        no, yes = res.values()
        print(f"\nspace charge Ns={ns:.3g}, 8 keV, {models[0][0]}")
        print(f"{'AD[V]':>6}{'M0':>7}{'M_eff':>8}{'total':>10}{'paper':>9}{'resol.':>9}{'(no SC)':>9}{'paper':>8}")
        for r, u, n in zip(sc_table, yes, no):
            print(f"{r[0]:6.0f}{r[1]:7.1f}{u[0] / q8.mean():8.1f}{u[0]:10.2e}{r[3]:9.1e}{u[1]:8.1f}%{n[1]:8.1f}%{r[4]:7.1f}%")
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
        for (key, v), c, ls in zip(res.items(), (COL[2], COL[3]), ("--", "-")):
            axes[0].plot(sc_table[:, 0], v[:, 0], ls, color=c, lw=2, label=key)
            axes[1].plot(sc_table[:, 0], v[:, 1], ls, color=c, lw=2, label=key)
        axes[0].plot(sc_table[:, 0], sc_table[:, 3], "o", color="#222", label="measured (Suyama)")
        axes[1].plot(sc_table[:, 0], sc_table[:, 4], "o", color="#222", label="measured (Suyama)")
        axes[0].set(xlabel="AD voltage (V)", ylabel="Total gain", title="Total gain at 8 keV", ylim=(0, None))
        axes[1].set(xlabel="AD voltage (V)", ylabel="Resolution (%)", title="Single-photoelectron resolution at 8 keV", ylim=(0, None))
        for ax in axes:
            ax.grid(alpha=0.25)
            ax.legend(frameon=False)
        fig.savefig(a.result / "space_charge.png", dpi=150)

    # 表
    cols = [("no_dead_layer", np.ones(NB)), (col, models[0][1])]
    if a.cce:
        cols.append(("table", models[1][1]))
    if a.step is not None:
        cols += [(f"dead{d:g}nm", eta_step(d)) for d in dict.fromkeys((50.0, 100.0, 300.0, a.step))]
    with open(a.result / "ebgain.csv", "w", encoding="utf-8") as f:
        f.write("energy_keV,events,backscatter," + ",".join(c for c, _ in cols) + "\n")
        g = [gains(eta) for _, eta in cols]
        for i, e in enumerate(energies):
            f.write(f"{e:g},{backs[e][0]},{backs[e][1]:.4f}," + ",".join(f"{x[i]:.1f}" for x in g) + "\n")
    print(f"\nsaved: {a.result}/ebgain_vs_voltage.png, pulse_height.png, space_charge.png, ebgain.csv" + (", ebgain_dead_layer.png, pulse_height_step.png" if a.step is not None else ""))


if __name__ == "__main__":
    main()
