/-!
Zero-Mathlib prelude. Everything is generic over an ordered field-like type R
(instantiated by Rat for exact rational data; the real numbers are the intended
model of the trigonometric hypotheses stated downstream).
-/
namespace KeiperLiRun
open Lean.Grind

class OF (R : Type) extends Field R, LE R, LT R, Std.IsLinearOrder R, OrderedRing R,
  Std.LawfulOrderLT R

instance : OF Rat where

instance (R : Type) [OF R] : NatCast R := Lean.Grind.Semiring.natCast

variable {R : Type} [OF R]

def sumTo (f : Nat → R) : Nat → R
  | 0 => 0
  | n+1 => sumTo f n + f n

theorem mul_le_mul_l {a b c : R} (h : 0 ≤ a) (h2 : b ≤ c) : a*b ≤ a*c := by
  have := Lean.Grind.OrderedRing.mul_nonneg h (show 0 ≤ c - b by grind)
  grind

theorem sumTo_add (f g : Nat → R) (n : Nat) :
    sumTo (fun i => f i + g i) n = sumTo f n + sumTo g n := by
  induction n with
  | zero => simp [sumTo]; grind
  | succ n ih => simp only [sumTo]; grind

theorem sumTo_mul (c : R) (f : Nat → R) (n : Nat) :
    sumTo (fun i => c * f i) n = c * sumTo f n := by
  induction n with
  | zero => simp [sumTo]; grind
  | succ n ih => simp only [sumTo]; grind

theorem sumTo_comm (f : Nat → Nat → R) (n m : Nat) :
    sumTo (fun j => sumTo (fun k => f j k) m) n
      = sumTo (fun k => sumTo (fun j => f j k) n) m := by
  induction n with
  | zero =>
    have : ∀ m, sumTo (fun k => sumTo (fun j => f j k) 0) m = 0 := by
      intro m; induction m with
      | zero => rfl
      | succ m ih =>
        show sumTo (fun k => sumTo (fun j => f j k) 0) m + sumTo (fun j => f j m) 0 = 0
        rw [ih]
        show (0:R) + 0 = 0
        grind
    rw [this]; rfl
  | succ n ih =>
    simp only [sumTo]
    rw [ih]
    rw [← sumTo_add]

theorem sumTo_nonneg (f : Nat → R) (n : Nat) (h : ∀ i, i < n → 0 ≤ f i) :
    0 ≤ sumTo f n := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    simp only [sumTo]
    have := ih (fun i hi => h i (by omega))
    have := h n (by omega)
    grind

theorem sumTo_mono (f g : Nat → R) (n : Nat) (h : ∀ i, i < n → f i ≤ g i) :
    sumTo f n ≤ sumTo g n := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih =>
    simp only [sumTo]
    have := ih (fun i hi => h i (by omega))
    have := h n (by omega)
    grind

theorem sumTo_congr (f g : Nat → R) (n : Nat) (h : ∀ i, i < n → f i = g i) :
    sumTo f n = sumTo g n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [sumTo]
    rw [ih (fun i hi => h i (by omega)), h n (by omega)]

theorem natCast_nonneg (n : Nat) : (0 : R) ≤ (n : R) := by
  induction n with
  | zero => rw [Lean.Grind.Semiring.natCast_zero]; grind
  | succ n ih => rw [Lean.Grind.Semiring.natCast_succ]; grind

theorem natCast_le {a b : Nat} (h : a ≤ b) : (a : R) ≤ (b : R) := by
  induction h with
  | refl => grind
  | step h ih => rw [Lean.Grind.Semiring.natCast_succ]; grind

end KeiperLiRun

namespace KeiperLiRun
variable {R : Type} [OF R]

theorem sumTo_shift (f : Nat → R) (m : Nat) :
    sumTo f (m+1) = f 0 + sumTo (fun k => f (k+1)) m := by
  induction m with
  | zero => show (0:R) + f 0 = f 0 + (0:R); grind
  | succ m ih =>
    show sumTo f (m+1) + f (m+1) = f 0 + (sumTo (fun k => f (k+1)) m + f (m+1))
    rw [ih]; grind

theorem sumTo_append (f : Nat → R) (n m : Nat) :
    sumTo f (n+m) = sumTo f n + sumTo (fun i => f (n+i)) m := by
  induction m with
  | zero => show sumTo f n = sumTo f n + (0:R); grind
  | succ m ih =>
    show sumTo f (n+m) + f (n+m) = sumTo f n + (sumTo (fun i => f (n+i)) m + f (n+m))
    rw [ih]; grind

open Classical in
noncomputable def absR (d : R) : R := if 0 ≤ d then d else -d

theorem absR_nonneg (d : R) : 0 ≤ absR d := by unfold absR; split <;> grind
theorem absR_sq (d : R) : absR d * absR d = d * d := by unfold absR; split <;> grind
end KeiperLiRun
