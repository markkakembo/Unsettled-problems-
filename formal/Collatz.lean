/-
  The Collatz conjecture: a formal statement and two machine-checked facts.
  Checked with Lean 4.37.1 alone (no libraries):  lean Collatz.lean
  Nothing here proves the conjecture. It gives later work a checked starting point.
-/
namespace Collatz

/-- One step of the Collatz map: halve an even number; triple an odd one and add one. -/
def step (n : Nat) : Nat := if n % 2 = 0 then n / 2 else 3 * n + 1

/-- Apply `f` to `n`, `k` times. -/
def iter (f : Nat → Nat) : Nat → Nat → Nat
  | 0, n => n
  | k + 1, n => iter f k (f n)

theorem iter_add (f : Nat → Nat) (a b n : Nat) : iter f (a + b) n = iter f b (iter f a n) := by
  induction a generalizing n with
  | zero => simp [iter]
  | succ a ih =>
    rw [Nat.add_right_comm a 1 b]
    simp only [iter]
    exact ih (f n)

/-- `n` reaches 1 after some number of steps. -/
def Reaches1 (n : Nat) : Prop := ∃ k, iter step k n = 1

/-- The Collatz conjecture. -/
def Conjecture : Prop := ∀ n, 1 ≤ n → Reaches1 n

/-- Every starting number above 1 eventually drops below where it started. -/
def DropsBelow : Prop := ∀ n, 2 ≤ n → ∃ k, iter step k n < n

theorem step_pos {n : Nat} (h : 1 ≤ n) : 1 ≤ step n := by
  unfold step
  split
  · omega
  · omega

theorem iter_pos (k : Nat) : ∀ {n : Nat}, 1 ≤ n → 1 ≤ iter step k n := by
  induction k with
  | zero => intro n h; exact h
  | succ k ih => intro n h; exact ih (step_pos h)

/-- Fact 1. The conjecture is equivalent to "every number above 1 eventually drops below itself".
    This is the form computer searches check, so the reduction is now machine-checked. -/
theorem conjecture_iff_dropsBelow : Conjecture ↔ DropsBelow := by
  constructor
  · intro h n hn
    obtain ⟨k, hk⟩ := h n (by omega)
    exact ⟨k, by omega⟩
  · intro h n
    induction n using Nat.strongRecOn with
    | _ n ih =>
      intro hn
      by_cases h1 : n = 1
      · exact ⟨0, by simp [iter, h1]⟩
      · obtain ⟨k, hk⟩ := h n (by omega)
        have hm : 1 ≤ iter step k n := iter_pos k hn
        obtain ⟨j, hj⟩ := ih (iter step k n) hk hm
        exact ⟨k + j, by rw [iter_add]; exact hj⟩

/-- Follow the map for at most `fuel` steps and report whether 1 was reached. -/
def reachesWithin : Nat → Nat → Bool
  | _, 1 => true
  | 0, _ => false
  | fuel + 1, n => reachesWithin fuel (step n)

theorem reachesWithin_sound : ∀ (fuel n : Nat), reachesWithin fuel n = true → Reaches1 n := by
  intro fuel
  induction fuel with
  | zero =>
    intro n h
    by_cases h1 : n = 1
    · exact ⟨0, by simp [iter, h1]⟩
    · simp [reachesWithin] at h
  | succ fuel ih =>
    intro n h
    by_cases h1 : n = 1
    · exact ⟨0, by simp [iter, h1]⟩
    · have h' : reachesWithin fuel (step n) = true := by simpa [reachesWithin, h1] using h
      obtain ⟨k, hk⟩ := ih (step n) h'
      exact ⟨k + 1, by simpa [iter] using hk⟩

set_option maxHeartbeats 0 in
/-- Fact 2. Every starting number from 1 to 999 reaches 1, checked by Lean's kernel itself.
    (Computers have checked far more, up to 2^71; the point is that this check needs no trust in
    a separate program.) -/
theorem below_one_thousand : ∀ n, 1 ≤ n → n < 1000 → Reaches1 n := by
  have hall : (List.range 1000).all (fun n => n == 0 || reachesWithin 200 n) = true := by decide +kernel
  intro n h1 h2
  have hmem : n ∈ List.range 1000 := List.mem_range.mpr h2
  have := List.all_eq_true.mp hall n hmem
  have hn : (n == 0) = false := by simp; omega
  rw [hn, Bool.false_or] at this
  exact reachesWithin_sound 200 n this

end Collatz
