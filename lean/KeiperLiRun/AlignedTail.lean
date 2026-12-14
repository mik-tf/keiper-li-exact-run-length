import KeiperLiRun.Basic
/-!
Aligned-tail step. For tail phases x_k = -kappa*theta_k with kappa = (L-1)/2 and
(L-1)*thetaUp <= 2*Pi, cos(j*theta_k + x_k) = cos((j-kappa)*theta_k) >= cos(|j-kappa|*thetaUp),
using only: cos is even and nonincreasing on [0,Pi]. These two facts are carried by the
structure `CosFacts` (a hypothesis supplied by the caller), never an axiom.
-/
namespace KeiperLiRun
variable {R : Type} [OF R]

structure CosFacts (R : Type) [OF R] (Pi : R) where
  cs : R → R
  even : ∀ t, cs (-t) = cs t
  anti : ∀ s t, 0 ≤ s → s ≤ t → t ≤ Pi → cs t ≤ cs s

theorem mul_le_mul_r' {a b c : R} (h : 0 ≤ a) (h2 : b ≤ c) : b * a ≤ c * a := by
  have := mul_le_mul_l h h2
  grind

/-- Pointwise comparison for one tail term. -/
theorem tail_term {Pi : R} (C : CosFacts R Pi) (d θ θup : R)
    (hθ : 0 ≤ θ) (hle : θ ≤ θup) (hP : absR d * θup ≤ Pi) :
    C.cs (absR d * θup) ≤ C.cs (d * θ) := by
  have hd := absR_nonneg d
  have h1 : C.cs (d * θ) = C.cs (absR d * θ) := by
    unfold absR
    split
    · rfl
    · have : d * θ = -((-d) * θ) := by grind
      rw [this, C.even]
  rw [h1]
  exact C.anti _ _ (Lean.Grind.OrderedRing.mul_nonneg hd hθ) (mul_le_mul_l hd hle) hP

/-- Weighted tail sum: sum_k a_k cos(d*theta_k) >= (sum_k a_k) cos(|d| thetaUp). -/
theorem tail_sum {Pi : R} (C : CosFacts R Pi) (a θ : Nat → R) (d θup : R) (m : Nat)
    (ha : ∀ k, k < m → 0 ≤ a k) (hθ : ∀ k, k < m → 0 ≤ θ k ∧ θ k ≤ θup)
    (hP : absR d * θup ≤ Pi) :
    sumTo a m * C.cs (absR d * θup) ≤ sumTo (fun k => a k * C.cs (d * θ k)) m := by
  induction m with
  | zero => simp [sumTo]; grind
  | succ m ih =>
    have ih2 := ih (fun k hk => ha k (by omega)) (fun k hk => hθ k (by omega))
    have h0 := ha m (by omega)
    have ht := tail_term C d (θ m) θup (hθ m (by omega)).1 (hθ m (by omega)).2 hP
    have h2 := mul_le_mul_l h0 ht
    simp only [sumTo]
    grind

end KeiperLiRun
