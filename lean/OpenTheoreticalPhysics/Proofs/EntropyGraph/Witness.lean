import OpenTheoreticalPhysics.Statements.EntropyGraph

namespace OpenTheoreticalPhysics.EntropyGraph

def zeroNetwork (n : ℕ) : Network n where
  weight := fun _ _ => 0
  symmetric := fun _ _ => rfl
  nonnegative := fun _ _ => le_refl 0
  diagonal := fun _ => rfl

example : Nonempty (Network 3) := ⟨zeroNetwork 3⟩
example : Admissible ({0, 1} : Finset (Fin 3)) {0} {0} := by
  unfold Admissible
  decide

end OpenTheoreticalPhysics.EntropyGraph
