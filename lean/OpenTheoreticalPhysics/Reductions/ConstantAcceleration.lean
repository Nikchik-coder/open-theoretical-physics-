import OpenTheoreticalPhysics.Statements.ConstantAcceleration
import Mathlib.Tactic.Ring

namespace OpenTheoreticalPhysics.ConstantAcceleration

/-- Checked before the subproofs exist; neither subproof module is imported. -/
theorem work_energy_of_steps : WorkEnergyReduction := by
  intro squared scaling p t₁ t₂
  rw [scaling p, squared p t₁ t₂]
  unfold force
  ring

end OpenTheoreticalPhysics.ConstantAcceleration
