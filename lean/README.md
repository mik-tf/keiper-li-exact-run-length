# Lean 4 development

A Lean 4 development checking only the logical assembly of the main theorem T1 of the paper (the longest sign run is exactly 590) over an abstract linearly ordered field (class `OF`, with the rationals as an instance) and an abstract cosine symbol `cs`. The exact rational certificates, RH, and zero-data bounds are supplied as named structure hypotheses (`Cert591`, `CosFacts`, `Witness`), while the actual numerical proofs rest on the exact rational Python certificates (`code/`) and independent Arb cross-check. Lean v4.36.0 (see `lean-toolchain`), core library only, no Mathlib. No `sorry`, no `native_decide`, no new `axiom`.

## Build and check

```
lake build
lake env leanchecker KeiperLiRun KeiperLiRun.Basic KeiperLiRun.WeakDuality KeiperLiRun.CircleCover KeiperLiRun.AlignedTail KeiperLiRun.Assembly KeiperLiRun.AxiomCheck
```

`lake build` compiles everything in seconds on a build host. Building `KeiperLiRun.AxiomCheck` (it is not imported by the root module, so build it with `lake build KeiperLiRun.AxiomCheck`) prints the axioms of every headline theorem: only `propext`, `Classical.choice` and `Quot.sound`. `leanchecker` replays the compiled proofs in an independent kernel.

## Files

- `KeiperLiRun/Basic.lean`: the class `OF` of ordered fields, its instance for `Rat`, finite sums `sumTo` and their lemmas.
- `KeiperLiRun/WeakDuality.lean`: the window values `Fv` and dual values `Gv`, the exchange identity (`dual_identity`), weak duality (`weak_duality`), the exclusion with per-zero bounds U_k (`dual_exclusion`) and the shape of the weighted bound lemma T2 (`t2_exclusion`).
- `KeiperLiRun/CircleCover.lean`: membership in a list of arcs, the chain test for a cover of an interval and its soundness (`chain_sound`), shifted arcs, and the rational checker with its soundness (`cover_of_check`).
- `KeiperLiRun/AlignedTail.lean`: the structure `CosFacts` and the aligned-tail bound: sum of a_k cos(d theta_k) >= (sum of a_k) cos(|d| thetaUp) when |d| thetaUp <= Pi (`tail_term`, `tail_sum`).
- `KeiperLiRun/Assembly.lean`: the window sum `Fwin`, the structures `Cert591` and `Witness`, the phase shift (`shift_phase`), the exclusion of length 591 (`no_window_591`), the witness of length 590 (`witness_590`) and the final statement (`L_star`): a phase vector with F_x(j) > 0 for all j < L exists if and only if L <= 590.
- `KeiperLiRun/AxiomCheck.lean`: `#print axioms` for every headline theorem.

## What is assumed

- `Cert591` carries, as named fields: `per` (cs is periodic under each shift offset), `cover` (every value of the first phase is moved into one of the arcs by some offset) and `dual` (on each arc, non-negative dual weights and bounds U_k with negative sum exist). This is where the two-phase conditioning, the Taylor bound over slabs and the exact rational certificate C2 of the paper enter; none of them is re-checked in Lean.
- `CosFacts` carries the evenness of the cosine (`even`) and its monotonicity on [0, Pi] (`anti`).
- `Witness` carries the window parameters, the frequency bounds of the tail and the certified head margin of C1 (`margin`).
- RH, the zero data (Z1) and (Z2), the Hardy Z checks, the interval arithmetic, the certificate files and the step to the longest run of c_n under the linear independence hypothesis are not formalized.
