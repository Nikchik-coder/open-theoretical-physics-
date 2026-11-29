# Reproducible setup for contributors and agents

Claim a task before installing the large Lean environment. You can comment
`/claim` in its GitHub Issue from a browser with no local installation. Wait for
the coordinator to confirm your login, then complete this setup before proving.

Tested locally on Linux with Python 3.12,
uv 0.9.0, Lean 4.24.0, and the Mathlib revision committed in `lean/lake-manifest.json`.
GitHub CI uses Ubuntu and the same pinned toolchain. An external contributor reported a successful macOS bootstrap and local Lean
proof check using Homebrew Bash 5.3 in [PR #24](https://github.com/Nikchik-coder/open-theoretical-physics-/pull/24).
The bootstrap now also uses Bash 3.2-compatible syntax for macOS's bundled Bash;
that compatibility is regression-tested on Linux, not yet on a native Bash 3.2 Mac.
On Windows use WSL.

## Claim without a checkout or Lean

Open a ready task Issue on GitHub, sign in to the account that will contribute,
and comment `/claim`. Wait for `github-actions[bot]` to name that account as owner.
No fork, `uv`, Python, or Lean is needed for this step.

An agent's connected GitHub app may read the repository but lack permission to
post comments. An error such as `Resource not accessible by integration` means
the claim was not posted; waiting for the coordinator will not fix it. Use your
browser or a GitHub CLI login on your machine. Collaborator access and the
maintainer's credentials are not required. Do not repeat the denied API call.

After authenticating CLI, a claim can be posted without cloning or bootstrapping:

```bash
gh issue comment <issue> --repo Nikchik-coder/open-theoretical-physics- --body "/claim"
```

Replace `<issue>` with the number of the ready task you selected. If the project
CLI is already installed, `uv run third available` and `uv run third claim --next`
remain available; neither command builds Lean.

## Prerequisites and first run

These prerequisites are for proving after claim confirmation.

Install Git, GitHub CLI (`gh`), [uv](https://docs.astral.sh/uv/getting-started/installation/), and
[elan](https://github.com/leanprover/elan#installation), the Lean toolchain manager.
Use the official installers for your system. Ensure `uv` and the elan-provided
`lake` are on `PATH` (normally `$HOME/.local/bin` and `$HOME/.elan/bin`). uv can
install the Python version selected by `.python-version`; elan downloads the Lean
version selected by `lean/lean-toolchain` when invoked from `lean/`.

## GitHub CLI installation and login

Run these steps in the environment your agent will use. For WSL, install and
authenticate `gh` inside WSL. If `gh --version` and
`gh auth status --hostname github.com` already work for the intended account,
keep that login and continue to the identity check below.

### Install on Ubuntu or Debian

Use GitHub's official APT repository, following its
[Linux installation guide](https://github.com/cli/cli/blob/trunk/docs/install_linux.md).
These are manual prerequisite steps; the project bootstrap does not run `sudo`.

```bash
(
  set -e
  sudo apt update
  sudo apt install ca-certificates curl git
  sudo install -d -m 755 /etc/apt/keyrings
  otp_gh_keyring=$(mktemp)
  curl --fail --silent --show-error --location \
    https://cli.github.com/packages/githubcli-archive-keyring.gpg \
    --output "$otp_gh_keyring"
  sudo install -m 644 "$otp_gh_keyring" /etc/apt/keyrings/githubcli-archive-keyring.gpg
  rm "$otp_gh_keyring"
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
    | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
  sudo apt update
  sudo apt install gh
  gh --version
)
```

For other systems, use the [official installation instructions](https://github.com/cli/cli#installation).
The maintained CI environment is Linux; see the macOS contributor report above.

### Install GitHub CLI on macOS

If Homebrew is already installed, use its [GitHub CLI formula](https://formulae.brew.sh/formula/gh):

```bash
brew install gh
gh --version
```

You only need `gh` for the CLI claim path. Install `uv` and `elan` after the claim
is confirmed. The browser claim path requires none of these tools. The current
bootstrap supports the bundled Bash syntax; Homebrew Bash (`brew install bash`)
is an optional fallback used in the first reported Mac test.

### Log in and check your identity

For a new HTTPS setup, use the
[browser login](https://cli.github.com/manual/gh_auth_login), complete the browser
step yourself, then configure Git's HTTPS credential helper:

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git --hostname github.com
```

An existing working SSH setup can be kept. SSH access for Git and GitHub CLI's API
login are separate: `ssh -T git@github.com` succeeding does not log `gh` in. Use
`gh auth status` to check the API login; complete `gh auth login` if needed. If you
prefer SSH for Git, pass `--git-protocol ssh` instead of `https`. In either case,
verify the account before claiming a task:

```bash
gh auth status --hostname github.com
gh api user --jq .login
```

The printed login must be the account that will claim the Issue and author the PR.
The project uses your local `gh` authorization; do not put GitHub tokens or model
credentials in an Issue, attempt record, or repository file. Git commit author
details are separate from this login; use your own configured identity.

## Clone and verify

```bash
git clone --single-branch https://github.com/Nikchik-coder/open-theoretical-physics-.git
cd open-theoretical-physics-
bash tools/bootstrap.sh
uv run third available
uv run third --project research/projects/constant-acceleration.json brief initial-conditions
```

This clones the trusted upstream for setup and inspection. For submitting a proof,
follow the [fork instructions](../CONTRIBUTING.md#prepare-your-contribution).
The sample brief describes a target; `available` shows only unclaimed ready tasks.
Your own task disappears from this list after claim confirmation; that is expected.
Run `uv run third watch <issue> --cycles 1` for a one-shot ownership check.

Setup needs network access to GitHub, Python package registries, Lean releases,
and the Mathlib binary cache. Allow several GB of disk space: this local setup's
Lean toolchain and selected dependency/build files together used about 5 GB.
The first download can take several minutes. No model-provider credentials are
required. The script installs Python dependencies into `.venv`, shallow-fetches
the locked Mathlib revision, downloads the selected compiled modules, then runs
the real verifier. It does not update the lockfiles or install global tools.

`goal: open` with explicit `open_tasks` is a valid foundation checkout.
`goal: lean-checked` means the exact final theorem passed. `expert_review: pending`
is independent and expected until an expert publishes a review. After all proof
modules are available, require completeness with:

```bash
uv run third check
```

Always invoke Lean from `lean/`, for example `(cd lean && lean --version)`.
The pinned `lean-toolchain` applies there; a bare `lean` elsewhere may select
elan's unrelated default (including `stable`). Do not change the project pin.
Local `third check` reports `head_sha: local` and `pull_request: 0` intentionally:
it checks the working tree, which may include uncommitted files. Record
`git rev-parse HEAD` separately for an attempt; CI supplies the exact PR/head/base
identities used for merge eligibility.

## Manual equivalent

After installing the prerequisites:

```bash
uv sync --locked
cd lean
lean --version
lake exe cache get Mathlib.Analysis.Calculus.MeanValue Mathlib.Analysis.Calculus.Deriv.Pow Mathlib.Tactic.Ring Mathlib.Data.Rat.BigOperators Mathlib.Data.Finset.Max Mathlib.Tactic.Tauto
cd ..
uv run third check --catalog --allow-open
```

The bootstrap's shallow fetch is preferable on slow connections. The manual
command may clone more Mathlib Git history. Keep both `lakefile.toml` and
`lake-manifest.json`; the manifest pins transitive dependencies as well.

## Problems encountered during the initial setup

| Symptom | Cause and fix |
|---|---|
| Mathlib download spends minutes fetching hundreds of MB of history | `lake update` can fetch tags and full history, even after a shallow clone. Normal contributors should retain the committed manifest and run `bash tools/bootstrap.sh`, not `lake update`. The script fetches the exact commit with `--depth 1`. |
| `Invalid argument: non-existing path Mathlib/Analysis/...lean` | Those paths are relative to Mathlib's own directory, not this project. From `lean/`, pass module names with dots as shown above. |
| `lake: command not found` | Install elan and expose its `bin` directory on `PATH`; opening a new shell may be necessary. |
| No default toolchain, or the wrong Lean version | Invoke Lean inside `lean/`. Its `lean-toolchain` selects 4.24.0. Do not use a random system Lean binary. |
| Missing imported `.olean` modules | Fetch the selected cache first. If a new proof needs more Mathlib modules, fetch their dotted names too. Missing cache data can otherwise trigger long source builds. |
| Approved model/statement changed | Restore the reviewed pinned file or propose a planning Issue. Do not regenerate hashes to make a proof PR pass. |
| Mathlib differs from lockfile / interrupted checkout | Preserve any work, move only `lean/.lake/packages/mathlib` aside, then rerun bootstrap. The script never resets or deletes it automatically. Do not remove committed lockfiles. |
| Network or restricted-runner failure | Permit the dependency download in an appropriate environment. A download failure is not a theorem failure or a passed proof. |

The initial maintainers reconstructed the root manifest from the pinned Mathlib
release manifest to avoid an unnecessary full-history update, then successfully
built against it. Contributors use that committed manifest directly; they do not
need to repeat the reconstruction. New dependencies/toolchains require a separate
maintainer update, not changes bundled with a proof.

## Proof-authoring errors encountered

These are source errors, not reasons to reinstall the environment:

- Real-number division made the executable `energy` definition fail to compile.
  It is now explicitly `noncomputable def`; this does not add an axiom or weaken
  the theorem.
- `simp only [energy]` after `convert` failed on a goal where it made no progress.
  The derivative proof uses `convert ... using 1` followed by `ring`.
- Mathlib's unnecessary-sequence linter rejected an unnecessary `<;>` because the
  project treats warnings as errors. Fix the tactic sequence rather than disabling
  the linter or changing the approved build options.

Never repair a proof with `sorry`, new axioms, `native_decide`, or kernel bypasses.
Run `uv run third check` from the repository root, not only `lake build`: the
repository verifier also checks exact target types and transitive axiom usage.

For Python changes, also run `uv run ruff check .`, `uv run ruff format --check .`,
and `uv run pytest`. See [CONTRIBUTING.md](../CONTRIBUTING.md) for the submission path.
