import OpenTheoreticalPhysics.Models.EntropyGraph

namespace OpenTheoreticalPhysics.EntropyGraph

def CutNonnegative : Prop :=
  ∀ (n : ℕ) (g : Network n) (side : Finset (Fin n)), 0 ≤ cutWeight g side

def ComplementWeight : Prop :=
  ∀ (n : ℕ) (g : Network n) (side : Finset (Fin n)), cutWeight g sideᶜ = cutWeight g side

def MinimumExists : Prop :=
  ∀ (n : ℕ) (g : Network n) (terminals selected : Finset (Fin n)),
    selected ⊆ terminals → ∃ side, IsMinCut g terminals selected side

/-- Complementary terminal regions have equal, attained, nonnegative min-cut weights. -/
def BoundarySymmetry : Prop :=
  ∀ (n : ℕ) (g : Network n) (terminals selected : Finset (Fin n)),
    selected ⊆ terminals → ∃ side,
      IsMinCut g terminals selected side ∧
      IsMinCut g terminals (terminals \ selected) sideᶜ ∧
      cutWeight g sideᶜ = cutWeight g side ∧ 0 ≤ cutWeight g side

def SymmetryReduction : Prop :=
  CutNonnegative → ComplementWeight → MinimumExists → BoundarySymmetry

/-- The only two admissible cuts of the tiny path have weights a and b. -/
def TwoEdgeCertificate : Prop :=
  ∀ (a b : ℚ) (ha : 0 ≤ a) (hb : 0 ≤ b), ∃ side,
    IsMinCut (twoEdgePath a b ha hb) {0, 1} {0} side ∧
    cutWeight (twoEdgePath a b ha hb) side = min a b

end OpenTheoreticalPhysics.EntropyGraph
