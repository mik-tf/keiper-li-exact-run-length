import KeiperLiRun.Basic
import KeiperLiRun.WeakDuality
import KeiperLiRun.CircleCover
import KeiperLiRun.AlignedTail
/-!
Assembly. Window sum F_x(j) = sum_{k<m} a_k cos(j theta_k + x_k) on j < L.

Part A: the exclusion of run length 591 from a family of dual certificates plus a circle cover
of the first phase variable (periodic shifts allowed).
Part B: the witness of length 590 from the aligned tail and a certified head margin.
Part C: L* = 590.

Every numerical enclosure is a field of a structure, i.e. an explicit hypothesis. Nothing is
an axiom.
-/
namespace KeiperLiRun
variable {R : Type} [OF R]

/-- Window value F_x(j) for cosine `cs`, frequencies `θ`, weights `a`, phases `x`, `m` zeros. -/
def Fwin (cs : R → R) (a θ x : Nat → R) (m j : Nat) : R :=
  Fv a (fun k j => cs ((j : R) * θ k + x k)) m j

/-- Hypotheses for the exclusion of length 591 (certified enclosures, not axioms). -/
structure Cert591 (cs : R → R) (a θ : Nat → R) (m : Nat) (arcs : List (R × R)) (offs : List R) where
  per : ∀ o, o ∈ offs → ∀ t, cs (t + o) = cs t
  cover : ∀ x : R, ∃ o, o ∈ offs ∧ InArcs arcs (x + o)
  dual : ∀ ar, ar ∈ arcs → ∀ x : Nat → R, ar.1 < x 0 → x 0 < ar.2 →
    ∃ β U : Nat → R, (∀ j, j < 591 → 0 ≤ β j) ∧
      (∀ k, k < m → a k * Gv β (fun k j => cs ((j : R) * θ k + x k)) 591 k ≤ U k) ∧
      sumTo U m < 0

theorem shift_phase (cs : R → R) (a θ x : Nat → R) (m j : Nat) (o : R)
    (hper : ∀ t, cs (t + o) = cs t) :
    Fwin cs a θ (fun k => if k = 0 then x 0 + o else x k) m j = Fwin cs a θ x m j := by
  unfold Fwin Fv
  apply sumTo_congr
  intro k _
  by_cases hk : k = 0
  · subst hk
    simp only [ite_true]
    have := hper ((j : R) * θ 0 + x 0)
    have e : (j : R) * θ 0 + (x 0 + o) = (j : R) * θ 0 + x 0 + o := by grind
    rw [e, this]
  · simp [hk]

/-- Exclusion of 591: every phase assignment has a window index with a negative value. -/
theorem no_window_591 {cs : R → R} {a θ : Nat → R} {m : Nat} {arcs : List (R × R)}
    {offs : List R} (C : Cert591 cs a θ m arcs offs) (x : Nat → R) :
    ∃ j, j < 591 ∧ Fwin cs a θ x m j < 0 := by
  obtain ⟨o, ho, ar, har, h1, h2⟩ := C.cover (x 0)
  let x' : Nat → R := fun k => if k = 0 then x 0 + o else x k
  have hx0 : x' 0 = x 0 + o := by simp [x']
  obtain ⟨β, U, hβ, hU, hneg⟩ := C.dual ar har x' (by rw [hx0]; exact h1) (by rw [hx0]; exact h2)
  obtain ⟨j, hj, hF⟩ := dual_exclusion a β (fun k j => cs ((j : R) * θ k + x' k)) m 591 U hβ hU hneg
  refine ⟨j, hj, ?_⟩
  have := shift_phase cs a θ x m j o (C.per o ho)
  have e : Fwin cs a θ x' m j = Fv a (fun k j => cs ((j : R) * θ k + x' k)) m j := rfl
  grind

/-- Hypotheses for the aligned-tail witness. `K` head zeros, `r` tail zeros, window length `L`.
`κ + κ = L - 1`; tail frequencies lie in `[0, θup]`; `(L-1) θup ≤ 2 Pi`. -/
structure Witness {Pi : R} (C : CosFacts R Pi) (a θ : Nat → R) (K r L : Nat) (θup κ : R)
    (xh : Nat → R) where
  hκ : κ + κ = ((L - 1 : Nat) : R)
  hup : ((L - 1 : Nat) : R) * θup ≤ Pi + Pi
  hθ : ∀ k, k < r → 0 ≤ θ (K + k) ∧ θ (K + k) ≤ θup
  hθ0 : 0 ≤ θup
  ha : ∀ k, k < r → 0 ≤ a (K + k)
  margin : ∀ j, j < L →
    0 < sumTo (fun k => a k * C.cs ((j : R) * θ k + xh k)) K
        + sumTo (fun k => a (K + k)) r * C.cs (absR ((j : R) - κ) * θup)

theorem window_arg_bound {Pi : R} (L : Nat) (θup κ : R) (j : Nat) (hj : j < L)
    (hκ : κ + κ = ((L - 1 : Nat) : R)) (hup : ((L - 1 : Nat) : R) * θup ≤ Pi + Pi)
    (hθ0 : 0 ≤ θup) : absR ((j : R) - κ) * θup ≤ Pi := by
  have hj2 : (j : R) ≤ ((L - 1 : Nat) : R) := natCast_le (by omega)
  have hj0 : (0 : R) ≤ (j : R) := natCast_nonneg j
  have h1 : absR ((j : R) - κ) ≤ κ := by
    unfold absR; split <;> grind
  have h2 := mul_le_mul_l (R := R) (a := θup) hθ0 h1
  have h3 : κ * θup + κ * θup = ((L - 1 : Nat) : R) * θup := by
    rw [← hκ]; grind
  grind

/-- Aligned tail: head phases `xh` on `k < K`, tail phases `-κ θ_k` for `k ≥ K`. -/
def alignedPhase (θ xh : Nat → R) (K : Nat) (κ : R) : Nat → R :=
  fun k => if k < K then xh k else -(κ * θ k)

theorem witness_590 {Pi : R} {C : CosFacts R Pi} {a θ : Nat → R} {K r L : Nat} {θup κ : R}
    {xh : Nat → R} (W : Witness C a θ K r L θup κ xh) :
    ∀ j, j < L → 0 < Fwin C.cs a θ (alignedPhase θ xh K κ) (K + r) j := by
  intro j hj
  unfold Fwin Fv
  rw [sumTo_append]
  have hhead : sumTo (fun k => a k * C.cs ((j : R) * θ k + alignedPhase θ xh K κ k)) K
      = sumTo (fun k => a k * C.cs ((j : R) * θ k + xh k)) K := by
    apply sumTo_congr; intro k hk
    simp [alignedPhase, hk]
  have htail : sumTo (fun k => a (K + k) * C.cs ((j : R) * θ (K + k)
        + alignedPhase θ xh K κ (K + k))) r
      = sumTo (fun k => a (K + k) * C.cs (((j : R) - κ) * θ (K + k))) r := by
    apply sumTo_congr; intro k hk
    have : ¬ (K + k < K) := by omega
    simp only [alignedPhase, this, ite_false]
    have e : (j : R) * θ (K + k) + -(κ * θ (K + k)) = ((j : R) - κ) * θ (K + k) := by grind
    rw [e]
  have hP := window_arg_bound (Pi := Pi) L θup κ j hj W.hκ W.hup W.hθ0
  have hts := tail_sum C (fun k => a (K + k)) (fun k => θ (K + k)) ((j : R) - κ) θup r
    W.ha W.hθ hP
  have hm := W.margin j hj
  have := hhead
  have := htail
  grind

/-- L* = 590, under the named enclosure hypotheses. -/
theorem L_star {Pi : R} {C : CosFacts R Pi} {a θ : Nat → R} {K r : Nat} {θup κ : R}
    {xh : Nat → R} {arcs : List (R × R)} {offs : List R}
    (W : Witness C a θ K r 590 θup κ xh) (E : Cert591 C.cs a θ (K + r) arcs offs) (L : Nat) :
    (∃ x : Nat → R, ∀ j, j < L → 0 < Fwin C.cs a θ x (K + r) j) ↔ L ≤ 590 := by
  constructor
  · rintro ⟨x, hx⟩
    apply Classical.byContradiction
    intro hL
    obtain ⟨j, hj, hneg⟩ := no_window_591 E x
    have := hx j (by omega)
    grind
  · intro hL
    exact ⟨alignedPhase θ xh K κ, fun j hj => witness_590 W j (by omega)⟩

end KeiperLiRun
