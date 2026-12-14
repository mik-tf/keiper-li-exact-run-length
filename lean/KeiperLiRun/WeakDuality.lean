import KeiperLiRun.Basic
/-!
Weak duality, exact form. F_x(j) = sum_k a_k c(k,j); for nonnegative dual weights beta,
sum_j beta_j F(j) = sum_k a_k G_k with G_k = sum_j beta_j c(k,j) (finite-sum exchange).
A negative weighted sum forces some F(j) < 0.
-/
namespace KeiperLiRun
variable {R : Type} [OF R]

def Fv (a : Nat → R) (c : Nat → Nat → R) (m j : Nat) : R := sumTo (fun k => a k * c k j) m
def Gv (β : Nat → R) (c : Nat → Nat → R) (n k : Nat) : R := sumTo (fun j => β j * c k j) n

theorem dual_identity (a β : Nat → R) (c : Nat → Nat → R) (m n : Nat) :
    sumTo (fun j => β j * Fv a c m j) n = sumTo (fun k => a k * Gv β c n k) m := by
  have h1 : ∀ j, β j * Fv a c m j = sumTo (fun k => a k * (β j * c k j)) m := by
    intro j
    unfold Fv
    rw [← sumTo_mul]
    apply sumTo_congr; intro k _; grind
  have h2 : sumTo (fun j => β j * Fv a c m j) n
      = sumTo (fun j => sumTo (fun k => a k * (β j * c k j)) m) n :=
    sumTo_congr _ _ n (fun j _ => h1 j)
  rw [h2, sumTo_comm]
  apply sumTo_congr; intro k _
  unfold Gv
  rw [← sumTo_mul]

/-- Weak duality: nonnegative weights with negative weighted sum exclude positivity. -/
theorem weak_duality (a β : Nat → R) (c : Nat → Nat → R) (m n : Nat)
    (hβ : ∀ j, j < n → 0 ≤ β j)
    (h : sumTo (fun j => β j * Fv a c m j) n < 0) :
    ∃ j, j < n ∧ Fv a c m j < 0 := by
  apply Classical.byContradiction
  intro hno
  have hall : ∀ j, j < n → 0 ≤ Fv a c m j := by
    intro j hj
    apply Classical.byContradiction
    intro hneg
    exact hno ⟨j, hj, by grind⟩
  have := sumTo_nonneg (fun j => β j * Fv a c m j) n
    (fun j hj => Lean.Grind.OrderedRing.mul_nonneg (hβ j hj) (hall j hj))
  grind

/-- Dual exclusion with per-index upper bounds U_k on a_k G_k (the paper bound lemma). -/
theorem dual_exclusion (a β : Nat → R) (c : Nat → Nat → R) (m n : Nat) (U : Nat → R)
    (hβ : ∀ j, j < n → 0 ≤ β j)
    (hU : ∀ k, k < m → a k * Gv β c n k ≤ U k)
    (hneg : sumTo U m < 0) :
    ∃ j, j < n ∧ Fv a c m j < 0 := by
  apply weak_duality a β c m n hβ
  rw [dual_identity]
  have := sumTo_mono (fun k => a k * Gv β c n k) U m hU
  grind

/-- Lemma T2 shape: first zero carries -(A*cosine), the rest is bounded by H. -/
theorem t2_exclusion (a β : Nat → R) (c : Nat → Nat → R) (m n : Nat) (A cs0 H : R)
    (hβ : ∀ j, j < n → 0 ≤ β j)
    (h0 : a 0 * Gv β c n 0 ≤ -(A * cs0))
    (hrest : sumTo (fun k => a (k+1) * Gv β c n (k+1)) m ≤ H)
    (hρ : H < A * cs0) :
    ∃ j, j < n ∧ Fv a c (m+1) j < 0 := by
  apply weak_duality a β c (m+1) n hβ
  rw [dual_identity, sumTo_shift]
  grind

end KeiperLiRun
