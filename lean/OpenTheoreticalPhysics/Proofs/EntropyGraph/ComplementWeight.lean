import OpenTheoreticalPhysics.Statements.EntropyGraph
import Mathlib.Algebra.BigOperators.Group.Finset.Sigma

namespace OpenTheoreticalPhysics.EntropyGraph

theorem cut_complement : ComplementWeight := by
  intro n g side
  simp only [cutWeight, compl_compl]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro i hi
  apply Finset.sum_congr rfl
  intro j hj
  exact g.symmetric j i

end OpenTheoreticalPhysics.EntropyGraph
