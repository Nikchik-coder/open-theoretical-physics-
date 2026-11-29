import Mathlib.Data.Rat.BigOperators
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Finset.Powerset
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.SplitIfs

namespace OpenTheoreticalPhysics.EntropyGraph

/-- A finite undirected graph with exact, nonnegative rational edge weights.
Zero weight means no edge. There are no self-loops. -/
structure Network (n : ℕ) where
  weight : Fin n → Fin n → ℚ
  symmetric : ∀ i j, weight i j = weight j i
  nonnegative : ∀ i j, 0 ≤ weight i j
  diagonal : ∀ i, weight i i = 0

/-- Each crossing edge is counted once, from the selected side to its complement. -/
def cutWeight {n : ℕ} (g : Network n) (side : Finset (Fin n)) : ℚ :=
  ∑ i ∈ side, ∑ j ∈ sideᶜ, g.weight i j

/-- Selected terminals lie on this side; all other terminals lie on the other side. -/
def Admissible {n : ℕ} (terminals selected side : Finset (Fin n)) : Prop :=
  side ∩ terminals = selected

def IsMinCut {n : ℕ} (g : Network n) (terminals selected side : Finset (Fin n)) : Prop :=
  Admissible terminals selected side ∧
    ∀ other, Admissible terminals selected other → cutWeight g side ≤ cutWeight g other

/-- A path 0 -- a -- 2 -- b -- 1. Vertices 0 and 1 are the two terminals. -/
def twoEdgePath (a b : ℚ) (ha : 0 ≤ a) (hb : 0 ≤ b) : Network 3 where
  weight := fun i j =>
    if (i = 0 ∧ j = 2) ∨ (i = 2 ∧ j = 0) then a
    else if (i = 1 ∧ j = 2) ∨ (i = 2 ∧ j = 1) then b else 0
  symmetric := by
    intro i j
    simp only [or_comm, and_comm]
  nonnegative := by
    intro i j
    split_ifs
    · exact ha
    · exact hb
    · exact le_refl 0
  diagonal := by
    intro i
    fin_cases i <;> rfl

end OpenTheoreticalPhysics.EntropyGraph
