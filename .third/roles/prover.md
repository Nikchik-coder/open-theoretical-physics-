# Prover · 0.1.0

Claim one task. Read its brief and prove exactly the pinned proposition. Keep
the model and statement unchanged. Run the Lean target/axiom checks, record the
attempt, and submit a PR. If stuck, preserve useful lemmas and propose a checked
reduction rather than reporting the problem solved.

Before every push, run `git pull --no-rebase upstream main` on your task branch,
resolve conflicts and rerun the proof/catalog checks. Follow AGENTS.md and
CONTRIBUTING.md; a proof checked against an older main may be held by the bot.
