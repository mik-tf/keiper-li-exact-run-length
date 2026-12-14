#!/usr/bin/env python3
"""Exact Rational Interval Arithmetic Certifier for Hybrid 1-Phase + 2-Phase Dual (L=591).

Arithmetic: Python integers and fractions.Fraction only. Zero floating-point numbers in
any decision, zero third-party libraries. Reuses the exact rational transcendental
enclosures and fixed-point unit-circle tables of an earlier certifier, certify_c6.py.

Theorem certified (conditional on RH and part (a) of z2000.json):
  Every window of L = 591 consecutive indices of Keiper-Li second differences c_n
  contains a strictly negative entry and a strictly positive entry. Hence:
      L_RH <= L*_strict <= L*_closed <= 590.

Usage:
  python3 certify_2phase_L591.py z2000.json vectors_2phase_L591.json cert_2phase_L591.json [--jobs 16]
"""
import argparse
import datetime
import hashlib
import json
import os
import time
from fractions import Fraction as Fr
from math import isqrt
from multiprocessing import Pool

XP = 170
P = 160
WP = 150
TINY = Fr(1, 2 ** 90)

# Euler-Mascheroni constant gamma_E, 37 decimals, outward enclosure with 1e-33 slack
GAMMA_LO = Fr(5772156649015328606065120900824024, 10 ** 34)
GAMMA_HI = GAMMA_LO + Fr(1, 10 ** 33)


def fl(x, p):
    return Fr((x.numerator << p) // x.denominator, 1 << p)


def cl(x, p):
    return -fl(-x, p)


def atan_enc(x):
    """Enclosure (lo, hi) of arctan(x) for exact Fraction x in [0, 1/2]."""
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
assert 4 * (PI_HI - PI_LO) < TINY, "pi enclosure too wide for TINY"


def atan01_enc(t):
    if t <= Fr(1, 2):
        return atan_enc(t)
    u = (1 - t) / (1 + t)
    ul, uh = atan_enc(u)
    return PI_LO / 4 - uh, PI_HI / 4 - ul


def atan2_enc(y, x):
    """Arg of nonzero Gaussian rational x + i*y in (-pi, pi]."""
    ax, ay = abs(x), abs(y)
    assert ax or ay
    if ay <= ax:
        a = atan01_enc(Fr(ay) / Fr(ax))
    else:
        b = atan01_enc(Fr(ax) / Fr(ay))
        a = (PI_LO / 2 - b[1], PI_HI / 2 - b[0])
    if x > 0 and y >= 0:
        return a
    if x <= 0 and y >= 0:
        return (PI_LO - a[1], PI_HI - a[0])
    if x < 0 and y < 0:
        return (-(PI_HI - a[0]), -(PI_LO - a[1]))
    return (-a[1], -a[0])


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


def sincos_enc(x):
    """Exact rational enclosure ((c_lo, c_hi), (s_lo, s_hi)) of (cos x, sin x) for any Fraction x."""
    # Reduce x via power-of-two halving: |t| <= 1/2, then double angle using exact interval arithmetic.
    k = 0
    t = Fr(x)
    while abs(t) > Fr(1, 2):
        t /= 2
        k += 1
    # Alternating Taylor series for cos(t) and sin(t) since |t| <= 1/2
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
        # cos(2a) = c^2 - s^2, sin(2a) = 2*s*c
        c2_lo, c2_hi = iv_sq(c_lo, c_hi)
        s2_lo, s2_hi = iv_sq(s_lo, s_hi)
        sc_lo, sc_hi = iv_mul(s_lo, s_hi, c_lo, c_hi)
        c_lo = fl(max(Fr(-1), c2_lo - s2_hi), XP)
        c_hi = cl(min(Fr(1), c2_hi - s2_lo), XP)
        s_lo = fl(max(Fr(-1), 2 * sc_lo), XP)
        s_hi = cl(min(Fr(1), 2 * sc_hi), XP)
    return (c_lo, c_hi), (s_lo, s_hi)


def iv_mul(a_lo, a_hi, b_lo, b_hi):
    p = (a_lo * b_lo, a_lo * b_hi, a_hi * b_lo, a_hi * b_hi)
    return min(p), max(p)


def iv_sq(a_lo, a_hi):
    if a_lo <= 0 <= a_hi:
        return Fr(0), max(a_lo * a_lo, a_hi * a_hi)
    return min(a_lo * a_lo, a_hi * a_hi), max(a_lo * a_lo, a_hi * a_hi)


def load_zeros(path):
    z = json.load(open(path))
    eps = Fr(2) ** z["eps_exp"]
    out = []
    for mm, me, rm, re_ in z["gamma_mid_man_exp_rad_man_exp"]:
        mid = Fr(mm) * Fr(2) ** me
        rad = abs(Fr(rm) * Fr(2) ** re_)
        out.append((mid, eps + rad))
    return out, z


def zero_data(mid, e):
    glo, ghi = mid - e, mid + e
    assert glo > 1
    th_lo = fl(2 * atan_enc(1 / (2 * ghi))[0], XP)
    th_hi = cl(2 * atan_enc(1 / (2 * glo))[1], XP)
    w_hi = cl(1 / (Fr(1, 4) + glo * glo), WP)
    w_lo = fl(1 / (Fr(1, 4) + ghi * ghi), WP)
    return th_lo, th_hi, w_lo, w_hi


def unit_table(th_m, L):
    t2 = th_m * th_m
    c, s = Fr(0), Fr(0)
    term_c, term_s = Fr(1), th_m
    n = 0
    tol = Fr(1, 2 ** (P + 10))
    while True:
        c += term_c if n % 2 == 0 else -term_c
        s += term_s if n % 2 == 0 else -term_s
        term_c = term_c * t2 / ((2 * n + 1) * (2 * n + 2))
        term_s = term_s * t2 / ((2 * n + 2) * (2 * n + 3))
        n += 1
        if term_c < tol and term_s < tol:
            break
    one = 1 << P
    ur = (c.numerator * one + c.denominator // 2) // c.denominator
    ui = (s.numerator * one + s.denominator // 2) // s.denominator
    zr, zi = [one], [0]
    for _ in range(1, L):
        a, b = zr[-1], zi[-1]
        zr.append((a * ur - b * ui) >> P)
        zi.append((a * ui + b * ur) >> P)
    return zr, zi


def process_chunk(args):
    idxs, zeros, nz, jsum, L = args
    sum_wlo = 0
    nvec = len(nz)
    hacc = [0] * nvec
    z0_data = None
    z1_data = None
    for k in idxs:
        mid, e = zeros[k]
        th_lo, th_hi, w_lo, w_hi = zero_data(mid, e)
        wlo_int = int(w_lo * (1 << WP))
        whi_int = int(w_hi * (1 << WP))
        sum_wlo += wlo_int
        th_m = fl((th_lo + th_hi) / 2, XP)
        r = max(th_hi - th_m, th_m - th_lo)
        r_units = -((-r.numerator << P) // r.denominator)
        zr, zi = unit_table(th_m, L)
        for i in range(nvec):
            br = sum(b * zr[j] for j, b in nz[i])
            bi = sum(b * zi[j] for j, b in nz[i])
            err = jsum[i] * (8 + r_units)
            if k == 0:
                if z0_data is None:
                    z0_data = {}
                z0_data[i] = (br, bi, err, wlo_int, whi_int)
            elif k == 1:
                if z1_data is None:
                    z1_data = {}
                z1_data[i] = (br, bi, err, wlo_int, whi_int)
            else:
                up = isqrt(br * br + bi * bi) + 1 + err
                hacc[i] += 2 * whi_int * up
    return sum_wlo, hacc, z0_data, z1_data


def check_circle_cover(arcs, period):
    """Exact rational check that open arcs (lo, hi) mod period strictly cover [0, period]."""
    if not arcs:
        return False, [], None, Fr(0)
    shifts = []
    for (l, r, tag) in arcs:
        if r - l >= period + 2 * TINY:
            return True, [tag], r - l - period, None
        for m in (-2, -1, 0, 1, 2):
            shifts.append((l + m * period, r + m * period, tag))
    cur = Fr(0)
    prev_r = None
    chain = []
    min_ov = None
    while cur <= period:
        cand = [s for s in shifts if s[0] < cur < s[1]]
        if not cand:
            return False, chain, min_ov, cur
        best = max(cand, key=lambda s: s[1])
        if prev_r is not None:
            ov = prev_r - best[0]
            min_ov = ov if min_ov is None else min(min_ov, ov)
        chain.append(best[2])
        prev_r = best[1]
        if prev_r > period:
            return True, chain, (min_ov if min_ov is not None else period), None
        cur = prev_r - TINY
        if cur <= best[0]:
            return False, chain, min_ov, prev_r
    return True, chain, min_ov, None


def sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def fdec(x, nd=12):
    x = Fr(x)
    sgn = "-" if x < 0 else ""
    x = abs(x)
    n = (x.numerator * 10 ** nd) // x.denominator
    s = str(n).rjust(nd + 1, "0")
    return sgn + s[:-nd] + "." + s[-nd:]


def run(zpath, vpath, outpath, jobs):
    t0 = time.time()
    zeros, _ = load_zeros(zpath)
    K = len(zeros)
    if K != 2000:
        raise SystemExit(f"REFUSED: need K=2000 zeros, got {K}")
    vj = json.load(open(vpath))
    L = vj["L"]
    den_exp = vj["den_exp"]
    if den_exp != 50:
        raise SystemExit(f"REFUSED: den_exp={den_exp} != 50")

    # Flatten all vectors (phase1 first, then all phase2 slab vectors)
    all_vecs = []
    p1_indices = []
    for entry in vj["phase1"]:
        a = entry["a"]
        if len(a) != L or min(a) < 0 or sum(a) <= 0:
            raise SystemExit("REFUSED: invalid phase1 vector")
        p1_indices.append((len(all_vecs), entry["idx"]))
        all_vecs.append(a)

    slab_specs = []
    for s_i, slab in enumerate(vj["phase2_slabs"]):
        # Exact dyadic slab bounds (parsed via Fraction(str(...)) with outward rounding to 2^-40)
        l1_q = fl(Fr(str(slab["l1"])), 40)
        r1_q = cl(Fr(str(slab["r1"])), 40)
        if not (r1_q > l1_q + 4 * TINY):
            raise SystemExit(f"REFUSED: degenerate slab {s_i}")
        v_ids = []
        for ve in slab["vecs"]:
            a = ve["a"]
            if len(a) != L or min(a) < 0 or sum(a) <= 0:
                raise SystemExit(f"REFUSED: invalid phase2 vector in slab {s_i}")
            v_ids.append((len(all_vecs), ve["k2"]))
            all_vecs.append(a)
        slab_specs.append((s_i, l1_q, r1_q, v_ids))

    nvec = len(all_vecs)
    nz = [[(j, b) for j, b in enumerate(a) if b] for a in all_vecs]
    jsum = [sum(j * b for j, b in n) for n in nz]
    S = [Fr(sum(a), 1 << 50) for a in all_vecs]

    l4 = log4pi_enc()
    C_up = 2 + GAMMA_HI - l4[0]

    # Parallel evaluation of k = 0..1999 across all vectors
    chunks = [[0], [1]] + [list(range(2 + c, K, jobs * 4)) for c in range(jobs * 4)]
    chunks = [c for c in chunks if c]
    tasks = [(c, zeros, nz, jsum, L) for c in chunks]
    with Pool(jobs) as pool:
        res = pool.map(process_chunk, tasks, chunksize=1)
    t_sums = time.time() - t0

    sum_wlo = sum(r[0] for r in res)
    z0_map = [r[2] for r in res if r[2] is not None][0]
    z1_map = [r[3] for r in res if r[3] is not None][0]
    W_up = C_up - 2 * Fr(sum_wlo, 1 << WP)
    if not (0 < W_up < Fr(1, 1000)):
        raise SystemExit(f"REFUSED: W_up implausible: {float(W_up)}")

    H_ge3 = [sum(r[1][i] for r in res) for i in range(nvec)]
    scale = Fr(1, 1 << (WP + P + 50))
    unit = Fr(1, 1 << (P + 50))
    P2 = 2 * PI_HI

    # ------------------------------------------------------------------ Layer 1 (1-phase x1 arcs)
    x1_cover_arcs = []
    p1_report = []
    max_rho1 = Fr(0)
    for vid, orig_idx in p1_indices:
        br0, bi0, err0, w1lo, w1hi = z0_map[vid]
        br1, bi1, err1, w2lo, w2hi = z1_map[vid]
        up1 = isqrt(br1 * br1 + bi1 * bi1) + 1 + err1
        H1 = (H_ge3[vid] + 2 * w2hi * up1) * scale + W_up * S[vid]
        err0q = err0 * unit
        mod1_lo = Fr(isqrt(br0 * br0 + bi0 * bi0)) * unit - err0q
        if mod1_lo <= 0:
            raise SystemExit(f"FAIL: phase1 vec {orig_idx} |B1|_lo <= 0")
        rho1_up = cl(H1 / (2 * Fr(w1lo, 1 << WP) * mod1_lo), 100)
        if rho1_up >= 1:
            raise SystemExit(f"FAIL: phase1 vec {orig_idx} rho1_up={fdec(rho1_up, 10)} >= 1")
        max_rho1 = max(max_rho1, rho1_up)
        al, ah = atan2_enc(Fr(bi0), Fr(br0))
        s_up = cl(err0q / mod1_lo, 100)
        delta = 2 * s_up
        phi_lo, phi_hi = -ah - PI_HI, -al - PI_LO
        s2 = 1 - rho1_up * rho1_up
        sq_lo = Fr(isqrt((s2.numerator << (2 * XP)) // s2.denominator), 1 << XP)
        a_lo = atan2_enc(sq_lo, rho1_up)[0]
        left = phi_hi + delta - a_lo + TINY
        right = phi_lo - delta + a_lo - TINY
        if right <= left:
            raise SystemExit(f"FAIL: phase1 vec {orig_idx} empty arc")
        x1_cover_arcs.append((left, right, f"p1:{orig_idx}"))
        p1_report.append({"idx": orig_idx, "rho1_upper": fdec(rho1_up, 12), "arc_lo": fdec(left, 10), "arc_hi": fdec(right, 10)})

    # ------------------------------------------------------------------ Layer 2 (2-phase slabs)
    slab_reports = []
    global_max_rho2 = Fr(-10)
    min_x2_overlap = None
    for s_i, l1_q, r1_q, v_ids in slab_specs:
        c1 = (l1_q + r1_q) / 2
        h1 = (r1_q - l1_q) / 2
        # h1 <= 1 gives 1 - h1^2/2 > 0, needed for the cos(delta) enclosure below
        assert h1 <= 1, f"slab {s_i} half-width h1 > 1"
        (cs_lo, cs_hi), (sn_lo, sn_hi) = sincos_enc(c1)
        x2_arcs = []
        slab_max_rho2 = Fr(-10)
        for vid, k2 in v_ids:
            br0, bi0, err0, w1lo, w1hi = z0_map[vid]
            br1, bi1, err1, w2lo, w2hi = z1_map[vid]
            # Exact interval enclosure of B1 = (br0 +/- err0) * unit + i*(bi0 +/- err0) * unit
            b1r_lo = (br0 - err0) * unit
            b1r_hi = (br0 + err0) * unit
            b1i_lo = (bi0 - err0) * unit
            b1i_hi = (bi0 + err0) * unit
            # u1 = cs * b1r - sn * b1i, v1 = sn * b1r + cs * b1i
            p1_lo, p1_hi = iv_mul(cs_lo, cs_hi, b1r_lo, b1r_hi)
            p2_lo, p2_hi = iv_mul(sn_lo, sn_hi, b1i_lo, b1i_hi)
            u1_lo, u1_hi = p1_lo - p2_hi, p1_hi - p2_lo
            q1_lo, q1_hi = iv_mul(sn_lo, sn_hi, b1r_lo, b1r_hi)
            q2_lo, q2_hi = iv_mul(cs_lo, cs_hi, b1i_lo, b1i_hi)
            v1_lo, v1_hi = q1_lo + q2_lo, q1_hi + q2_hi

            # For every |delta| <= h1: |cos(delta) - 1| <= h1^2 / 2, |sin(delta)| <= h1
            # Re(e^{i(c1+delta)} B1) = u1 * cos(delta) - v1 * sin(delta)
            # <= u1_hi + abs(u1_hi) * (h1^2 / 2) + max(|v1_lo|, |v1_hi|) * h1
            R1_up = u1_hi + abs(u1_hi) * (h1 * h1 / 2) + max(abs(v1_lo), abs(v1_hi)) * h1
            w1_use = Fr(w1lo, 1 << WP) if R1_up < 0 else Fr(w1hi, 1 << WP)
            U1_up = 2 * w1_use * R1_up

            H2 = U1_up + H_ge3[vid] * scale + W_up * S[vid]
            err1q = err1 * unit
            mod2_mid_lo = Fr(isqrt(br1 * br1 + bi1 * bi1)) * unit
            mod2_mid_hi = Fr(isqrt(br1 * br1 + bi1 * bi1) + 1) * unit
            mod2_lo = mod2_mid_lo - err1q
            mod2_hi = mod2_mid_hi + err1q
            if mod2_lo <= 0:
                raise SystemExit(f"FAIL: slab {s_i} vec {k2} |B2|_lo <= 0")

            if H2 >= 0:
                rho2_up = cl(H2 / (2 * Fr(w2lo, 1 << WP) * mod2_lo), 100)
            else:
                # Conservative: divide negative H2 by UPPER bound on 2*w2*|B2|
                rho2_up = cl(H2 / (2 * Fr(w2hi, 1 << WP) * mod2_hi), 100)

            if rho2_up >= 1:
                raise SystemExit(f"FAIL: slab {s_i} vec {k2} rho2_up={fdec(rho2_up, 10)} >= 1")
            slab_max_rho2 = max(slab_max_rho2, rho2_up)
            global_max_rho2 = max(global_max_rho2, rho2_up)

            if rho2_up <= -1:
                # Entire x2 circle covered by this single vector!
                x2_arcs.append((Fr(0), P2 + 4 * TINY, f"s{s_i}:k{k2}:full"))
            else:
                al2, ah2 = atan2_enc(Fr(bi1), Fr(br1))
                s2_up = cl(err1q / mod2_lo, 100)
                delta2 = 2 * s2_up
                phi2_lo, phi2_hi = -ah2 - PI_HI, -al2 - PI_LO
                one_m_r2 = 1 - rho2_up * rho2_up
                sq2_lo = Fr(isqrt((one_m_r2.numerator << (2 * XP)) // one_m_r2.denominator), 1 << XP)
                # arccos(rho) = atan2(sqrt(1-rho^2), rho) is increasing in y = sqrt(1-rho^2) when
                # rho >= 0 and DECREASING in y when rho < 0 (pi - atan(y/|rho|)); a lower
                # bound on arccos therefore needs sq2_lo (rho >= 0) or sq2_hi (rho < 0).
                sq2_hi = sq2_lo + Fr(1, 1 << XP)
                a2_lo = atan2_enc(sq2_hi if rho2_up < 0 else sq2_lo, rho2_up)[0]
                l2 = phi2_hi + delta2 - a2_lo + TINY
                r2 = phi2_lo - delta2 + a2_lo - TINY
                if r2 <= l2:
                    raise SystemExit(f"FAIL: slab {s_i} vec {k2} empty x2 arc")
                x2_arcs.append((l2, r2, f"s{s_i}:k{k2}"))

        ok2, chain2, ov2, gap2 = check_circle_cover(x2_arcs, P2)
        if not ok2:
            raise SystemExit(f"FAIL: slab {s_i} [{fdec(l1_q, 6)}, {fdec(r1_q, 6)}] x2 gap at {fdec(gap2, 8)}")
        min_x2_overlap = ov2 if min_x2_overlap is None else min(min_x2_overlap, ov2)
        # Interior open slab strictly excluded for all x2!
        x1_cover_arcs.append((l1_q + TINY, r1_q - TINY, f"slab:{s_i}"))
        slab_reports.append({
            "slab": s_i,
            "l1": fdec(l1_q, 10),
            "r1": fdec(r1_q, 10),
            "n_vecs": len(v_ids),
            "chain_len": len(chain2),
            "max_rho2_upper": fdec(slab_max_rho2, 12),
            "min_x2_overlap_rad": fdec(ov2, 10),
        })

    # ------------------------------------------------------------------ Global x1 circle cover
    ok1, chain1, ov1, gap1 = check_circle_cover(x1_cover_arcs, P2)
    if not ok1:
        raise SystemExit(f"FAIL: global x1 circle cover gap at {fdec(gap1, 10)}")

    t_total = time.time() - t0
    cert = {
        "purpose": "proof",
        "certificate": "C2_2PHASE_L591",
        "status": "PASS",
        "arithmetic": "exact_python_int_and_Fraction_only_zero_float",
        "run_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claim": f"Under RH and part (a) of z2000.json, every window of L={L} consecutive c_n has a negative and a positive entry, hence L_RH <= L*_strict <= L*_closed <= {L - 1}.",
        "inputs_sha256": {
            "zeros": sha256_file(zpath),
            "vectors": sha256_file(vpath),
        },
        "result": {
            "L": L,
            "K": K,
            "upper_bound_L_star": L - 1,
            "W_up": fdec(W_up, 15),
            "phase1_vectors": len(p1_indices),
            "phase1_max_rho_upper": fdec(max_rho1, 12),
            "phase2_slabs": len(slab_specs),
            "phase2_total_vectors": nvec - len(p1_indices),
            "phase2_max_rho_upper": fdec(global_max_rho2, 12),
            "min_x2_overlap_rad": fdec(min_x2_overlap, 10),
            "global_x1_chain_len": len(chain1),
            "global_x1_min_overlap_rad": fdec(ov1, 10),
            "total_vectors_checked": nvec,
        },
        "time_sums_s": round(t_sums, 3),
        "time_total_s": round(t_total, 3),
        "jobs": jobs,
        "slabs": slab_reports,
    }
    with open(outpath, "w") as f:
        json.dump(cert, f, indent=2)
    print(f"PASS! Certified L={L} impossible (L_RH <= L*_closed <= {L - 1}) in {t_total:.1f}s!")
    print(f"  W_up = {cert['result']['W_up']}")
    print(f"  Layer 1 (1-phase): {len(p1_indices)} vecs, max_rho1_up = {cert['result']['phase1_max_rho_upper']}")
    print(f"  Layer 2 (2-phase): {len(slab_specs)} slabs, {nvec - len(p1_indices)} vecs, max_rho2_up = {cert['result']['phase2_max_rho_upper']}, min_x2_ov = {cert['result']['min_x2_overlap_rad']} rad")
    print(f"  Global x1 cover: chain={len(chain1)}, min_x1_ov = {cert['result']['global_x1_min_overlap_rad']} rad")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("zeros")
    ap.add_argument("vectors")
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=min(16, os.cpu_count() or 4))
    args = ap.parse_args()
    run(args.zeros, args.vectors, args.out, args.jobs)
