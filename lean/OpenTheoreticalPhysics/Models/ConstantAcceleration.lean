import Mathlib.Data.Real.Basic

/-!
# One-dimensional motion with constant acceleration

The trajectory is prescribed by polynomials in real time, in consistent units.
This algebra exercise does not derive the trajectory from an equation of motion.
-/

namespace OpenTheoreticalPhysics.ConstantAcceleration

structure Parameters where
  mass : ℝ
  mass_pos : 0 < mass
  initialPosition : ℝ
  initialVelocity : ℝ
  acceleration : ℝ

noncomputable def position (p : Parameters) (t : ℝ) : ℝ :=
  p.initialPosition + p.initialVelocity * t + p.acceleration * t ^ 2 / 2

noncomputable def velocity (p : Parameters) (t : ℝ) : ℝ :=
  p.initialVelocity + p.acceleration * t

noncomputable def force (p : Parameters) : ℝ := p.mass * p.acceleration

noncomputable def kineticEnergy (p : Parameters) (v : ℝ) : ℝ := p.mass / 2 * v ^ 2

end OpenTheoreticalPhysics.ConstantAcceleration
