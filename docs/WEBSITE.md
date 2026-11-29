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

The footer records snapshot time, verification mode, GitHub refresh time, and
source commit. This is a snapshot, not an online-status monitor. Rebuild and reload
after proofs, claims, or contracts change. GitHub Actions coordination
is described separately in [COORDINATOR.md](COORDINATOR.md).

## Editing and future hosting

Edit `web/index.html`, `web/styles.css`, and `web/app.js`. `web/content.json`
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


## Support showcase

The moving sponsor strip and Donate/Sponsor drawer are an interactive mockup.
Company logos are labeled as examples, with no sponsorship implied. Amounts and
sponsorship tiers are illustrative. The browser-only preview collects no personal
or payment details and makes no payment requests. It respects reduced motion and
includes a pause control.

Edit `web/support.js` and the support styles in `web/styles.css`. Example SVGs are
from [Simple Icons](https://github.com/simple-icons/simple-icons), bundled with
its CC0 license in `web/assets/sponsors/`. Company names and marks remain their
owners' trademarks. Real payments require a separate, explicitly configured integration.
