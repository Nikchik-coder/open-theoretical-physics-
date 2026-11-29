import OpenTheoreticalPhysics.Statements.EntropyGraph
import Mathlib.Tactic.Tauto

namespace OpenTheoreticalPhysics.EntropyGraph

/-- This implication is checked before any of its three premises are proved. -/
theorem symmetry_of_steps : SymmetryReduction := by
  intro nonnegative complement exists_min n g terminals selected hsubset
  obtain ⟨side, hside, hmin⟩ := exists_min n g terminals selected hsubset
  have flip : ∀ (s chosen : Finset (Fin n)), Admissible terminals chosen s →
      Admissible terminals (terminals \ chosen) sᶜ := by
    intro s chosen hs
    unfold Admissible at *
    rw [← hs]
    ext i
    simp only [Finset.mem_inter, Finset.mem_compl, Finset.mem_sdiff]
    tauto
  refine ⟨side, ⟨hside, hmin⟩, ⟨flip side selected hside, ?_⟩,
    complement n g side, nonnegative n g side⟩
  intro other hother
  have hflip := flip other (terminals \ selected) hother
  have hdouble : terminals \ (terminals \ selected) = selected := by
    ext i
    simp only [Finset.mem_sdiff]
    constructor
    · tauto
    · intro hi
      exact ⟨hsubset hi, by tauto⟩
  rw [hdouble] at hflip
  have h := hmin otherᶜ hflip
  simpa only [complement n g side, complement n g other] using h

end OpenTheoreticalPhysics.EntropyGraph
