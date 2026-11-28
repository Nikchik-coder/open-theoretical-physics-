import OpenTheoreticalPhysics.Statements.HarmonicOscillator
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.Ring

namespace OpenTheoreticalPhysics.HarmonicOscillator

/-- The chain rule, before using the equation of motion. -/
theorem energy_hasDerivAt : EnergyDerivative := by
  intro p x v a t hx hv
  convert ((hv.pow 2).const_mul (p.mass / 2)).add
    ((hx.pow 2).const_mul (p.stiffness / 2)) using 1
  ring

end OpenTheoreticalPhysics.HarmonicOscillator
