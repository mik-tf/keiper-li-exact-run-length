#!/usr/bin/env python3
"""Generate publication-quality figures for the Keiper-Li exact 590 paper and intro."""
import json
import math
import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE, "figures")
INTRO_FIG_DIR = os.path.join(BASE, "intro", "figures")
DATA_DIR = os.path.join(BASE, "data")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(INTRO_FIG_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.edgecolor": "#475569",
    "axes.linewidth": 0.9,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "text.color": "#0f172a",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

NAVY = "#1e3a8a"
TEAL = "#0f766e"
EMERALD = "#059669"
CRIMSON = "#be123c"
SLATE = "#64748b"
LIGHT_BG = "#f8fafc"
AMBER = "#b45309"


def make_fig1():
    """Figure 1: Closing the [589, 593] bracket to exact 590 + K-scaling convergence."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=300, gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.16, wspace=0.28)

    # --- Panel A: Bracket pinch 589 -> 590 <- 591..594 ---
    ax1.set_xlim(588.2, 594.8)
    ax1.set_ylim(-0.15, 2.35)
    ax1.set_yticks([])
    ax1.set_xticks([589, 590, 591, 592, 593, 594])
    ax1.set_xticklabels(["589", "590", "591", "592", "593", "594"], fontsize=10, fontweight="bold")
    ax1.set_xlabel("Window length L")
    ax1.set_title("(a) Pinching the earlier [589, 593] bracket to 590", pad=10)
    for sp in ("top", "right", "left"):
        ax1.spines[sp].set_visible(False)

    # Row 1 (top, y=1.65): Earlier paper [1]
    y_old = 1.65
    ax1.text(588.35, y_old + 0.30, "Earlier paper [1] (1-phase dual, K=1400 witness):", fontsize=8.8, color=SLATE, fontweight="bold")
    ax1.plot([589, 593], [y_old, y_old], color="#cbd5e1", lw=10, solid_capstyle="round", zorder=1)
    ax1.scatter([589], [y_old], s=85, color=NAVY, zorder=3)
    ax1.scatter([590, 591, 592, 593], [y_old]*4, s=55, facecolor="white", edgecolor=SLATE, lw=1.6, zorder=3)
    ax1.scatter([594], [y_old], s=85, color=CRIMSON, marker="X", zorder=3)
    ax1.text(589, y_old - 0.27, "floor\n(K=1400)", ha="center", va="top", fontsize=7.8, color=NAVY)
    ax1.text(591.5, y_old - 0.27, "open gap (5 integers)", ha="center", va="top", fontsize=8.0, color=SLATE, style="italic")
    ax1.text(594, y_old - 0.27, "excluded\n(1-phase)", ha="center", va="top", fontsize=7.8, color=CRIMSON)

    # Row 2 (bottom, y=0.55): This paper
    y_new = 0.55
    ax1.text(588.35, y_new + 0.32, "This work (2-phase slab dual + K=20,000 witness):", fontsize=8.8, color="#0f172a", fontweight="bold")
    ax1.plot([591, 594], [y_new, y_new], color="#ffe4e6", lw=10, solid_capstyle="round", zorder=1)
    ax1.scatter([589], [y_new], s=60, color="#94a3b8", zorder=3)
    ax1.scatter([590], [y_new], s=190, color=EMERALD, marker="*", edgecolor="#064e3b", lw=0.8, zorder=5)
    ax1.scatter([591, 592, 593, 594], [y_new]*4, s=75, color=CRIMSON, marker="X", zorder=4)

    # Pinch arrows (cleanly positioned without crossing markers)
    ax1.annotate("", xy=(589.80, y_new), xytext=(589.15, y_new),
                 arrowprops=dict(arrowstyle="-|>", color=EMERALD, lw=2.1, mutation_scale=13))
    ax1.annotate("", xy=(591.05, y_new + 0.17), xytext=(593.95, y_new + 0.17),
                 arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=1.7, ls="--", mutation_scale=12))

    ax1.text(590, y_new - 0.26, "EXACT OPTIMUM\n+7.54e-8", ha="center", va="top", fontsize=8.0, color="#065f46", fontweight="bold")
    ax1.text(592.5, y_new - 0.26, "all excluded (L=591:\nmax rho2 = 0.9326 < 1)", ha="center", va="top", fontsize=7.8, color=CRIMSON)

    # --- Panel B: Why K=20,000 was needed at L=590 ---
    Ks = np.array([2000, 5000, 10000, 20000], dtype=float)
    margins = np.array([-1.29e-6, -1.23e-7, -1.02e-8, +7.54e-8]) * 1e6  # in units of 10^-6
    tail_loss = np.array([6.06e-6, 7.6e-7, 1.35e-7, 2.10e-8]) * 1e6     # endpoint curvature loss in 10^-6

    x_pos = np.arange(len(Ks))
    ax2.axhline(0.0, color="#0f172a", lw=1.0, ls="--", zorder=2)
    ax2.axhspan(0.0, 0.35, color="#ecfdf5", alpha=0.85, zorder=0)
    ax2.axhspan(-1.6, 0.0, color="#fff1f2", alpha=0.55, zorder=0)

    bars = ax2.bar(x_pos, margins, width=0.46, color=[CRIMSON, CRIMSON, CRIMSON, EMERALD],
                   edgecolor="#1e293b", linewidth=0.7, zorder=3)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(["2,000", "5,000", "10,000", "20,000"])
    ax2.set_xlabel("Explicit zeros K (aligned tail beyond K)")
    ax2.set_ylabel("Best aligned margin at L=590 (x 1e-6)")
    ax2.set_ylim(-1.55, 0.32)
    ax2.set_title("(b) Aligned-tail margin at L=590 crosses zero", pad=10)
    ax2.grid(axis="y", color="#cbd5e1", lw=0.6, ls=":")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    labels = ["-1.29", "-0.123", "-0.010", "+0.0754"]
    for i, (m, lbl) in enumerate(zip(margins, labels)):
        va = "bottom" if m >= 0 else "top"
        dy = 0.04 if m >= 0 else -0.05
        col = "#065f46" if m >= 0 else CRIMSON
        ax2.text(i, m + dy, lbl, ha="center", va=va, fontsize=8.3, fontweight="bold", color=col)

    ax2.text(0.04, 0.90, "strictly positive (> 0)", transform=ax2.transAxes, fontsize=8.0, color="#065f46", fontweight="bold")
    ax2.text(0.45, 0.14, "endpoint tail loss drops\n6.06e-6 -> 2.10e-8", transform=ax2.transAxes,
             fontsize=7.9, color=SLATE, bbox=dict(boxstyle="round,pad=0.30", fc="white", ec="#cbd5e1", lw=0.8))

    p1 = os.path.join(FIG_DIR, "fig1_bracket_pinch.png")
    p2 = os.path.join(INTRO_FIG_DIR, "fig1_bracket_pinch.png")
    fig.savefig(p1, dpi=300)
    shutil.copyfile(p1, p2)
    plt.close(fig)
    print("Saved", p1, "and", p2)


def make_fig2():
    """Figure 2: Real certified L=590 aligned-tail curve + real L=591 2-phase slab cover."""
    # Compute exact F_x(j) for j=0..589 from witness_590_K20000.json + z20001_lmfdb.txt
    wj = json.load(open(os.path.join(DATA_DIR, "witness_590_K20000.json")))
    gammas = []
    with open(os.path.join(DATA_DIR, "z20001_lmfdb.txt")) as f:
        for ln in f:
            if ln.strip():
                gammas.append(float(ln.split()[1]))
    K = wj["K"]
    L = wj["L"]
    g = np.array(gammas[:K], dtype=np.float64)
    a = 2.0 / (0.25 + g * g)
    th = 2.0 * np.arctan(1.0 / (2.0 * g))
    phi = np.array(wj["phi_ints"], dtype=np.float64) / float(1 << wj["den_exp"])
    C_const = 2.0 + 0.5772156649015328606065120900824 - math.log(4.0 * math.pi)
    TK = C_const - float(a.sum())
    th_up = 2.0 * math.atan(1.0 / (2.0 * gammas[K]))

    j = np.arange(L, dtype=np.float64)
    ang = j[:, None] * th[None, :]
    F = (a[None, :] * np.cos(ang)) @ np.cos(phi) - (a[None, :] * np.sin(ang)) @ np.sin(phi) + TK * np.cos(np.abs(j - 294.5) * th_up)

    # Load real L=591 2-phase dual certificate
    c2 = json.load(open(os.path.join(DATA_DIR, "cert_2phase_L591.json")))
    slabs = c2["slabs"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=300)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.16, wspace=0.28)

    # --- Panel A: Certified L=590 waveform and 8 Chebyshev troughs ---
    ax1.plot(j, F * 1e3, color=NAVY, lw=1.15, zorder=2, label="Aligned-tail bound F_x(j)")
    ax1.axhline(0.0, color=CRIMSON, lw=0.9, ls="--", zorder=1)
    trough_js = [0, 77, 157, 247, 339, 430, 509, 589]
    ax1.scatter(trough_js, F[trough_js] * 1e3, s=36, color=EMERALD, edgecolor="#064e3b", lw=0.7, zorder=4,
                label="8 equiripple troughs (+7.54e-8)")
    ax1.set_xlim(-12, 602)
    ax1.set_ylim(-1.2, max(F) * 1e3 * 1.12)
    ax1.set_xlabel("Window index j (0 to 589)")
    ax1.set_ylabel("F_x(j) (x 1e-3)")
    ax1.set_title("(a) Certified L=590 witness (K=20,000, 8 troughs)", pad=10)
    ax1.grid(color="#e2e8f0", lw=0.6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper center", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.0)

    # Annotate minimum j=509 cleanly in open whitespace
    ax1.annotate("min at j=509:\n+7.536e-8 > 0", xy=(509, F[509] * 1e3 + 0.3), xytext=(415, 16.5),
                 fontsize=7.8, fontweight="bold", color="#065f46",
                 arrowprops=dict(arrowstyle="->", color="#065f46", lw=1.15),
                 bbox=dict(boxstyle="round,pad=0.28", fc="#ecfdf5", ec=EMERALD, lw=0.8))

    # --- Panel B: Hybrid 1-phase + 2-phase cover at L=591 ---
    two_pi = 2.0 * math.pi
    l1_min = min(float(s["l1"]) for s in slabs)
    r1_max = max(float(s["r1"]) for s in slabs)
    ax2.axvspan(0.0, l1_min, color="#eff6ff", alpha=0.9, label="Phase 1 (52 1-phase arcs, 81%)")
    ax2.axvspan(r1_max, two_pi, color="#eff6ff", alpha=0.9)
    ax2.axhline(1.0, color=CRIMSON, lw=1.2, ls="--", zorder=3, label="Exclusion threshold (rho = 1)")

    # Plot each of the 29 slabs as a horizontal bar at its certified max_rho2_upper
    for idx_s, s in enumerate(slabs):
        l1 = float(s["l1"])
        r1 = float(s["r1"])
        rho2 = float(s["max_rho2_upper"])
        lbl = "Phase 2 (29 slabs, max rho2 <= 0.9326)" if idx_s == 0 else None
        ax2.plot([l1, r1], [rho2, rho2], color=TEAL, lw=3.0, solid_capstyle="butt", zorder=4, label=lbl)
        ax2.fill_between([l1, r1], 0.60, rho2, color="#ccfbf1", alpha=0.55, zorder=2)

    ax2.set_xlim(0.0, two_pi)
    ax2.set_ylim(0.62, 1.06)
    ax2.set_xticks([0, math.pi / 2, math.pi, 3 * math.pi / 2, two_pi])
    ax2.set_xticklabels(["0", "pi/2", "pi", "3pi/2", "2pi"])
    ax2.set_xlabel("First-zero phase x1 (radians)")
    ax2.set_ylabel("Certified upper bound max rho2")
    ax2.set_title("(b) L=591 hybrid dual cover across T1", pad=10)
    ax2.grid(color="#e2e8f0", lw=0.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.3)

    ax2.annotate("peak 0.9326\n(6.7% margin)", xy=(4.36, 0.9326), xytext=(1.55, 0.935),
                 fontsize=7.8, fontweight="bold", color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.1),
                 bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=TEAL, lw=0.7))

    p = os.path.join(FIG_DIR, "fig2_witness_and_dual.png")
    fig.savefig(p, dpi=300)
    plt.close(fig)
    print("Saved", p)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
