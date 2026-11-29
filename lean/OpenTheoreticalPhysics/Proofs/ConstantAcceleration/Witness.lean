import OpenTheoreticalPhysics.Statements.ConstantAcceleration

namespace OpenTheoreticalPhysics.ConstantAcceleration

/-- Positive mass, nonzero initial speed and nonzero acceleration are permitted. -/
def referenceParameters : Parameters where
  mass := 1
  mass_pos := zero_lt_one
  initialPosition := 0
  initialVelocity := 1
  acceleration := 1

example : Nonempty Parameters := ⟨referenceParameters⟩

example : referenceParameters.acceleration ≠ 0 := one_ne_zero

end OpenTheoreticalPhysics.ConstantAcceleration
