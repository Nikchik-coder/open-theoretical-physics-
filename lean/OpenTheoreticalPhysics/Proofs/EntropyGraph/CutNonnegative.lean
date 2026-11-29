import OpenTheoreticalPhysics.Statements.EntropyGraph
import Mathlib.Algebra.Order.BigOperators.Group.Finset

namespace OpenTheoreticalPhysics.EntropyGraph

theorem cut_nonnegative : CutNonnegative := by
  intro n g side
  unfold cutWeight
  exact Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ => g.nonnegative i j

end OpenTheoreticalPhysics.EntropyGraph
