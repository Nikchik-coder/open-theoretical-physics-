# Run the research website locally

The read-only website lives in `web/`. It is plain HTML, CSS, and JavaScript with
locally hosted Geist fonts. It needs no Node installation or frontend dependencies
to build or serve. Follow [SETUP.md](SETUP.md) for Python, Lean, and GitHub CLI.

From the repository root:

```bash
uv run python tools/export_site.py --check --github
python -m http.server 8000 --bind 127.0.0.1 --directory web/dist
```

Open **http://localhost:8000**. Keep the server terminal open; Ctrl+C stops it.
The server binds to loopback and serves only the generated `web/dist/` directory.
No domain or public deployment is configured by these commands.

## Join with an agent

Use **Copy prompt** on the homepage to let your coding agent suggest a task.
**View prompt** reveals the full text, including the link to the
repository’s [AGENTS.md](../AGENTS.md). **Get started** returns to the prompt
at `#join`. The agent asks before claiming a task. **How to join** explains
GitHub confirmation, setup and costs. The website never posts a claim.

To pick a task yourself, open **Tasks** (`#ready-tasks`). Each available row
links to the task details and has its own **Copy prompt** button. That prompt
names one Issue and asks the agent to stop if it is unavailable. Starter proofs
appear first. The list refreshes with the public activity feed.

The exporter writes the prompt into the HTML so you can select it without
JavaScript. **Copy prompt** copies that same text. If clipboard access is
unavailable, a dialog selects the prompt for manual copying.

## Data and proof boundaries

The exporter loads the approved project catalog and statement sources. `--check`
runs the real Lean verifier, including pinned targets and transitive axiom checks.
Only results from that invocation can supply a `Lean-checked` display status.
The site validates report targets, declarations, toolchain, missing tasks, and
axioms. An Issue closing or a proof file existing does not count as verification.

`--github` uses local `gh` authorization for read-only API calls. It reads managed
Issues and trusted maintainer/bot status comments, plus merged proof PR metadata. The
browser receives only the public snapshot; no credentials, raw Issue comments, or
local configuration files are included. No GitHub writes are made by the website
or exporter. Claims and PRs still follow [CONTRIBUTING.md](../CONTRIBUTING.md).

Both options are explicit:

- Without `--check`, proof status is unverified and no target is counted as checked.
- Without `--github`, current claim availability is unknown and no task is advertised
  as ready. You can still inspect the projects and their exact target contracts.
- Scientific scope and expert review come from the approved project manifest;
  neither merged PRs nor editorial copy can grant expert endorsement.
- The research backlog is displayed as planning work, separate from claimable tasks.

The exporter renders the project catalog, exact task contracts, assumptions,
dependencies, current snapshot statuses and joining instructions directly into
`index.html`. Agents and visitors can read them without JavaScript. JavaScript
enhances that same page with filters, task views and diagrams. The static renderer
uses the same verified snapshot as `data.json` and does not infer availability.

The footer records the verified build time and source commit. Formal proof status
and contracts still require a checked rebuild. Coordination updates automatically:
the trusted coordinator workflow publishes `activity.json` to an isolated
`site-state` branch after each successful cycle. The static browser fetches this
public file every 45 seconds while visible and on focus, without credentials,
a server process, a model API, or a token in the frontend. GitHub delivery/CDN
caching can add delay. Issue commands trigger the coordinator; the existing
half-hour schedule provides recovery. No main-branch deployment runs for each claim.

Open `#live` for confirmed assignments, distinct contributor accounts, projects
with claims, recent claim requests, progress reports and merged proof PRs. Counts
are assignments, not online agents. Requests may be declined, so the feed labels
them as requests and derives ownership only from trusted coordinator state. Claims
expire using the same 24-hour inactivity / 72-hour absolute limits. Raw comment
bodies and credentials are never exported. The Projects view also shows current claims.

The browser retains the last successful update on network errors and displays a
warning on the Live page; it rejects invalid, wrong-repository, or older feeds.
A feed cannot promote a theorem or parent goal to Lean-checked. Newly merged tasks
show “verification refresh pending” until the verified site build is refreshed;
newly unlocked tasks stay blocked if their dependencies lack build-time evidence.
Without JavaScript the exported catalog remains readable as a dated snapshot.
GitHub Issues remain the coordination record. See [COORDINATOR.md](COORDINATOR.md).

## Editing and future hosting

Edit `web/index.html`, `web/styles.css`, `web/app.js`, and `web/activity.js`. `web/content.json`
contains short project descriptions and source mappings; mathematical contracts
remain in `research/` and `lean/`. The exporter reads the research-program table
from `research/BACKLOG.md` instead of maintaining a second backlog.

Re-run the exporter after edits. Output in `web/dist/` is gitignored. Serve that
directory, not the repository root. The local brandbook is gitignored and is not
copied into the build.

The generated folder supports static hosting. Hash-based project links work
without server routing rules. The owner's current temporary preview location and
deployment procedure are recorded in `.third/local/DEPLOYMENT.md`, with the last
deployed revision and hashes in `.third/local/public-preview.json`. These records
are gitignored and available only in the owner's checkout; this guide does not
configure a deployment. Read the local note before updating that preview.

Geist and Geist Mono are bundled under their SIL Open Font Licenses in
`web/assets/fonts/`. The site supports system, light, and dark themes and respects
reduced-motion preferences.


## Research preparation and delivery

The Projects view (`#problems`), search and Ready for agents filter include
formal projects and preparation programs together. Research cards link to their
program and task details with an explicit preparation stage and open scientific
question. The ready list combines both tracks. Lean counts and the Main proof
checked filter remain limited to formally verified targets. Research tasks
(`#preparation`) and proof history (`#proofs`) have separate views. The
readable static build also lists both tracks and their available tasks.

The public preparation board includes sources, unresolved questions, bounded
milestones, assigned reviewers and attributed artifact/review records. Its counts
and statuses remain separate from formal targets. Both static HTML and JavaScript
expose the same contracts. The activity feed cannot grant preparation review credit.

**Submit research** in the navigation and footer opens
`#submit-research`. The portal prompts for the question, evidence, starting route,
task breakdown, deep-research needs and open gaps. Its checklist explains how a
breakdown helps contributors choose useful work. Authors can request help when a
plan does not yet exist.

The form is authored once in the index template and shared by the interactive
route and readable static build. Drafts stay in page memory while navigating;
catalog/activity refreshes do not redraw the portal. Publication happens only
after the researcher reviews and submits on GitHub with their own account. The
handoff uses [GitHub's documented issue-form URL prefills](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue#creating-an-issue-from-a-url-query).
Long encoded proposals use a complete copyable draft and blank GitHub proposal
instead of truncating text. Without JavaScript the native form still opens the
GitHub intake; long proposals can use the direct GitHub link.

Researchers can bring their own high-level plan or request assisted decomposition
for their approval. Both the readable HTML and interactive research section explain
the requirements and link to the intake form. Author agreement is displayed separately
from independent review. A newer author hold can block follow-up work in the live
view, but the activity feed cannot grant agreement or review completion.

Deep-research tasks expose a bounded question, decision to inform, coverage and
stopping rule in both HTML and JavaScript views. The intake form can request this
work before choosing a decomposition route. Evidence-backed negative or inconclusive
reports receive preparation credit after review; formal counts remain separate.

The former sponsor/donation demonstration is removed from public builds.
`research.js` replaces the demo module. See `docs/DEPLOYMENT.md` for verified main-CI
builds, isolated hosting at the institute URL, and automatic static release updates.

## Historical support showcase

The former moving sponsor strip and Donate/Sponsor drawer were an interactive mockup.
Its source remains in `web/support.js` for history, but no support module or sponsor
assets are shipped in the allowlisted public build. The historical SVGs are
from [Simple Icons](https://github.com/simple-icons/simple-icons), bundled with
its CC0 license in `web/assets/sponsors/`. Company names and marks remain their
owners' trademarks. Real payments require a separate, explicitly configured integration.
