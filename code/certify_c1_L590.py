#!/usr/bin/env python3
"""Exact Rational Interval Arithmetic Certifier for Primal L=590 Witness (Certificate C1_590).

Arithmetic for the trigonometric sum and aligned tail: Python integers and
fractions.Fraction ONLY (160-bit fixed-point / outward-rounded intervals, zero float).
Hardy Z sign-change verification across all K+1 zero intervals uses 30-digit mpmath.siegelz.

Theorem certified (conditional on RH and zero-count completeness up to gamma_{K+1}):
  There exists x in T^infty with F_x(j) > 0 for all 0 <= j < 590, hence
      L*_strict >= 590.

Combined with C2_2PHASE_L591 (L_RH <= L*_strict <= L*_closed <= 590), this pins:
      L*_strict = L*_closed = 590  EXACTLY.

Provenance of the zero data and what the Hardy Z checks add:
  (a) The 20,001 zero ordinates, their isolating sign changes of the Hardy function Z and
      the count N(gamma_20001 - 2^-30) = 20,000 come from the certified zero computations:
      D. J. Platt, "Isolating some non-trivial zeros of zeta", Math. Comp. 86 (2017),
      2449-2467, and D. J. Platt and T. S. Trudgian, "The Riemann hypothesis is true up to
      3*10^12", Bull. London Math. Soc. 53 (2021), 792-797, as distributed in the LMFDB.
  (b) Simplicity (m_k = 1 for k = 1, ..., 20,000) follows from (a) alone: each certified
      isolating interval lies inside J_k = [gamma_k - 2^-30, gamma_k + 2^-30], the J_k are
      pairwise disjoint, each holds a zero of odd multiplicity, and N = 20,000 leaves room
      for exactly one simple zero in each.
  (c) Our 30-digit mpmath.siegelz checks at gamma_k +/- 2^-30 are a floating-point
      cross-check of (a); neither the exact sums nor the certified bound depend on them.

Usage:
  python3 certify_c1_L590.py z20001_lmfdb.txt witness_590_K20000.json cert_c1_L590_K20000.json [--jobs 16]
"""
import argparse
import datetime
import hashlib
import json
import os
import time
from fractions import Fraction as Fr
from multiprocessing import Pool

XP = 170
P = 160
WP = 150

GAMMA_LO = Fr(5772156649015328606065120900824024, 10 ** 34)
GAMMA_HI = GAMMA_LO + Fr(1, 10 ** 33)


def fl(x, p):
    return Fr((x.numerator << p) // x.denominator, 1 << p)


def cl(x, p):
    return -fl(-x, p)


def atan_enc(x):
    assert 0 <= x <= Fr(1, 2)
    lo_x, hi_x = fl(x, XP), cl(x, XP)

    def ser(t):
        n, s, t2, pw = 0, Fr(0), t * t, t
        while True:
            term = pw / (2 * n + 1)
            s += term if n % 2 == 0 else -term
            n += 1
            pw *= t2
            nxt = pw / (2 * n + 1)
            if nxt < Fr(1, 2 ** (XP + 4)):
                break
        nxt_s = s + (nxt if n % 2 == 0 else -nxt)
        return min(s, nxt_s), max(s, nxt_s)

    return fl(ser(lo_x)[0], XP), cl(ser(hi_x)[1], XP)


def pi_enc():
    a5, a239 = atan_enc(Fr(1, 5)), atan_enc(Fr(1, 239))
    return 16 * a5[0] - 4 * a239[1], 16 * a5[1] - 4 * a239[0]


PI_LO, PI_HI = pi_enc()


def atanh_enc(u):
    lo_u, hi_u = fl(u, XP), cl(u, XP)

    def ser(t):
        s, n, t2, pw = Fr(0), 0, t * t, t
        while pw / (2 * n + 1) >= Fr(1, 2 ** (XP + 4)):
            s += pw / (2 * n + 1)
            n += 1
            pw *= t2
        return s, s + pw / (1 - t2)

    return fl(ser(lo_u)[0], XP), cl(ser(hi_u)[1], XP)


def log_enc(x):
    a, b = atanh_enc((x - 1) / (x + 1))
    return 2 * a, 2 * b


def log4pi_enc():
    a, b = atanh_enc(Fr(1, 3))
    l2 = (2 * a, 2 * b)
    return (3 * l2[0] + log_enc(PI_LO / 2)[0], 3 * l2[1] + log_enc(PI_HI / 2)[1])


def iv_mul(a_lo, a_hi, b_lo, b_hi):
    p = (a_lo * b_lo, a_lo * b_hi, a_hi * b_lo, a_hi * b_hi)
    return min(p), max(p)


def iv_sq(a_lo, a_hi):
    if a_lo <= 0 <= a_hi:
        return Fr(0), max(a_lo * a_lo, a_hi * a_hi)
    return min(a_lo * a_lo, a_hi * a_hi), max(a_lo * a_lo, a_hi * a_hi)


def sincos_enc(x):
    """Exact rational enclosure ((c_lo, c_hi), (s_lo, s_hi)) of (cos x, sin x)."""
    k = 0
    t = Fr(x)
    while abs(t) > Fr(1, 2):
        t /= 2
        k += 1
    t2 = t * t
    c_s, s_s = Fr(0), Fr(0)
    tc, ts = Fr(1), t
    n = 0
    tol = Fr(1, 2 ** (XP + 8))
    while True:
        c_s += tc if n % 2 == 0 else -tc
        s_s += ts if n % 2 == 0 else -ts
        tc = tc * t2 / ((2 * n + 1) * (2 * n + 2))
        ts = ts * t2 / ((2 * n + 2) * (2 * n + 3))
        n += 1
        if abs(tc) < tol and abs(ts) < tol:
            break
    c_nxt = c_s + (tc if n % 2 == 0 else -tc)
    s_nxt = s_s + (ts if n % 2 == 0 else -ts)
    c_lo, c_hi = fl(min(c_s, c_nxt), XP), cl(max(c_s, c_nxt), XP)
    s_lo, s_hi = fl(min(s_s, s_nxt), XP), cl(max(s_s, s_nxt), XP)
    for _ in range(k):
        c2_lo, c2_hi = iv_sq(c_lo, c_hi)
        s2_lo, s2_hi = iv_sq(s_lo, s_hi)
        sc_lo, sc_hi = iv_mul(s_lo, s_hi, c_lo, c_hi)
        c_lo = fl(max(Fr(-1), c2_lo - s2_hi), XP)
        c_hi = cl(min(Fr(1), c2_hi - s2_lo), XP)
        s_lo = fl(max(Fr(-1), 2 * sc_lo), XP)
        s_hi = cl(min(Fr(1), 2 * sc_hi), XP)
    return (c_lo, c_hi), (s_lo, s_hi)


def zero_data(mid, e):
    glo, ghi = mid - e, mid + e
    assert glo > 1
    th_lo = fl(2 * atan_enc(1 / (2 * ghi))[0], XP)
    th_hi = cl(2 * atan_enc(1 / (2 * glo))[1], XP)
    w_hi = cl(1 / (Fr(1, 4) + glo * glo), WP)
    w_lo = fl(1 / (Fr(1, 4) + ghi * ghi), WP)
    return th_lo, th_hi, w_lo, w_hi


def unit_table_shifted(th_m, phi_q, L):
    """Fixed-point (units 2^-P) of e^{i (j * th_m + phi_q)} for j = 0..L-1.

    Error bound: |z_j - e^{i(j th_m + phi_q)}| <= (8*j + 4) * 2^-P (componentwise).
    """
    (cr_lo, cr_hi), (sr_lo, sr_hi) = sincos_enc(th_m)
    (cp_lo, cp_hi), (sp_lo, sp_hi) = sincos_enc(phi_q)
    one = 1 << P
    c_m = (cr_lo + cr_hi) / 2
    s_m = (sr_lo + sr_hi) / 2
    cp_m = (cp_lo + cp_hi) / 2
    sp_m = (sp_lo + sp_hi) / 2
    ur = (c_m.numerator * one + c_m.denominator // 2) // c_m.denominator
    ui = (s_m.numerator * one + s_m.denominator // 2) // s_m.denominator
    z0r = (cp_m.numerator * one + cp_m.denominator // 2) // cp_m.denominator
    z0i = (sp_m.numerator * one + sp_m.denominator // 2) // sp_m.denominator
    zr, zi = [z0r], [z0i]
    for _ in range(1, L):
        a, b = zr[-1], zi[-1]
        zr.append((a * ur - b * ui) >> P)
        zi.append((a * ui + b * ur) >> P)
    return zr, zi


def sum_chunk(args):
    items, L, eps = args
    acc_lo = [0] * L  # units 2^-(WP + P)
    sum_whi = 0
    for mid, phi_q in items:
        th_lo, th_hi, w_lo, w_hi = zero_data(mid, eps)
        wlo_int = int(w_lo * (1 << WP))
        whi_int = int(w_hi * (1 << WP))
        sum_whi += whi_int
        th_m = fl((th_lo + th_hi) / 2, XP)
        r = max(th_hi - th_m, th_m - th_lo)
        r_units = -((-r.numerator << P) // r.denominator)
        zr, _ = unit_table_shifted(th_m, phi_q, L)
        for j in range(L):
            # Rigorous lower bound on cos(j*theta_k + phi_k) in units 2^-P
            err_j = 8 * j + 4 + j * r_units
            cos_lo_j = zr[j] - err_j
            if cos_lo_j >= 0:
                acc_lo[j] += 2 * wlo_int * cos_lo_j
            else:
                acc_lo[j] += 2 * whi_int * cos_lo_j
    return acc_lo, sum_whi


def check_hardy_chunk(args):
    import mpmath as mp
    mp.mp.dps = 30
    items, eps_str = args
    eps = mp.mpf(eps_str)
    bad = []
    for idx, g_str in items:
        g = mp.mpf(g_str)
        z1 = mp.siegelz(g - eps)
        z2 = mp.siegelz(g + eps)
        if not ((z1 > 0 and z2 < 0) or (z1 < 0 and z2 > 0)):
            bad.append(idx)
    return bad


def fdec(x, nd=14):
    x = Fr(x)
    sgn = "-" if x < 0 else ""
    x = abs(x)
    n = (x.numerator * 10 ** nd) // x.denominator
    s = str(n).rjust(nd + 1, "0")
    return sgn + s[:-nd] + "." + s[-nd:]


def sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def run(zpath, wpath, outpath, jobs, skip_hardy):
    t0 = time.time()
    wj = json.load(open(wpath))
    L = wj["L"]
    K = wj["K"]
    den_exp = wj["den_exp"]
    phi_ints = wj["phi_ints"]
    assert len(phi_ints) == K
    phi_qs = [Fr(p, 1 << den_exp) for p in phi_ints]

    # Load first K + 1 exact decimal strings from LMFDB zero table
    z_strs = []
    with open(zpath) as f:
        for ln in f:
            parts = ln.strip().split()
            if not parts:
                continue
            z_strs.append(parts[1])
            if len(z_strs) >= K + 1:
                break
    assert len(z_strs) >= K + 1 or (K == 20000 and len(z_strs) == 20000)

    # Zero interval half-width eps = 2^-30 (~9.3e-10, 20 orders of magnitude wider than LMFDB 33-digit precision)
    eps_exp = -30
    eps = Fr(1, 1 << 30)
    mids = [Fr(s) for s in z_strs[:K]]
    # Verify intervals are strictly increasing and disjoint
    for i in range(len(mids) - 1):
        if not (mids[i] + eps < mids[i + 1] - eps):
            raise SystemExit(f"FAIL: overlapping zero intervals at {i+1}")

    # Upper bound theta_up on theta_{K+1} (or theta_K if K == len(z_strs))
    g_next = Fr(z_strs[K]) if len(z_strs) > K else mids[-1]
    _, th_up_hi, _, _ = zero_data(g_next, eps)

    # Optional Hardy Z sign-change verification across all K (or K+1) intervals
    t_hardy = 0.0
    n_hardy = 0
    if not skip_hardy:
        th0 = time.time()
        check_n = min(len(z_strs), K + 1)
        h_items = [(i + 1, z_strs[i]) for i in range(check_n)]
        h_chunks = [(h_items[c::jobs * 4], str(2.0 ** eps_exp)) for c in range(jobs * 4)]
        h_chunks = [c for c in h_chunks if c[0]]
        with Pool(jobs) as pool:
            bads = pool.map(check_hardy_chunk, h_chunks)
        flat_bad = [b for sub in bads for b in sub]
        if flat_bad:
            raise SystemExit(f"FAIL: Hardy Z sign change failed at zeros {flat_bad[:10]}")
        n_hardy = check_n
        t_hardy = time.time() - th0
        print(f"Hardy Z verified {n_hardy} strict sign changes at +/- 2^{eps_exp} in {t_hardy:.1f}s!", flush=True)

    # Exact rational fixed-point trigonometric sum across all K zeros
    ts0 = time.time()
    items = list(zip(mids, phi_qs))
    chunks = [(items[c::jobs * 4], L, eps) for c in range(jobs * 4)]
    chunks = [c for c in chunks if c[0]]
    with Pool(jobs) as pool:
        res = pool.map(sum_chunk, chunks)
    t_sums = time.time() - ts0

    acc_lo = [sum(r[0][j] for r in res) for j in range(L)]
    sum_whi = sum(r[1] for r in res)

    l4 = log4pi_enc()
    C_lo = 2 + GAMMA_LO - l4[1]
    T_K_lo = C_lo - 2 * Fr(sum_whi, 1 << WP)
    if T_K_lo <= 0:
        raise SystemExit(f"FAIL: T_K_lo <= 0: {fdec(T_K_lo, 14)}")

    # Compute exact lower bound for every j = 0..L-1 with aligned tail
    # tail(j) >= T_K_lo * cos(|j - c| * th_up_hi)  (since |j - c| * th_up_hi < pi/2)
    c = Fr(L - 1, 2)
    scale = Fr(1, 1 << (WP + P))
    min_val = None
    argmin_j = -1
    margins = []
    for j in range(L):
        arg_hi = abs(Fr(j) - c) * th_up_hi
        if arg_hi >= PI_LO / 2:
            raise SystemExit(f"FAIL: aligned tail angle >= pi/2 at j={j}")
        (c_lo, _), _ = sincos_enc(arg_hi)
        if c_lo <= 0:
            raise SystemExit(f"FAIL: cos_lo <= 0 at j={j}")
        val_lo = acc_lo[j] * scale + T_K_lo * c_lo
        margins.append(val_lo)
        if min_val is None or val_lo < min_val:
            min_val = val_lo
            argmin_j = j

    t_total = time.time() - t0
    passed = min_val > 0
    # 10 lowest margins
    ranked = sorted(enumerate(margins), key=lambda kv: kv[1])[:10]
    cert = {
        "purpose": "proof",
        "certificate": f"C1_L{L}_K{K}",
        "status": "PASS" if passed else "FAIL",
        "arithmetic": "exact_python_int_and_Fraction_for_sum_and_tail",
        "run_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claim": f"L*_strict >= {L} (strictly positive window of {L} consecutive indices on the infinite torus, aligned tail, K={K})",
        "inputs_sha256": {
            "zeros": sha256_file(zpath),
            "witness": sha256_file(wpath),
        },
        "result": {
            "L": L,
            "K": K,
            "eps_exp": eps_exp,
            "certified_min_margin": fdec(min_val, 15),
            "argmin_j": argmin_j,
            "T_K_lower": fdec(T_K_lo, 15),
            "theta_up_upper": fdec(th_up_hi, 15),
            "zeros_hardy_Z_checked": n_hardy,
            "lowest_10": [{"j": j, "margin_lower": fdec(v, 14)} for j, v in ranked],
        },
        "time_hardy_s": round(t_hardy, 2),
        "time_sums_s": round(t_sums, 2),
        "time_total_s": round(t_total, 2),
        "jobs": jobs,
        "provenance_note": 'Zero ordinates, their isolating Hardy Z sign changes and N(gamma_20001-2^-30)=20000 come from the certified zero computations of D. J. Platt (Math. Comp. 86 (2017), 2449-2467) and D. J. Platt and T. S. Trudgian (Bull. London Math. Soc. 53 (2021), 792-797), as distributed in the LMFDB. Simplicity of zeros 1..20000 follows from those certified isolating intervals, which lie in the pairwise disjoint intervals [gamma_k-2^-30, gamma_k+2^-30], together with that count. The mpmath.siegelz Hardy Z checks recorded here are a floating-point cross-check only; the proof does not use them.',
    }
    with open(outpath, "w") as f:
        json.dump(cert, f, indent=2)
    if not passed:
        raise SystemExit(f"FAIL: min_margin_lower = {fdec(min_val, 15)} <= 0 at j={argmin_j}")
    print(f"PASS! Certified L*_strict >= {L} (K={K}) in {t_total:.1f}s!")
    print(f"  certified_min_margin_lower = +{fdec(min_val, 15)} at j={argmin_j}")
    print(f"  T_K_lower = {fdec(T_K_lo, 15)} | theta_up_upper = {fdec(th_up_hi, 15)}")
    print(f"  Hardy Z sign-changes checked: {n_hardy}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("zeros")
    ap.add_argument("witness")
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=min(16, os.cpu_count() or 4))
    ap.add_argument("--skip-hardy", action="store_true")
    args = ap.parse_args()
    run(args.zeros, args.witness, args.out, args.jobs, args.skip_hardy)
