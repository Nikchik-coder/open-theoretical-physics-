import OpenTheoreticalPhysics.Models.ConstantAcceleration

namespace OpenTheoreticalPhysics.ConstantAcceleration

/-- Starter: the prescribed trajectory reproduces both initial values. -/
def InitialConditions : Prop :=
  ∀ p : Parameters, position p 0 = p.initialPosition ∧ velocity p 0 = p.initialVelocity

/-- Express displacement using the velocity at the beginning of an interval. -/
def DisplacementFormula : Prop :=
  ∀ (p : Parameters) (t₁ t₂ : ℝ),
    position p t₂ - position p t₁ =
      velocity p t₁ * (t₂ - t₁) + p.acceleration * (t₂ - t₁) ^ 2 / 2

/-- An independent algebra step relating squared speeds to displacement. -/
def VelocitySquare : Prop :=
  ∀ (p : Parameters) (t₁ t₂ : ℝ),
    velocity p t₂ ^ 2 - velocity p t₁ ^ 2 =
      2 * p.acceleration * (position p t₂ - position p t₁)

/-- Starter: factor the common mass from a kinetic-energy difference. -/
def EnergyScaling : Prop :=
  ∀ (p : Parameters) (u v : ℝ),
    kineticEnergy p v - kineticEnergy p u = p.mass / 2 * (v ^ 2 - u ^ 2)

/-- The signed work of the defined constant force equals the energy change. -/
def WorkEnergy : Prop :=
  ∀ (p : Parameters) (t₁ t₂ : ℝ),
    kineticEnergy p (velocity p t₂) - kineticEnergy p (velocity p t₁) =
      force p * (position p t₂ - position p t₁)

def WorkEnergyReduction : Prop := VelocitySquare → EnergyScaling → WorkEnergy

end OpenTheoreticalPhysics.ConstantAcceleration
