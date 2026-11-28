import OpenTheoreticalPhysics.Statements.HarmonicOscillator

namespace OpenTheoreticalPhysics.HarmonicOscillator

/-- The assumptions are satisfiable: an equilibrium trajectory for any allowed parameters.
This checks non-vacuity; it does not prove existence for arbitrary initial conditions. -/
def equilibrium (p : Parameters) : Motion p where
  position := fun _ => 0
  velocity := fun _ => 0
  acceleration := fun _ => 0
  position_derivative := fun t => hasDerivAt_const t 0
  velocity_derivative := fun t => hasDerivAt_const t 0
  force_law := fun _ => by simp

example (p : Parameters) : Nonempty (Motion p) := ⟨equilibrium p⟩

end OpenTheoreticalPhysics.HarmonicOscillator
