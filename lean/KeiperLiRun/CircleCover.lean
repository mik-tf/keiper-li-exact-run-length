import KeiperLiRun.Basic
/-!
Exact interval-partition / circle-cover step. A list of open arcs (lo,hi) covers the
closed interval [s,e] if the chain condition holds: lo_0 < s, each next arc starts strictly
before the previous one ends, and the last arc ends strictly after e.
Periodic wrap-around is handled by the supplied shifted copies (offsets m*P).
-/
namespace KeiperLiRun
variable {R : Type} [OF R]

def InArcs (arcs : List (R × R)) (x : R) : Prop := ∃ a, a ∈ arcs ∧ a.1 < x ∧ x < a.2

/-- Chain condition for covering [s,e] by the arcs in order. -/
def Chain (e : R) : List (R × R) → R → Prop
  | [], s => e < s
  | (lo, hi) :: rest, s => lo < s ∧ (e < hi ∨ Chain e rest hi)

theorem chain_sound (e : R) (arcs : List (R × R)) :
    ∀ s x, Chain e arcs s → s ≤ x → x ≤ e → InArcs arcs x := by
  induction arcs with
  | nil => intro s x h h1 h2; simp [Chain] at h; grind
  | cons a rest ih =>
    intro s x h h1 h2
    obtain ⟨lo, hi⟩ := a
    simp only [Chain] at h
    obtain ⟨hlo, hr⟩ := h
    by_cases hx : x < hi
    · exact ⟨(lo, hi), List.mem_cons_self .., by grind, hx⟩
    · rcases hr with hr | hr
      · grind
      · obtain ⟨b, hb, hb1, hb2⟩ := ih hi x hr (by grind) h2
        exact ⟨b, List.mem_cons_of_mem _ hb, hb1, hb2⟩

/-- Shift every arc by an offset. -/
def shiftArc (o : R) (a : R × R) : R × R := (a.1 + o, a.2 + o)

theorem inArcs_shift (arcs : List (R × R)) (o x : R) :
    InArcs (arcs.map (shiftArc o)) x ↔ InArcs arcs (x - o) := by
  constructor
  · rintro ⟨b, hb, h1, h2⟩
    obtain ⟨a, ha, rfl⟩ := List.mem_map.mp hb
    exact ⟨a, ha, by simp [shiftArc] at h1; grind, by simp [shiftArc] at h2; grind⟩
  · rintro ⟨a, ha, h1, h2⟩
    exact ⟨shiftArc o a, List.mem_map.mpr ⟨a, ha, rfl⟩, by simp [shiftArc]; grind, by simp [shiftArc]; grind⟩

/-- Concatenated arc families (the shifts m*P for m in {-2..2}). -/
theorem inArcs_append {l1 l2 : List (R × R)} {x : R} :
    InArcs (l1 ++ l2) x ↔ InArcs l1 x ∨ InArcs l2 x := by
  constructor
  · rintro ⟨b, hb, h1, h2⟩
    rcases List.mem_append.mp hb with h | h
    · exact Or.inl ⟨b, h, h1, h2⟩
    · exact Or.inr ⟨b, h, h1, h2⟩
  · rintro (⟨b, hb, h1, h2⟩ | ⟨b, hb, h1, h2⟩)
    · exact ⟨b, List.mem_append.mpr (Or.inl hb), h1, h2⟩
    · exact ⟨b, List.mem_append.mpr (Or.inr hb), h1, h2⟩

/-- Decidable chain checker over exact rationals. -/
def chainB (e : Rat) : List (Rat × Rat) → Rat → Bool
  | [], s => decide (e < s)
  | (lo, hi) :: rest, s => decide (lo < s) && (decide (e < hi) || chainB e rest hi)

theorem chainB_sound (e : Rat) (arcs : List (Rat × Rat)) (s : Rat) :
    chainB e arcs s = true → Chain e arcs s := by
  induction arcs generalizing s with
  | nil => intro h; simpa [chainB, Chain] using h
  | cons a rest ih =>
    obtain ⟨lo, hi⟩ := a
    intro h
    simp only [chainB, Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at h
    obtain ⟨h1, h2 | h2⟩ := h
    · exact ⟨h1, Or.inl h2⟩
    · exact ⟨h1, Or.inr (ih hi h2)⟩

/-- Rational exact cover of a closed interval, from the checker. -/
theorem cover_of_check (e s x : Rat) (arcs : List (Rat × Rat))
    (h : chainB e arcs s = true) (h1 : s ≤ x) (h2 : x ≤ e) : InArcs arcs x :=
  chain_sound e arcs s x (chainB_sound e arcs s h) h1 h2

/-- Kernel-checked toy instance: three overlapping arcs cover [0,5]. -/
example : chainB 5 [((-1 : Rat), 2), (1, 4), (3, 7)] 0 = true := by decide +kernel

end KeiperLiRun
