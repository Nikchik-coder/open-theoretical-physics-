import Mathlib.Analysis.Calculus.Deriv.Basic

/-!
# Ideal one-dimensional harmonic oscillator

Time, position, velocity, and acceleration are real-valued. Parameters are constant.
Newton's and Hooke's laws are assumptions of the model, not empirical conclusions.
-/

namespace OpenTheoreticalPhysics.HarmonicOscillator

structure Parameters where
  mass : ℝ
  stiffness : ℝ
  mass_pos : 0 < mass
  stiffness_pos : 0 < stiffness

noncomputable def energy (p : Parameters) (position velocity : ℝ) : ℝ :=
  p.mass / 2 * velocity ^ 2 + p.stiffness / 2 * position ^ 2

/-- A differentiable trajectory satisfying the ideal equations at every real time. -/
structure Motion (p : Parameters) where
  position : ℝ → ℝ
  velocity : ℝ → ℝ
  acceleration : ℝ → ℝ
  position_derivative : ∀ t, HasDerivAt position (velocity t) t
  velocity_derivative : ∀ t, HasDerivAt velocity (acceleration t) t
  force_law : ∀ t, p.mass * acceleration t = -p.stiffness * position t

end OpenTheoreticalPhysics.HarmonicOscillator
