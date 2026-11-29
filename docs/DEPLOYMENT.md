# Verified public website delivery

The institute URL is retained. Its preview is served from
`/var/www/open-theoretical-physics/current`, outside the institute application's
generated directory. Nginx includes `deploy/nginx-preview.conf` in the existing
HTTPS server block. It adds only the `/open-physics-preview` locations.

## Delivery and trust boundaries

1. Main CI runs Python contracts and isolated exact-target Lean checking.
2. Its read-only job exports with `--check --github --release --preview`. A release
   requires a clean committed tree. `site-manifest.json` pins the source revision
   and every allowlisted static file hash. The preview remains unindexed.
3. A separate trusted-main workflow validates canonical successful main CI,
   current source revision, artifact size, exact file set and hashes. It treats
   the artifact as bytes, never executes it, and fast-forwards `site-build`.
4. A dedicated unprivileged VPS service checks that branch every five minutes.
   It uses public HTTPS, downloads files at the immutable build commit, checks
   hashes and source revision, and switches `current` atomically. It has no GitHub
   credentials, no model keys and no permission to change the institute website.

The activity feed remains independent and updates claims without a site rebuild.
Formal proof status and accepted preparation records refresh only from a checked
main build. Newly published Issues may require a manual main CI dispatch to update
the build-time catalog. A failed check, stale release or download keeps the previous
site live. An unhealthy updater is visible in its systemd journal.

Install the reviewed standalone `tools/update_site.py` as a root-owned file under
`/usr/local/lib/open-physics/`. Install the service and timer from `deploy/`.
Create the `openphysics` system account and grant it write access only to
`/var/www/open-theoretical-physics`. Validate Nginx configuration before reload.
Record the actual active source revision and location in `.third/local/DEPLOYMENT.md`
and `.third/local/public-preview.json`; these remain owner-local.

## Recovery and maintenance

Use `systemctl status open-physics-update.timer` and
`journalctl -u open-physics-update.service` to inspect delivery. To pause updates,
stop the timer. After correcting the cause, run the oneshot service and verify the
HTTPS files and main institute homepage before restarting the timer.

`previous` points to the release replaced by the last successful activation.
For rollback, stop the timer and atomically point `current` at the recorded
previous release. Verify HTTPS before resuming updates. Source releases remain in
`releases/`; periodically remove old releases only after excluding `current` and
`previous`. Neither deployment nor rollback removes institute files.

The owner-local record is a deployment snapshot, not live state. For automatically
installed revisions the authoritative public record is
`/open-physics-preview/site-manifest.json`, with activation history in the journal.

## Proof execution

CI pins action revisions. Dependencies are fetched before setting
`OTP_LEAN_ISOLATE=1`. Bubblewrap creates new network, user and process namespaces,
clears the environment, mounts only system binaries, the elan installation and
the Lean working tree, and supplies a private temporary directory. Process, CPU,
address-space, descriptor and output-file limits supplement the verifier timeout.
Unavailable isolation fails the check; CI does not silently fall back.

This is execution isolation and exact-target checking, not an independent second
kernel implementation or scientific review. Administrative changes to trusted main
remain a maintainer trust boundary. Same-repository owner engineering/planning PRs
can change infrastructure, pass the required checks, and require manual merge;
the proof auto-merger still rejects all non-proof paths.
