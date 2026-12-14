#!/usr/bin/env python3
"""Independent Arb cross-check of certificate C1 (Theorem T4, window of length 590).

The certificate script certify_c1_L590.py bounds every
    M_j = sum_{k<=K} a_k cos(j theta_k + y_k) + T_K^- cos(|j - kappa| theta_up),  j = 0..589,
from below with its own fixed-point integer and Fraction code. This script recomputes the
same lower bounds with Arb ball arithmetic (python-flint), sharing no arithmetic code with
the certificate. Inputs are the same LMFDB zero table and witness phases.

  gamma_k   = ball(LMFDB decimal, radius 2^-30)        (k = 1..K, and gamma_{K+1})
  theta_k   = 2 atan(1 / (2 gamma_k)),  w_k = 1 / (1/4 + gamma_k^2),  a_k = 2 w_k
  y_k       = phi_int_k / 2^den_exp (exact)
  C         = 2 + gamma_E - log(4 pi)   (sum of all a_k under RH)
  T_K       = C - sum_{k<=K} a_k        (ball; its lower end is T_K^-)
  theta_up  = upper end of the ball 2 atan(1 / (2 (gamma_{K+1} - 2^-30)))
  kappa     = (L - 1) / 2

PASS when the lower end of every M_j ball is positive and, on the certificate's ten
lowest indices and at the minimum, the Arb lower bound is within 1e-9 of the certified
one. Near ties (j = 508 and 509 differ by 2e-13 in the certificate) may swap the argmin.

Run: python3 arb_crosscheck_c1_L590.py ZEROS WITNESS CERT_JSON [--prec 128] [--jobs 16] --json OUT
"""
import argparse
import json
import os
import time
from multiprocessing import Pool

import flint
from flint import arb, ctx


def chunk_sums(args):
    items, L, prec, den_exp = args
    ctx.prec = prec
    eps = arb(0, arb(2) ** -30)
    acc = [arb(0)] * L
    sum_a = arb(0)
    scale = arb(2) ** -den_exp
    for g_str, phi_int in items:
        g = arb(g_str) + eps
        th = 2 * (1 / (2 * g)).atan()
        a = 2 / (arb(1) / 4 + g * g)
        y = arb(phi_int) * scale
        sum_a += a
        for j in range(L):
            acc[j] += a * (j * th + y).cos()
    return [(x.mid().str(40, radius=False), x.rad().str(10, radius=False)) for x in acc], \
        (sum_a.mid().str(40, radius=False), sum_a.rad().str(10, radius=False))


def ball(pair):
    return arb(pair[0], pair[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zeros")
    ap.add_argument("witness")
    ap.add_argument("cert")
    ap.add_argument("--prec", type=int, default=128)
    ap.add_argument("--jobs", type=int, default=min(16, os.cpu_count() or 4))
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    t0 = time.time()
    ctx.prec = a.prec
    wj = json.load(open(a.witness))
    L, K, den_exp, phis = wj["L"], wj["K"], wj["den_exp"], wj["phi_ints"]
    assert len(phis) == K
    zs = []
    with open(a.zeros) as f:
        for ln in f:
            p = ln.split()
            if p:
                zs.append(p[1])
            if len(zs) >= K + 1:
                break
    assert len(zs) == K + 1
    items = list(zip(zs[:K], phis))
    n_chunks = a.jobs * 4
    chunks = [(items[c::n_chunks], L, a.prec, den_exp) for c in range(n_chunks)]
    with Pool(a.jobs) as pool:
        res = pool.map(chunk_sums, chunks)
    ctx.prec = a.prec
    S = [arb(0)] * L
    sum_a = arb(0)
    for acc, sa in res:
        sum_a += ball(sa)
        for j in range(L):
            S[j] += ball(acc[j])
    C = 2 + arb.const_euler() - (4 * arb.pi()).log()
    T = C - sum_a
    T_lo = arb(T.lower())
    g_next = arb(zs[K]) - arb(2) ** -30
    th_up = arb((2 * (1 / (2 * g_next)).atan()).upper())
    kappa = arb(L - 1) / 2
    lows = []
    for j in range(L):
        arg = abs(arb(j) - kappa) * th_up
        assert arg.upper() < arb.pi().lower() / 2
        M = S[j] + T_lo * arg.cos()
        lows.append(float(M.lower()))
    jmin = min(range(L), key=lambda j: lows[j])
    passed = all(v > 0 for v in lows)
    cert = json.load(open(a.cert))["result"]
    # Both scripts give lower bounds for the same M_j, so on the certificate's ten lowest
    # indices the Arb bound must be close to the certified one (within TOL) and the overall
    # minima must be close; the exact argmin may differ between near ties.
    TOL = 1e-9
    rows = []
    for e in cert["lowest_10"]:
        j = e["j"]
        rows.append({"j": j, "certificate": e["margin_lower"], "arb_lower": "%.6e" % lows[j],
                     "close": abs(lows[j] - float(e["margin_lower"])) < TOL})
    agree = (all(r["close"] for r in rows)
             and abs(lows[jmin] - float(cert["certified_min_margin"])) < TOL
             and (float(cert["certified_min_margin"]) > 0) == passed)
    out = {
        "purpose": "independent Arb cross-check of the C1 certificate; the proof rests on the C1 certificate itself",
        "crosscheck_of": "C1_L590_K20000 (certify_c1_L590.py)",
        "status": "PASS" if passed and agree else "FAIL",
        "arithmetic": "Arb ball arithmetic (python-flint)",
        "python_flint": flint.__version__,
        "prec_bits": a.prec,
        "L": L,
        "K": K,
        "min_lower": "%.6e" % lows[jmin],
        "argmin_j": jmin,
        "certificate_argmin_j": cert["argmin_j"],
        "certificate_min_margin": cert["certified_min_margin"],
        "T_K_lower": "%.9e" % float(T.lower()),
        "tolerance": TOL,
        "lowest_10_compared": rows,
        "agrees_with_certificate": agree,
        "seconds": round(time.time() - t0, 1),
    }
    with open(a.json, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    if out["status"] != "PASS":
        raise SystemExit("FAIL")


if __name__ == "__main__":
    main()
