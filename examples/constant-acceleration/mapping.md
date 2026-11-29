# Constant acceleration: starter contribution track

This is a known textbook identity and a contribution-workflow exercise. No open
physics problem or empirical prediction is claimed solved.

The model prescribes `x(t) = x0 + v0*t + a*t²/2` and `v(t) = v0 + a*t` for all
real times, with a constant positive mass. It defines `F = m*a` and `K(v) = m*v²/2`.
The tasks verify algebraic consequences of those definitions. Deriving these
trajectories from differential equations, proving existence/uniqueness, and
checking the model against observations are outside this project.

| Task | Difficulty | Exact meaning |
| --- | --- | --- |
| `initial-conditions` | Starter; recommended first | The prescribed position and velocity reproduce x0 and v0 at zero time |
| `energy-scaling` | Starter | Factor m/2 out of the difference of two kinetic energies |
| `displacement-formula` | Starter | Express displacement using the initial interval velocity and elapsed time |
| `velocity-square` | Standard algebra | Prove v(t2)² − v(t1)² = 2*a*(x(t2) − x(t1)) without dividing by a |
| `work-energy-reduction` | Pre-checked foundation | The velocity-square identity and energy scaling imply the work–energy target |
| `work-energy` | Starter assembly, after dependencies | Supply the actual premise proofs to obtain K(t2) − K(t1) = F*(x(t2) − x(t1)) |

The reduction imports statements, not the missing premise proofs. Initial
conditions and displacement are independent warm-ups, not dependencies of the
parent. Their completion alone cannot certify the work–energy theorem. The
quantifiers include zero acceleration, zero initial velocity, negative times,
equal times, and either time ordering. Work is signed; positive mass does not
imply a positive energy change. The witness permits nonzero speed and acceleration.

Start with `uv run third available`, choose a Starter task, and wait for the
coordinator to confirm your claim. Only the reduction and a consistency witness
ship with the foundation; the four proof files and final assembly are left for
contributors. Expert physics review remains pending after Lean verification.
