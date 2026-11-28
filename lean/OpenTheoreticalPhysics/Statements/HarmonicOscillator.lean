import OpenTheoreticalPhysics.Models.HarmonicOscillator

namespace OpenTheoreticalPhysics.HarmonicOscillator

/-- The accepted target is a proposition, not a theorem with an unfinished proof. -/
def EnergyConservation : Prop :=
  ∀ (p : Parameters) (motion : Motion p) (t₁ t₂ : ℝ),
    energy p (motion.position t₁) (motion.velocity t₁) =
      energy p (motion.position t₂) (motion.velocity t₂)

/-- First independently provable obligation: differentiation of the energy. -/
def EnergyDerivative : Prop :=
  ∀ (p : Parameters) (x v : ℝ → ℝ) (a t : ℝ),
    HasDerivAt x (v t) t → HasDerivAt v a t →
    HasDerivAt (fun s => energy p (x s) (v s))
      (p.mass * v t * a + p.stiffness * x t * v t) t

/-- Second obligation: the force law cancels the two energy rates. -/
def ForceCancellation : Prop :=
  ∀ (p : Parameters) (x v a : ℝ),
    p.mass * a = -p.stiffness * x →
    p.mass * v * a + p.stiffness * x * v = 0

def ConservationReduction : Prop :=
  EnergyDerivative → ForceCancellation → EnergyConservation

end OpenTheoreticalPhysics.HarmonicOscillator
