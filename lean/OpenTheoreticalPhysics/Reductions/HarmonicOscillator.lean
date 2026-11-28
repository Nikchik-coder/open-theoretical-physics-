import OpenTheoreticalPhysics.Statements.HarmonicOscillator
import Mathlib.Analysis.Calculus.MeanValue

namespace OpenTheoreticalPhysics.HarmonicOscillator

/-- A checked reduction: the two independent obligations imply the parent target.
This module does not import either obligation's proof. -/
theorem conservation_of_steps : ConservationReduction := by
  intro derivative cancellation p motion t₁ t₂
  have hzero : ∀ t, HasDerivAt
      (fun s => energy p (motion.position s) (motion.velocity s)) 0 t := by
    intro t
    have h := derivative p motion.position motion.velocity (motion.acceleration t) t
      (motion.position_derivative t) (motion.velocity_derivative t)
    rwa [cancellation p (motion.position t) (motion.velocity t)
      (motion.acceleration t) (motion.force_law t)] at h
  exact is_const_of_deriv_eq_zero
    (fun t => (hzero t).differentiableAt) (fun t => (hzero t).deriv) t₁ t₂

end OpenTheoreticalPhysics.HarmonicOscillator
