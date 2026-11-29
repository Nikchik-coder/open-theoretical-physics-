import OpenTheoreticalPhysics.Statements.ConstantAcceleration

namespace OpenTheoreticalPhysics.ConstantAcceleration

/-- The prescribed trajectory reproduces both initial values at t = 0. -/
theorem initial_conditions : InitialConditions := by
  intro p
  unfold position velocity
  simp

end OpenTheoreticalPhysics.ConstantAcceleration
