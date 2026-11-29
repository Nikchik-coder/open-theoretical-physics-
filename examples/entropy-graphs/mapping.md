# Finite graph pilot for QG-001

This is a known-result library foundation and community workflow pilot. It does
not certify rays 110/145/168 yet, nor construct a continuum holographic spacetime.

| Lean definition | Mathematical meaning |
|---|---|
| `Network n` | n vertices, symmetric nonnegative rational weights, zero self-weight |
| `cutWeight g side` | Sum of crossing weights, each undirected edge counted once |
| `Admissible terminals selected side` | Intersection of side with terminals is exactly selected |
| `IsMinCut` | An admissible side whose weight is no greater than every admissible side |
| `BoundarySymmetry` | A minimum exists; its complement minimizes for the complementary boundary region, with equal nonnegative weight |
| `twoEdgePath a b` | Terminals 0 and 1 connected through internal vertex 2, edge weights a and b |
| `TwoEdgeCertificate` | The terminal-separating minimum of that path is exactly min(a,b) |

The accepted reduction supplies a proof that `CutNonnegative`, `ComplementWeight`
and `MinimumExists` imply `BoundarySymmetry`, without assuming any custom axioms.
The assembly task must supply the three actual proofs. The two-edge certificate
is an independent first construction task. A zero network and a concrete admissible
terminal selection witness consistency. Empty graphs/terminal sets and zero weights
are included in the quantified generic targets.

After this pilot, QG-001 still requires pinned, attributed entropy vectors and graph
certificates, a certified finite checker, all 63 coordinate equalities for each
chosen ray, and a physical interpretation review. Sources and broader boundaries
are in `research/BACKLOG.md`; none of those later obligations is claimed complete.
