import Std

/- No external dependencies. Actions are applied in list order. -/
namespace Dynamics
variable {X A Y : Type}

def run (f : A → X → X) (x : X) : List A → X
  | [] => x
  | a :: w => run f (f a x) w

def Same (f : A → X → X) (h : X → Y) (x y : X) : Prop :=
  ∀ w, h (run f x w) = h (run f y w)

theorem successor (f : A → X → X) (h : X → Y) (x y : X)
    (e : Same f h x y) (a : A) : Same f h (f a x) (f a y) :=
  fun w => e (a :: w)

-- Every closed description preserving h refines future equivalence.
theorem minimal {Z : Type} (f : A → X → X) (h : X → Y) (q : X → Z)
    (obs : ∀ x y, q x = q y → h x = h y)
    (step : ∀ a x y, q x = q y → q (f a x) = q (f a y))
    (x y : X) (e : q x = q y) : Same f h x y := by
  intro w
  induction w generalizing x y with
  | nil => exact obs x y e
  | cons a w ih => exact ih _ _ (step a x y e)

-- Work on the image of q to avoid assumptions about unused labels.
theorem descent (q : X → Y) (u : X → X) :
    (∀ x y, q x = q y → q (u x) = q (u y)) ↔
    ∃ v : {y // ∃ x, q x = y} → Y, ∀ x, v ⟨q x, x, rfl⟩ = q (u x) := by
  constructor
  · intro stable
    refine ⟨fun y => q (u (Classical.choose y.property)), ?_⟩
    intro x
    apply stable
    exact Classical.choose_spec (show ∃ z, q z = q x from ⟨x, rfl⟩)
  · rintro ⟨v, hv⟩ x y e
    rw [← hv x, ← hv y]
    exact congrArg v (Subtype.ext e)

-- Rational probabilities suffice for the exact empirical comparisons.
theorem channel (p t a b : Rat) (hp : 0 ≤ p) (hp' : p ≤ 1)
    (ht : 0 ≤ t) (ht' : t ≤ 1) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    min p (1-p) * (t*a + (1-t)*b) ≤ p*a + (1-p)*b := by
  have h1 : 0 ≤ 1-p := by grind
  have h2 : 0 ≤ 1-t := by grind
  have hw : 0 ≤ min p (1-p) := by grind
  have aux : t*a + (1-t)*b ≤ a+b := by
    have : t*a ≤ 1*a := Rat.mul_le_mul_of_nonneg_right ht' ha
    have : (1-t)*b ≤ 1*b := Rat.mul_le_mul_of_nonneg_right (by grind) hb
    grind
  calc
    _ ≤ min p (1-p)*(a+b) := Rat.mul_le_mul_of_nonneg_left aux hw
    _ = min p (1-p)*a + min p (1-p)*b := by grind
    _ ≤ _ := by
      have h3 := Rat.mul_le_mul_of_nonneg_right (show min p (1-p) ≤ p by grind) ha
      have h4 := Rat.mul_le_mul_of_nonneg_right (show min p (1-p) ≤ 1-p by grind) hb
      grind

-- If the two channels differ by at most d in each entry, the residual
-- shortfall is bounded by min(p,1-p)*d. No division at p=0 or p=1.
theorem channel_distance (p t a b c e d : Rat)
    (hp : 0 ≤ p) (hp' : p ≤ 1) (ht : 0 ≤ t) (ht' : t ≤ 1)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : c ≤ a+d) (he : e ≤ b+d) :
    min p (1-p)*(t*c + (1-t)*e - d) ≤ p*a + (1-p)*b := by
  have h1 := Rat.mul_le_mul_of_nonneg_left hc ht
  have h2 := Rat.mul_le_mul_of_nonneg_left he (show 0 ≤ 1-t by grind)
  have h3 : t*c+(1-t)*e-d ≤ t*a+(1-t)*b := by grind
  exact Rat.le_trans (Rat.mul_le_mul_of_nonneg_left h3 (show 0 ≤ min p (1-p) by grind))
    (channel p t a b hp hp' ht ht' ha hb)

-- Conservative main-text reading and the lower plot-based sensitivity.
theorem observed_gap :
    (1:Rat)/100 < min (35/155) (1-35/155) * (66/102) := by grind

theorem observed_distance :
    (1:Rat)/100 < min (35/155) (1-35/155) * (67/102 - 6125/10000) := by grind

-- The mean selector's magnitude has the sign of this factored increment
-- after multiplication by the strictly positive denominator 2(1+u).
theorem selector_factor (u g : Rat) :
    2*(1+u)*(u/2-u) + 2*g*u = u*(2*g-1-u) := by grind

-- A working actuator adds the mean error. The total increments by k shares.
theorem compensation (target actual k n : Rat) :
    target - (actual + k * ((target-actual)/n)) =
      (1-k/n)*(target-actual) := by
  simp only [Rat.div_def]
  grind

-- With u the nonnegative magnitude of the mean, characterize all fixed points.
theorem selector_fixed (u g : Rat) (hu : 0 ≤ u) :
    u/2 + g*u/(1+u) = u ↔ u = 0 ∨ u = 2*g-1 := by
  have hn : 1+u ≠ 0 := by grind
  have cancel : g*u/(1+u)*(1+u) = g*u := Rat.div_mul_cancel hn
  constructor
  · intro e
    have eq : (u/2+g*u/(1+u))*(1+u) = u*(1+u) := by rw [e]
    have zero : u*(u-(2*g-1)) = 0 := by grind
    grind
  · intro e
    have eq : (u/2+g*u/(1+u)-u)*(1+u) = 0 := by
      rcases e with h|h <;> grind
    grind

-- A signature is a complete table of answers. A code of type C exists
-- exactly when the realized tables in each context inject into C.
def Tables (ctx : X → Y) (sig : X → A) (y : Y) :=
  {a : A // ∃ x, ctx x = y ∧ sig x = a}

theorem exact_code (ctx : X → Y) (sig : X → A) (C : Type) :
    (∃ enc : X → C, ∀ x y, ctx x = ctx y → enc x = enc y → sig x = sig y) ↔
    (∀ y, ∃ f : Tables ctx sig y → C, ∀ a b, f a = f b → a = b) := by
  constructor
  · rintro ⟨enc, safe⟩ y
    let rep (a : Tables ctx sig y) := Classical.choose a.property
    have spec (a : Tables ctx sig y) : ctx (rep a) = y ∧ sig (rep a) = a.val :=
      Classical.choose_spec a.property
    refine ⟨fun a => enc (rep a), ?_⟩
    intro a b e
    apply Subtype.ext
    exact (spec a).2.symm.trans ((safe _ _ ((spec a).1.trans (spec b).1.symm) e).trans (spec b).2)
  · intro existsCode
    let f := fun y => Classical.choose (existsCode y)
    let entry (x : X) : Tables ctx sig (ctx x) := ⟨sig x, x, rfl, rfl⟩
    refine ⟨fun x => f (ctx x) (entry x), ?_⟩
    intro x y e codes
    have aux (z : Y) (a b : Tables ctx sig z) (sameCode : f z a = f z b) :
        a.val = b.val :=
      congrArg Subtype.val (Classical.choose_spec (existsCode z) a b sameCode)
    have transport (i j : Y) (eq : i = j) (a : Tables ctx sig i) (b : Tables ctx sig j)
        (sameCode : f i a = f j b) : a.val = b.val := by
      subst j
      exact aux i a b sameCode
    exact transport _ _ e (entry x) (entry y) codes

-- Grounded sensory firewall: if m_now is strictly a function of external
-- observation O(x) through abstraction q, then closing a nonzero discrepancy
-- against goal model g forces an actual change in both O(x) and x.
theorem grounded_firewall_forces_change {M : Type}
    (O : X → Y) (q : Y → M) (g : M) (x x' : X)
    (open_gap : q (O x) ≠ g) (closed : q (O x') = g) :
    O x' ≠ O x ∧ x' ≠ x := by
  constructor
  · intro ho
    apply open_gap
    rw [← ho]
    exact closed
  · intro hx
    apply open_gap
    rw [← hx]
    exact closed

-- Wireheading / circular-inference collapse: when an internal shortcut closes
-- the discrepancy at strictly lower cost than any physical action, the minimum
-- cost to close the gap is strictly below every physical route.
theorem wireheading_beats_action (c_hack c_phys : Rat)
    (h : c_hack < c_phys) :
    min c_hack c_phys = c_hack ∧ min c_hack c_phys < c_phys := by
  grind

-- Coarse definition leak: if abstraction q conflates a viable and non-viable
-- state, targeting q(x_good) admits a non-viable realization.
theorem coarse_definition_leak {M : Type}
    (q : X → M) (V : X → Prop) (x_good x_bad : X)
    (same_def : q x_good = q x_bad) (hbad : ¬ V x_bad) :
    ∃ x, q x = q x_good ∧ ¬ V x :=
  ⟨x_bad, same_def.symm, hbad⟩

end Dynamics
