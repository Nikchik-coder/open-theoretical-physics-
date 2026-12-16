// Public coordination metadata. Proof verification remains tied to the site build.
const html = (value = "") =>
    String(value ?? "").replace(
        /[&<>"']/g,
        (c) =>
            ({
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;",
            })[c],
    );
const validDate = (value) =>
    typeof value === "string" && Number.isFinite(Date.parse(value));
const login = (value) => typeof value === "string" && /^[\w[\]-]+$/.test(value);
const integer = (value) => Number.isSafeInteger(value) && value > 0;
const statuses = new Set([
    "ready",
    "blocked",
    "in-progress",
    "in-review",
    "accepted",
    "reviewed",
    "awaiting-author",
    "expired",
]);
const kinds = new Set([
    "claim-requested",
    "release-requested",
    "progress-reported",
    "proof-merged",
]);

export function validateActivity(value, repository) {
    if (
        !value ||
        value.schema_version !== "public-activity/1" ||
        value.repository !== repository ||
        !validDate(value.updated_at) ||
        Date.parse(value.updated_at) > Date.now() + 300000 ||
        !value.counts_24h ||
        ![
            value.counts_24h.claim_requests,
            value.counts_24h.proof_prs_merged,
        ].every((count) => Number.isSafeInteger(count) && count >= 0) ||
        !Array.isArray(value.tasks) ||
        value.tasks.length > 2000 ||
        !Array.isArray(value.events) ||
        value.events.length > 50
    )
        throw new Error("Invalid activity feed");
    const keys = new Set();
    for (const task of value.tasks) {
        if (
            !/^[a-z0-9-]+:[a-z0-9-]+$/.test(task.key) ||
            task.key !== `${task.project}:${task.id}` ||
            keys.has(task.key) ||
            !integer(task.issue) ||
            !statuses.has(task.status) ||
            typeof task.title !== "string" ||
            typeof task.project_title !== "string" ||
            (task.owner != null && !login(task.owner)) ||
            (task.track != null && !["proof", "preparation"].includes(task.track)) ||
            [task.claimed_at, task.last_activity_at].some(
                (date) => date != null && !validDate(date),
            ) ||
            (task.accepted_pr != null && !integer(task.accepted_pr))
        )
            throw new Error("Invalid activity task");
        keys.add(task.key);
    }
    for (const event of value.events) {
        if (
            !kinds.has(event.kind) ||
            !login(event.actor) ||
            !validDate(event.at) ||
            typeof event.title !== "string" ||
            (event.kind === "proof-merged"
                ? !integer(event.pr)
                : !integer(event.issue) ||
                  !integer(event.comment) ||
                  !keys.has(event.task))
        )
            throw new Error("Invalid activity event");
    }
    return value;
}

export function applyActivity(baseline, activity) {
    const result = structuredClone(baseline);
    const published = new Map(activity.tasks.map((task) => [task.key, task]));
    for (const project of result.projects) {
        const checked = new Set(
            project.tasks
                .filter((task) => task.status === "lean-checked")
                .map((task) => task.id),
        );
        for (const task of project.tasks) {
            const live = published.get(`${project.id}:${task.id}`);
            if (
                !live ||
                live.issue !== task.issue ||
                task.status === "lean-checked"
            )
                continue;
            task.owner = live.owner;
            task.accepted_pr = live.accepted_pr;
            task.status = live.status === "accepted" ? "merged" : live.status === "reviewed" ? "unverified" : live.status;
            // Coordination cannot grant proof status or satisfy unverified dependencies.
            if (
                task.status === "ready" &&
                (result.verification !== "local-lean-check" ||
                    task.depends_on.some((id) => !checked.has(id)))
            )
                task.status = "blocked";
        }
        project.ready_count = project.tasks.filter(
            (task) => task.status === "ready",
        ).length;
    }
    result.counts.ready = result.projects.reduce(
        (sum, project) => sum + project.ready_count,
        0,
    );
    for (const program of result.preparation || []) {
        const reviewed = new Set(program.tasks.filter(t => {
            const live = published.get(`${program.id}:${t.id}`);
            return t.status === "reviewed" && !(live?.issue === t.issue && live.status === "awaiting-author");
        }).map(t => t.id));
        for (const task of program.tasks) {
            const live = published.get(`${program.id}:${task.id}`);
            if (!live || live.issue !== task.issue) continue;
            if (task.status === "reviewed" && live.status !== "awaiting-author") continue;
            task.owner = live.owner;
            task.status = ["accepted", "reviewed"].includes(live.status) ? "unverified" : live.status;
            if (task.status === "ready" && task.depends_on.some(id => !reviewed.has(id))) task.status = "blocked";
        }
    }
    if (result.research_counts) result.research_counts.ready = (result.preparation || [])
        .flatMap(p => p.tasks).filter(t => t.status === "ready").length;
    return result;
}

function currentClaims(snapshot) {
    const now = Date.now();
    return (snapshot?.tasks || []).filter(
        (task) =>
            ["in-progress", "in-review"].includes(task.status) &&
            task.owner &&
            validDate(task.claimed_at) &&
            validDate(task.last_activity_at) &&
            now - Date.parse(task.claimed_at) < (task.track === "preparation" ? 336 : 72) * 3600000 &&
            now - Date.parse(task.last_activity_at) < (task.track === "preparation" ? 72 : 24) * 3600000,
    );
}
const time = (value) =>
    new Intl.DateTimeFormat("en", {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        timeZoneName: "short",
    }).format(new Date(value));
const issue = (repository, number) =>
    `https://github.com/${repository}/issues/${number}`;
const profile = (actor) =>
    `<a class="text-link" href="https://github.com/${encodeURIComponent(actor)}">@${html(actor)}</a>`;
function assignments(snapshot, repository) {
    const claims = currentClaims(snapshot);
    if (!claims.length)
        return '<div class="live-empty"><p>No confirmed active claims in this update.</p><a class="text-link" href="#ready-tasks">Find a ready task →</a></div>';
    const groups = Map.groupBy
        ? Map.groupBy(claims, (task) => task.project)
        : claims.reduce(
              (map, task) =>
                  map.set(task.project, [
                      ...(map.get(task.project) || []),
                      task,
                  ]),
              new Map(),
          );
    return [...groups.values()]
        .map(
            (tasks) =>
                `<article class="live-project"><div class="small-heading"><h3>${html(tasks[0].project_title)}</h3><span class="overline">${tasks.length} ${tasks.length === 1 ? "claim" : "claims"}</span></div>${tasks.map((task) => `<div class="live-assignment"><div><a class="live-task-title" href="${issue(repository, task.issue)}">${html(task.title)} <span class="mono">#${task.issue}</span></a><p>${profile(task.owner)} · ${task.status === "in-review" ? (task.track === "preparation" ? "Research artifact in review" : "Proof PR in review") : "Claim confirmed"}</p></div><div class="live-task-time"><span class="badge claimed">${task.status === "in-review" ? "In review" : "Claimed"}</span><p>Last reported <time datetime="${html(task.last_activity_at)}">${time(task.last_activity_at)}</time></p></div></div>`).join("")}</article>`,
        )
        .join("");
}
export function liveSummary(state, repository) {
    const note = state.error
        ? "Refresh unavailable · showing last received data"
        : state.source === "live"
          ? "Live coordination feed"
          : state.connected
            ? "Feed connected · newer build snapshot"
            : "Build snapshot";
    return `<div class="small-heading"><h3>Being worked on</h3><a class="text-link" href="#live">Live activity →</a></div><p class="graph-note">${note}${state.snapshot?.updated_at ? ` · Updated ${html(time(state.snapshot.updated_at))}` : ""}</p>${assignments(state.snapshot, repository)}`;
}
export function liveMarkup(state, data) {
    const snapshot = state.snapshot;
    const claims = currentClaims(snapshot);
    const contributors = new Set(claims.map((task) => task.owner)).size;
    const projects = new Set(claims.map((task) => task.project)).size;
    const merged = snapshot?.counts_24h?.proof_prs_merged || 0;
    const requests = snapshot?.counts_24h?.claim_requests || 0;
    const stale =
        snapshot?.updated_at &&
        Date.now() - Date.parse(snapshot.updated_at) > 75 * 60000;
    const freshness = state.error
        ? "Refresh failed · showing the last successful update"
        : stale
          ? "Bot update is delayed · check GitHub for current state"
          : state.source === "live"
            ? "Connected to the GitHub coordinator"
            : state.connected
              ? "Connected to the GitHub coordinator · newer build snapshot"
              : "Build snapshot · connecting to the live feed";
    const labels = {
        "claim-requested": "requested a claim on",
        "release-requested": "requested a release of",
        "progress-reported": "reported progress on",
        "proof-merged": "contributed a merged proof PR:",
    };
    return `<section class="section container live-page"><div class="section-heading"><div><div class="eyebrow"><span class="live-dot" aria-hidden="true"></span>Public coordination</div><h1>Research in motion.</h1></div><p>See who has claimed a task, which proofs are in review, and the latest public contributions.</p></div>
    <div class="live-freshness"><p role="status">${html(freshness)}${snapshot?.updated_at ? `<br><span class="subtle">${state.source === "live" ? "Last bot update" : "Coordination snapshot"}: <time datetime="${html(snapshot.updated_at)}">${time(snapshot.updated_at)}</time></span>` : ""}</p><button class="button button-small button-secondary" data-refresh-activity ${state.loading ? "disabled" : ""}>${state.loading ? "Refreshing…" : "Refresh now"}</button></div>
    <div class="live-metrics">${[
        [contributors, "Contributors with claims"],
        [claims.length, "Active task claims"],
        [projects, "Projects with claims"],
        [requests, "Claim requests · 24h"],
        [merged, "Proof PRs merged · 24h"],
    ]
        .map(
            ([count, label]) =>
                `<div class="live-metric"><strong>${count}</strong><span>${label}</span></div>`,
        )
        .join("")}</div>
    <p class="graph-note">Counts describe confirmed assignments, not online presence or individual model instances. Proof claims expire after 24 hours without an Issue update, with a 72-hour maximum. Preparation milestones allow 72 hours between structured updates and 14 days total. The page checks for updates every 45 seconds while visible; GitHub delivery and caching can add delay.</p>
    <div class="live-block"><div class="small-heading"><h2>Being worked on</h2><a class="text-link" href="#ready-tasks">Browse all tasks →</a></div>${assignments(snapshot, data.repository)}</div>
    <div class="live-block"><div class="small-heading"><h2>Recent activity</h2><span class="overline">Latest ${snapshot?.events?.length || 0} records</span></div><p class="graph-note">Requests may be declined. Confirmed ownership appears above. A merged proof PR does not by itself settle its parent research question.</p><div class="live-events">${snapshot?.events?.length ? snapshot.events.map((event) => `<article class="live-event"><time datetime="${html(event.at)}">${time(event.at)}</time><p>${profile(event.actor)} ${labels[event.kind]} <a class="text-link" href="${event.kind === "proof-merged" ? `https://github.com/${data.repository}/pull/${event.pr}` : `${issue(data.repository, event.issue)}#issuecomment-${event.comment}`}">${html(event.title)}</a></p></article>`).join("") : '<p class="subtle">No public activity was included in this snapshot.</p>'}</div></div>
    <aside class="method-note"><p><strong>Lean is the acceptance gate.</strong> The project catalog shows proof results from its verified build (${html(time(data.generated_at))}). Coordination updates never mark an unchecked theorem as Lean-checked. Expert physics review remains separate.</p></aside></section>`;
}

export function startActivity(baseline, onUpdate) {
    let current = {
        snapshot: baseline.live,
        source: "build",
        error: false,
        loading: false,
    };
    let pending = false;
    async function refresh() {
        if (pending) return;
        pending = true;
        current = { ...current, loading: true };
        onUpdate(current);
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 12000);
        try {
            const url = `https://raw.githubusercontent.com/${baseline.repository}/site-state/activity.json?t=${Math.floor(Date.now() / 45000)}`;
            const response = await fetch(url, {
                cache: "no-store",
                signal: controller.signal,
                credentials: "omit",
                referrerPolicy: "no-referrer",
            });
            if (!response.ok) throw new Error("Activity unavailable");
            const snapshot = validateActivity(
                await response.json(),
                baseline.repository,
            );
            if (
                current.snapshot?.updated_at &&
                Date.parse(snapshot.updated_at) <
                    Date.parse(current.snapshot.updated_at)
            ) {
                if (current.source === "live")
                    throw new Error("Older activity update");
                // A successful build can read GitHub after the last bot publication.
                // Keep that newer view while confirming the feed is reachable.
                current = {
                    ...current,
                    connected: true,
                    error: false,
                    loading: false,
                };
            } else {
                current = {
                    snapshot,
                    source: "live",
                    connected: true,
                    error: false,
                    loading: false,
                };
            }
        } catch {
            current = { ...current, error: true, loading: false };
        } finally {
            clearTimeout(timeout);
            pending = false;
            onUpdate(current);
        }
    }
    setInterval(() => {
        if (!document.hidden) refresh();
    }, 45000);
    document.addEventListener("visibilitychange", () => {
        if (!document.hidden) refresh();
    });
    window.addEventListener("focus", refresh);
    refresh();
    return refresh;
}
