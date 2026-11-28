import OpenTheoreticalPhysics.Statements.HarmonicOscillator
import Mathlib.Tactic.Ring

namespace OpenTheoreticalPhysics.HarmonicOscillator

/-- Newton + Hooke cancel the kinetic and potential energy rates. -/
theorem energy_rate_eq_zero : ForceCancellation := by
  intro p x v a force_law
  calc
    p.mass * v * a + p.stiffness * x * v =
        v * (p.mass * a) + p.stiffness * x * v := by ring
    _ = 0 := by rw [force_law]; ring

end OpenTheoreticalPhysics.HarmonicOscillator
