#!/usr/bin/env bash
# Run from a trusted checkout. Never updates the approved dependency versions.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

for command in git uv lake; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "Missing $command. Install prerequisites using docs/SETUP.md." >&2
    exit 1
  fi
done

uv sync --locked
mathlib_metadata=$(uv run python - <<'PY'
import json
from pathlib import Path
manifest = json.loads(Path('lean/lake-manifest.json').read_text())
package = next(p for p in manifest['packages'] if p['name'] == 'mathlib')
print(package['url'])
print(package['rev'])
PY
)
mathlib_url=${mathlib_metadata%%$'\n'*}
mathlib_rev=${mathlib_metadata#*$'\n'}
if [[ -z "$mathlib_url" || -z "$mathlib_rev" || "$mathlib_rev" == "$mathlib_metadata" || "$mathlib_rev" == *$'\n'* ]]; then
  echo "Invalid Mathlib metadata in the committed lockfile." >&2
  exit 1
fi
package_dir=lean/.lake/packages/mathlib
if [[ ! -d "$package_dir" ]]; then
  mkdir -p "$package_dir"
  git -C "$package_dir" init --quiet
  git -C "$package_dir" remote add origin "$mathlib_url"
  git -C "$package_dir" fetch --depth 1 origin "$mathlib_rev"
  git -C "$package_dir" checkout --quiet --detach FETCH_HEAD
fi
if [[ "$(git -C "$package_dir" rev-parse HEAD)" != "$mathlib_rev" ]]; then
  echo "Mathlib checkout differs from the lockfile. See docs/SETUP.md; no files reset." >&2
  exit 1
fi

(
  cd lean
  lean --version
  lake exe cache get Mathlib.Analysis.Calculus.MeanValue \
    Mathlib.Analysis.Calculus.Deriv.Pow Mathlib.Tactic.Ring \
    Mathlib.Data.Rat.BigOperators Mathlib.Data.Finset.Max Mathlib.Tactic.Tauto
)
uv run third validate
uv run third check --catalog --allow-open
