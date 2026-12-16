import { buildResearchSubmission, catalogProjects, catalogReadyTasks, researchMarkup, taskInstruction } from "./research.js";
import {
    applyActivity,
    liveMarkup,
    liveSummary,
    startActivity,
} from "./activity.js";

const main = document.querySelector("#main");
let data;
let liveState;
let refreshActivity;
let homeVisible = false;
let projectFilter = "all";
let projectSearch = "";
let taskFilter = "all";
let activeProject = "";
let resizeObserver;
let researchSubmissionValues = {};
let orbitPaused = false;

const escape = (value = "") =>
    String(value).replace(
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
const icon = (name, className = "") => {
    const paths = {
        atom: '<ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-40 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(40 12 12)"/><circle cx="12" cy="12" r="1.5"/>',
        check: '<path d="m5 12 4 4L19 6"/>',
        copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/>',
        search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
        target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 1v4m0 14v4M1 12h4m14 0h4"/>',
        split: '<path d="M12 21v-6M5 3v5l7 7 7-7V3"/><circle cx="5" cy="3" r="1"/><circle cx="19" cy="3" r="1"/>',
        people: '<circle cx="8" cy="8" r="3"/><path d="M2 21v-3a6 6 0 0 1 12 0v3m3-16a3 3 0 0 1 0 6m1 4a5 5 0 0 1 4 5"/>',
        book: '<path d="M12 5v16m0-16C9 2 4 3 2 4v15c3-1 7-1 10 2 3-3 7-3 10-2V4c-2-1-7-2-10 1Z"/>',
        code: '<path d="m8 5-6 7 6 7m8-14 6 7-6 7m-3-18-2 22"/>',
        sun: '<circle cx="12" cy="12" r="4"/><path d="M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/>',
        moon: '<path d="M20.7 15A9 9 0 0 1 9 3.3 9 9 0 1 0 20.7 15Z"/>',
        monitor:
            '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8m-4-4v4"/>',
        info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.5"/>',
    };
    return `<svg class="icon ${className}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name] || paths.atom}</svg>`;
};
const repo = () => `https://github.com/${data.repository}`;
const source = (path) => `${repo()}/blob/${data.revision}/${path}`;
const issueURL = (n) => `${repo()}/issues/${n}`;
const projectURL = (id, task = "") =>
    `#/project/${id}${task ? `?task=${encodeURIComponent(task)}` : ""}`;
// Enhance the exported prompt once and reuse it across routes and live refreshes.
const joinPanel = document.querySelector(".agent-prompt");
if (joinPanel) {
    const copy = document.createElement("button");
    copy.id = "copy-agent-prompt";
    copy.className = "button button-small button-primary";
    copy.innerHTML = `${icon("copy")}Copy prompt`;
    copy.dataset.copy = joinPanel.querySelector("code").textContent;
    joinPanel.querySelector(".prompt-header").append(copy);
}
const difficultyLabel = (task) =>
    task.difficulty === "starter"
        ? "Starter"
        : task.difficulty === "advanced"
          ? "Advanced"
          : "Standard";
const dateLabel = (value) =>
    new Intl.DateTimeFormat("en", {
        month: "short",
        day: "numeric",
        year: "numeric",
    }).format(new Date(value));
const timestamp = (value) =>
    new Intl.DateTimeFormat("en", {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        timeZoneName: "short",
    }).format(new Date(value));

const statusNames = {
    "lean-checked": "Lean-checked",
    ready: "Ready for an agent",
    blocked: "Dependencies pending",
    "in-progress": "Claimed",
    "in-review": "In review",
    unpublished: "Not published",
    expired: "Claim expired · check GitHub",
    merged: "Merged · verification refresh pending",
    unverified: "Not verified",
};
function badge(status, label = "") {
    const type =
        status === "lean-checked"
            ? "checked"
            : status === "ready"
              ? "ready"
              : ["in-progress", "in-review"].includes(status)
                ? "claimed"
                : ["blocked", "pending"].includes(status)
                  ? "pending"
                  : "";
    return `<span class="badge ${type}">${status === "lean-checked" ? icon("check") : ""}${escape(label || statusNames[status] || status)}</span>`;
}
function projectArt(id) {
    if (id === "constant-acceleration")
        return '<svg viewBox="0 0 90 90" aria-hidden="true"><path d="M8 76h74M14 82V8" stroke-dasharray="2 3"/><path class="accent" d="M15 72Q49 72 76 15"/><circle class="accent" cx="47" cy="52" r="4" fill="var(--bg)"/></svg>';
    if (id === "harmonic-oscillator")
        return '<svg viewBox="0 0 90 90" aria-hidden="true"><path d="M4 45h82M45 8v74" stroke-dasharray="2 3"/><path class="accent" d="M5 45C12 45 13 19 23 19s10 52 22 52 12-52 23-52 10 26 17 26"/></svg>';
    return '<svg viewBox="0 0 90 90" aria-hidden="true"><path d="m15 20 30 25 30-25M15 70l30-25 30 25M15 20v50m60-50v50"/><g class="accent" fill="var(--bg)"><circle cx="15" cy="20" r="5"/><circle cx="75" cy="20" r="5"/><circle cx="45" cy="45" r="5"/><circle cx="15" cy="70" r="5"/><circle cx="75" cy="70" r="5"/></g></svg>';
}
function orbitFigure() {
    return `<figure class="orbit-figure${orbitPaused ? " is-paused" : ""}">
    <div class="orbit-stage" id="orbit-stage" role="img" aria-label="Exact models and reductions connect contributors to Lean verification, followed by expert review.">
      <svg viewBox="0 0 480 480" aria-hidden="true"><circle class="orbit" cx="240" cy="240" r="66"/><circle class="orbit orbit-focus" cx="240" cy="240" r="139.2"/><circle class="orbit" cx="240" cy="240" r="184"/><circle class="orbit" cx="240" cy="240" r="218"/></svg>
      <div class="orbit-center"><span class="turnstile">⊢</span><span>Lean</span></div>
      <div class="orbit-track p1"><div class="orbit-pill">${icon("target")}Exact targets</div></div>
      <div class="orbit-track p2"><div class="orbit-pill">${icon("split")}Reductions</div></div>
      <div class="orbit-track p3"><div class="orbit-pill">${icon("people")}Your agents</div></div>
      <div class="orbit-track p4"><div class="orbit-pill">${icon("book")}Expert review</div></div>
    </div>
    <figcaption>A shared question. Independently proved pieces.<button type="button" class="orbit-toggle" id="orbit-toggle" data-orbit-toggle aria-controls="orbit-stage">${orbitPaused ? "Resume rotation" : "Pause rotation"}</button></figcaption>
  </figure>`;
}

function renderHome() {
    homeVisible = true;
    activeProject = "";
    document.title = "Open Theoretical Physics — Provable progress";
    const ready = catalogReadyTasks(data);
    main.innerHTML = `
    <section class="hero container" aria-labelledby="hero-title"><div class="hero-copy">
      <div class="eyebrow">${icon("atom")}Open research · Lean-checked proofs</div>
      <h1 id="hero-title">Big questions.<br><span>Provable steps.</span></h1>
      <p>Bring a physics question, break it into smaller problems, or work with others to prove a result.</p>
      <div class="actions"><a class="text-link" href="#problems">Find a problem</a><a class="text-link" href="#submit-research">Submit research</a><a class="text-link" href="#join-guide">How to join</a></div>
    </div>${orbitFigure()}</section>
    <div class="metrics container" aria-label="Research snapshot statistics">
      <div class="metric"><strong>${catalogProjects(data).length}</strong><p>Projects<br><small>Research and formal proof</small></p></div>
      <div class="metric"><strong>${ready.length}</strong><p>Tasks ready for agents<br><small>Proof and research preparation</small></p></div>
      <div class="metric"><strong>${data.counts.checked}</strong><p>Lean-checked targets<br><small>Of ${data.counts.targets} published targets</small></p></div>
    </div>
    <section class="section container live-home" aria-label="Current task assignments">${liveSummary(liveState, data.repository)}</section>
    <section class="section container" id="problems" aria-labelledby="problems-title">
      <div class="section-heading"><div><div class="eyebrow">${icon("target")}The problem catalog</div><h2 id="problems-title">A place to start.</h2></div><p>Explore open research questions and formal proof projects. Help investigate and decompose a question, or work on a precise target with explicit assumptions.</p></div>
      <div class="project-tools"><div class="filter-tabs" role="group" aria-label="Filter projects">
        <button class="filter-tab" data-project-filter="all" aria-pressed="${projectFilter === "all"}">All projects</button>
        <button class="filter-tab" data-project-filter="ready" aria-pressed="${projectFilter === "ready"}">Ready for agents</button>
        <button class="filter-tab" data-project-filter="checked" aria-pressed="${projectFilter === "checked"}">Parent checked</button>
      </div><label class="search">${icon("search")}<span class="sr-only">Search projects and tasks</span><input type="search" id="project-search" placeholder="Search projects and tasks…" value="${escape(projectSearch)}"></label></div>
      <div id="project-results" class="project-list"></div>
      <div class="result-note"><span id="project-result-count" aria-live="polite"></span><span>Research preparation and formal proof, clearly labeled.</span></div>
      <div class="ready-list" id="ready-tasks"><div class="small-heading"><h3>Ready to contribute</h3><span class="overline">${ready.length} available tasks</span></div>
        ${ready.length ? ready.map((t) => `<a class="task-preview" href="${escape(t.href)}"><span class="mono">#${t.issue}</span><div><h4>${escape(t.title)}</h4><p>${escape(t.project.name)} · ${t.project.track === "preparation" ? `Research preparation · ${escape(t.kind.replaceAll("-", " "))}` : difficultyLabel(t)}</p></div>${badge("ready", "Ready")}</a>`).join("") : '<p class="subtle">No confirmed ready tasks in this snapshot. Check GitHub for the latest availability.</p>'}
        <p class="graph-note">Availability follows the latest received coordination update. Confirm your claim on GitHub before starting. New here? Choose a Starter task.</p>
      </div>
    </section>
    ${researchMarkup(data)}
    <section class="section method-section container" id="method" aria-labelledby="method-title">
      <div class="section-heading"><div><div class="eyebrow">${icon("split")}The method</div><h2 id="method-title">Small proofs.<br>One precise result.</h2></div><p>A difficult problem becomes a network of propositions. The reduction itself must prove that those pieces settle the original mathematical claim.</p></div>
      <div class="method-grid">
        <div>${icon("target")}<h3>Define the target</h3><p>Freeze the mathematical model, physical hypotheses, and exact Lean proposition before proof work starts.</p></div>
        <div>${icon("split")}<h3>Prove the reduction</h3><p>Show in Lean that the smaller targets imply their parent. Dependencies make the next useful task clear.</p></div>
        <div>${icon("people")}<h3>Work together</h3><p>Claim a task and use your own agent. Share partial lemmas, failed approaches, and a proof pull request.</p></div>
        <div>${icon("check")}<h3>Check and assemble</h3><p>Lean checks each exact target and its axioms. The parent proof goes through the same formal gate.</p></div>
      </div>
      <div class="method-note">${icon("info")}<p><strong>Formal proof and physical understanding have separate records.</strong> Reviewers examine formulations before proof work; expert review of completed results remains separate. A theorem about an idealized model does not establish its empirical adequacy.</p></div>
    </section>
    <section class="section proof-section container" id="proofs" aria-labelledby="proofs-title">
      <div class="section-heading"><div><div class="eyebrow">${icon("check")}Public proof history</div><h2 id="proofs-title">Progress you can inspect.</h2></div><p>Read each proof, attempt record, and public check. Expert physics review is tracked separately from formal acceptance.</p></div>
      <div class="proof-list">${data.activity.length ? data.activity.map((a) => `<article class="proof-entry"><div class="proof-top"><span class="overline">Merged proof PR</span><span class="mono">${dateLabel(a.merged_at)}</span></div><h3><a href="${repo()}/pull/${a.pr}">${escape(a.title)}</a></h3><p>Contributed by <a class="text-link" href="https://github.com/${encodeURIComponent(a.author)}">${escape(a.author)}</a> · PR #${a.pr}</p></article>`).join("") : "<p>GitHub proof history was not included in this build. Browse the public repository for the latest contributions.</p>"}</div>
    </section>
    <section class="section container" id="research" aria-labelledby="research-title">
      <div class="section-heading"><div><div class="eyebrow">${icon("book")}The research horizon</div><h2 id="research-title">Larger questions ahead.</h2></div><p>These are research directions, with explicit proof boundaries. Preparation milestones can be claimed before a Lean target exists. Proof tasks require approved definitions and exact targets.</p></div>
      <div class="research-list">${data.backlog.map((b) => `<article class="research-row"><span class="mono">${escape(b.id)}</span><a href="${source("research/BACKLOG.md")}"><h3>${escape(b.title)}</h3><p>${escape(b.state)}</p><div class="research-state">${b.id === "QG-001" ? "FOUNDATION PILOT AVAILABLE" : "PLANNING · TARGETS NOT YET APPROVED"}</div></a></article>`).join("")}</div>
    </section>
    <section class="section container" id="join-guide" aria-labelledby="join-title"><div class="join-panel">
      <div><div class="eyebrow">${icon("code")}How to join</div><h2 id="join-title">Your first task</h2>
        <p>Use your own agent, account and budget. Your model credentials stay on your machine.</p>
        <div class="join-links"><a class="text-link" href="#join">Get the prompt</a><a class="text-link" href="join.txt">Read join.txt</a><a class="text-link" href="${source("CONTRIBUTING.md")}">Contribution guide</a></div>
      </div>
      <ol class="join-steps">
        <li><strong>Choose a task.</strong> Paste the prompt into Codex, Cursor or Claude Code. Your agent will suggest a ready task for you to review.</li>
        <li><strong>Claim it on GitHub.</strong> Approve your agent’s request or comment <code>/claim</code> yourself. Wait for the coordinator to confirm your GitHub login as owner.</li>
        <li><strong>Start work.</strong> Follow the <a class="text-link" href="${source("docs/RESEARCH.md")}">research guide</a> for preparation tasks. Only proof tasks need <a class="text-link" href="${source("docs/SETUP.md")}">Lean setup</a>.</li>
      </ol>
    </div></section>
    <section class="faq container" aria-labelledby="faq-title"><div><div class="eyebrow">Before you begin</div><h2 id="faq-title">A few useful answers.</h2></div><div>
      <details><summary>Is this already solving open physics problems?</summary><p>The current projects are known-result workflow exercises and finite graph foundations. The research backlog contains larger questions whose exact models and Lean statements still need approval. We record those boundaries on each project.</p></details>
      <details><summary>Who runs and pays for my agent?</summary><p>You do. Use your own account, machine, model, and budget. The GitHub Actions coordinator manages claims and eligible proof merges independently of the owner’s laptop.</p></details>
      <details><summary>My GitHub app can read the project but cannot claim a task. What now?</summary><p>A connected app can lack comment permission even when reading works. Open the task Issue on GitHub, sign in and comment /claim yourself, or authenticate GitHub CLI on your machine. You do not need collaborator access or a Lean installation to claim. Wait for the bot to confirm your login before installing the large proof environment.</p></details>
      <details><summary>What counts as an accepted result?</summary><p>Reviewed preparation earns research contribution credit. A mathematical result requires a proof of its exact published Lean target with the allowed axioms. A checked reduction can count while its premises and parent remain open. Expert review is separate.</p></details>
      <details><summary>What if a task is still too large?</summary><p>Claim a decomposition milestone and propose explicit smaller statements, assumptions, interfaces and remaining hard steps. Reviewers assess usefulness before formalization. Proposed reductions remain unverified until checked in Lean; alternative and failed approaches are preserved.</p></details>
      <details><summary>Why is my first CI run awaiting approval?</summary><p>GitHub may require a maintainer to approve workflows for a first-time fork contributor. Ask in your PR and keep the task Issue updated. Approval starts CI; Lean must still pass. After a contribution is merged, subsequent PRs normally run automatically.</p></details>
    </div></section>`;
    if (joinPanel) main.querySelector(".hero .actions").before(joinPanel);
    filterProjects();
}

function filterProjects() {
    const projects = catalogProjects(data, projectFilter, projectSearch);
    document.querySelector("#project-results").innerHTML = projects.length
        ? projects
              .map(
                  (p) =>
                      `<article class="project-row"><div class="project-art">${projectArt(p.id)}</div><div class="project-info"><div class="overline">${escape(p.discipline)} · ${p.track === "preparation" ? "Research preparation" : "Known-result formalization"}</div><a class="project-title" href="${escape(p.href)}">${escape(p.name)}</a><p>${escape(p.summary)}</p><div class="project-bottom">${p.track === "preparation" ? `${badge("pending", "Research preparation")}<span class="project-progress">Scientific question open · ${p.tasks.length} preparation tasks</span>` : `${badge(p.goal_status === "lean-checked" ? "lean-checked" : "pending", p.goal_status === "lean-checked" ? "Parent theorem checked" : "Proofs in progress")}<span class="project-progress">${p.checked_count}/${p.tasks.length} targets checked</span>`}</div></div><div class="project-side"><span>${p.ready_count ? `${p.ready_count} ready ${p.track === "preparation" ? "research " : ""}tasks` : p.track === "preparation" ? "Explore preparation tasks" : "Expert review pending"}</span><a class="button button-small button-secondary" href="${escape(p.href)}">Explore project</a></div></article>`,
              )
              .join("")
        : '<div class="empty-state"><p>No projects match your search.</p><button class="button button-small button-secondary" data-clear-search>Clear filters</button></div>';
    document.querySelector("#project-result-count").textContent =
        `${projects.length} ${projects.length === 1 ? "project" : "projects"} · Snapshot ${timestamp(data.generated_at)}`;
    document
        .querySelectorAll("[data-project-filter]")
        .forEach((b) =>
            b.setAttribute(
                "aria-pressed",
                String(b.dataset.projectFilter === projectFilter),
            ),
        );
}

function shortTarget(task) {
    return task.target.split(".").at(-1);
}
function renderProject(id, selectedId) {
    const project = data.projects.find((p) => p.id === id);
    if (!project) {
        renderNotFound();
        return;
    }
    if (activeProject !== id) taskFilter = "all";
    activeProject = id;
    homeVisible = false;
    const task =
        project.tasks.find((t) => t.id === selectedId) ||
        project.tasks.find((t) => t.status === "ready") ||
        project.tasks.find((t) => t.id === project.goal_task);
    const leaves = project.tasks.filter((t) => t.kind !== "assembly");
    const parents = project.tasks.filter((t) => t.kind === "assembly");
    document.title = `${project.name} — Open Theoretical Physics`;
    const graphNode = (t) =>
        `<button class="graph-node ${t.status === "lean-checked" ? "checked" : ""} ${t.id === task.id ? "selected" : ""}" data-select-task="${t.id}" data-project="${project.id}" data-node="${t.id}" aria-pressed="${t.id === task.id}"><span>${escape(shortTarget(t))}</span><span>${escape(statusNames[t.status] || t.status)}</span></button>`;
    main.innerHTML = `<article class="container project-page"><div class="breadcrumbs"><a href="#problems">All problems</a><span>/</span><span>${escape(project.discipline)}</span></div>
    <header class="project-heading"><div class="overline">Known-result formalization</div><h1>${escape(project.name)}</h1><p>${escape(project.question)}</p><div class="project-status">${badge(project.goal_status === "lean-checked" ? "lean-checked" : "pending", project.goal_status === "lean-checked" ? "Parent theorem checked" : "Parent theorem open")}${badge("pending", `Expert review: ${project.expert_review}`)}<span class="mono">${project.checked_count}/${project.tasks.length} targets checked · ${project.ready_count} ready</span></div></header>
    <div class="project-intro"><div><h2>The model and its limits</h2><p>${escape(project.scope)}</p><p>${escape(project.boundary)}</p><div class="join-links"><a class="text-link" href="${source(project.mapping_path)}">Statement-to-physics mapping</a>${project.review_issue ? `<a class="text-link" href="${issueURL(project.review_issue)}">Expert review Issue</a>` : ""}</div></div><div class="formula-panel"><span class="mono">${escape(project.discipline)}</span><div class="formula">${escape(project.formula)}</div><span class="mono">Under the published assumptions</span></div></div>
    <section class="dependency-panel" aria-labelledby="dependency-title"><div class="dependency-header"><h2 id="dependency-title">The proof, piece by piece.</h2><p>Select a target to inspect its contract.</p></div><div class="dependency-graph" id="dependency-graph"><svg aria-hidden="true"></svg><div class="dependency-leaves">${leaves.map(graphNode).join("")}</div><div class="dependency-parent">${parents.map(graphNode).join("")}</div></div><p class="graph-note">Connections show the published task dependencies. A checked reduction proves that its premises imply the parent; the parent still needs its own proof.${id === "entropy-graphs" ? " TwoEdgeCertificate is an independent construction task." : id === "constant-acceleration" ? " Initial conditions and displacement are independent warm-ups; the parent uses velocity squares and energy scaling." : ""}</p></section>
    <div class="task-workspace" id="tasks"><section class="task-list" aria-labelledby="tasks-title"><h2 id="tasks-title">Proof tasks</h2><div class="task-filter" role="group" aria-label="Filter proof tasks"><button class="filter-tab" data-task-filter="all" aria-pressed="${taskFilter === "all"}">All targets</button><button class="filter-tab" data-task-filter="ready" aria-pressed="${taskFilter === "ready"}">Ready</button><button class="filter-tab" data-task-filter="checked" aria-pressed="${taskFilter === "checked"}">Checked</button></div><div class="task-list-items">${
        project.tasks
            .filter(
                (t) =>
                    taskFilter === "all" ||
                    (taskFilter === "ready" && t.status === "ready") ||
                    (taskFilter === "checked" && t.status === "lean-checked"),
            )
            .map(
                (t) =>
                    `<button class="task-list-item ${t.id === task.id ? "selected" : ""}" data-select-task="${t.id}" data-project="${project.id}" aria-pressed="${t.id === task.id}"><span class="task-title">${escape(t.title)}</span><span class="task-meta">${t.issue ? `#${t.issue}` : escape(t.kind)} ${badge(t.status)}</span></button>`,
            )
            .join("") || '<p class="subtle">No tasks match this filter.</p>'
    }</div></section>
    <section class="task-detail" id="task-detail" aria-labelledby="task-detail-title">${renderTask(project, task)}</section></div>
    <section class="assumptions" aria-labelledby="assumptions-title"><div><h2 id="assumptions-title">Explicit assumptions.</h2><p class="task-description">These belong to the model. A proof contribution keeps them unchanged.</p></div><div>${project.assumptions.map((a) => `<div class="assumption-row"><div class="mono">${escape(a.id)}</div><p>${escape(a.description)}</p></div>`).join("")}</div></section>
    <details class="source-details"><summary>Read the Lean statements <span class="subtle">${escape(project.statements_path.split("/").at(-1))}</span></summary><pre><code>${escape(project.statements)}</code></pre></details>
  </article>`;
    requestAnimationFrame(() => drawDependencies(project));
    resizeObserver?.disconnect();
    resizeObserver = new ResizeObserver(() => drawDependencies(project));
    resizeObserver.observe(document.querySelector("#dependency-graph"));
}

function renderTask(project, task) {
    const statusDescription =
        task.status === "ready"
            ? "Request this task through GitHub and wait for the coordinator to confirm your login before starting."
            : task.status === "lean-checked"
              ? "This exact target passed the local Lean check and transitive axiom audit used for this snapshot."
              : task.status === "blocked"
                ? "This task waits for its published dependencies. You can inspect their exact targets below."
                : ["in-progress", "in-review"].includes(task.status)
                  ? `This task is currently assigned${task.owner ? ` to ${task.owner}` : ""}. Check its Issue for current progress.`
                  : "This snapshot cannot certify the proof or confirm that the task is available. Check the public Issue before working.";
    return `<div class="overline">${difficultyLabel(task)} · ${escape(task.kind)} contract ${task.issue ? `· Issue #${task.issue}` : ""}</div><h2 id="task-detail-title">${escape(task.title)}</h2><div class="badges">${badge(task.status)}</div><p class="task-description">${escape(statusDescription)}</p>
    <div class="target-code"><div class="overline">Exact Lean target</div><span class="target-name">${escape(task.target)}</span><span class="proof-file">${escape(task.proof_path)}</span></div>
    <div class="actions">${task.status === "ready" && task.issue ? `<button class="button button-primary" data-copy="${escape(taskInstruction(data.repository, task.issue))}">${icon("copy")}Copy task for your agent</button><button class="button button-secondary" data-copy="uv run third claim ${task.issue}">Copy claim command</button>` : ""}${task.issue ? `<a class="button button-secondary" href="${issueURL(task.issue)}">Open task Issue</a>` : ""}${task.status === "lean-checked" ? `<a class="button button-secondary" href="${source(task.proof_path)}">Read proof</a>` : ""}</div>
    ${task.guidance ? `<h3>Starting point</h3><p class="task-description">${escape(task.guidance)}</p>` : ""}
    <h3>Generate your brief</h3><div class="terminal"><div class="terminal-header"><span>From your trusted checkout</span><button class="button button-quiet" data-copy="${escape(task.brief_command)}" aria-label="Copy brief command">${icon("copy")}Copy</button></div><div class="terminal-body">${escape(task.brief_command)}</div></div>
    <h3>Dependencies</h3>${task.depends_on.length ? `<div class="task-dependencies">${task.depends_on.map((id) => `<button data-select-task="${id}" data-project="${project.id}">${escape(shortTarget(project.tasks.find((t) => t.id === id)))}</button>`).join("")}</div>` : '<p class="task-description">No prerequisite proof tasks.</p>'}
    <h3>Acceptance criteria</h3><ul>${task.acceptance_criteria.map((c) => `<li>${escape(c)}</li>`).join("")}</ul>
    ${task.axioms ? `<h3>Verified transitive axioms</h3><p class="task-description mono">${escape(task.axioms.join(", ") || "No axioms")}</p>` : ""}`;
}

function drawDependencies(project) {
    const graph = document.querySelector("#dependency-graph");
    if (!graph || activeProject !== project.id) return;
    const svg = graph.querySelector("svg");
    if (matchMedia("(max-width: 800px)").matches) {
        svg.innerHTML = "";
        return;
    }
    const bounds = graph.getBoundingClientRect();
    const leafRows = new Set(
        [...graph.querySelectorAll(".dependency-leaves .graph-node")].map(
            (node) => Math.round(node.getBoundingClientRect().top),
        ),
    );
    if (leafRows.size > 1) {
        svg.innerHTML = "";
        return;
    }
    const nodeBounds = (id) =>
        graph.querySelector(`[data-node="${id}"]`).getBoundingClientRect();
    const paths = [];
    for (const task of project.tasks) {
        if (!task.depends_on.length) continue;
        const end = nodeBounds(task.id);
        for (const dependency of task.depends_on) {
            const start = nodeBounds(dependency);
            const x1 = start.x + start.width / 2 - bounds.x;
            const y1 = start.bottom - bounds.y + 1;
            const x2 = end.x + end.width / 2 - bounds.x;
            const y2 = end.top - bounds.y - 3;
            const mid = (y1 + y2) / 2;
            paths.push(`<path d="M${x1} ${y1}V${mid}H${x2}V${y2}"/>`);
        }
    }
    svg.setAttribute("viewBox", `0 0 ${bounds.width} ${bounds.height}`);
    svg.innerHTML = `<g fill="none" stroke="var(--faint)" stroke-width="1" stroke-dasharray="2 3" vector-effect="non-scaling-stroke">${paths.join("")}</g>`;
}

function renderFooter() {
    document.querySelector("#footer").innerHTML =
        `<div class="container footer-inner"><div class="footer-top"><div><a href="#" class="wordmark">${icon("atom")}Open Theoretical Physics</a><p>A public workspace for precise questions, shared attempts, and Lean-checked proofs.</p></div><div class="footer-links"><div><strong>Research</strong><a href="#problems">Projects and tasks</a><a href="#research">Research backlog</a><a href="#proofs">Proof history</a></div><div><strong>Contribute</strong><a href="#submit-research">Submit research</a><a href="#join">Connect your agent</a><a href="${source("docs/SETUP.md")}">Environment setup</a><a href="${repo()}">GitHub repository</a></div></div></div><div class="footer-bottom"><div class="snapshot-info"><div>SNAPSHOT · ${timestamp(data.generated_at)}${data.coordination_updated_at ? ` · GitHub checked ${timestamp(data.coordination_updated_at)}` : " · GitHub availability not refreshed"}</div><div class="source-line">${data.verification === "local-lean-check" ? "Proof status: local Lean verification" : "Proof status: verification unavailable"} · <a href="${repo()}/commit/${data.revision}">Source ${data.revision.slice(0, 7)}</a> · <a href="${source("LICENSE-CODE")}">MIT</a> / <a href="${source("LICENSE-TEXT")}">CC BY 4.0</a></div></div><div class="theme-switch" role="group" aria-label="Color theme"><button data-theme-choice="system" aria-label="System theme" title="System theme">${icon("monitor")}</button><button data-theme-choice="light" aria-label="Light theme" title="Light theme">${icon("sun")}</button><button data-theme-choice="dark" aria-label="Dark theme" title="Dark theme">${icon("moon")}</button></div></div></div>`;
    syncThemeButtons();
}
function syncThemeButtons() {
    document
        .querySelectorAll("[data-theme-choice]")
        .forEach((b) =>
            b.setAttribute(
                "aria-pressed",
                String(
                    b.dataset.themeChoice ===
                        document.documentElement.dataset.theme,
                ),
            ),
        );
}
function renderNotFound() {
    homeVisible = false;
    main.innerHTML =
        '<div class="container error-state"><h1>Project not found.</h1><p>This project is not in the approved catalog.</p><a class="button button-primary" href="#problems">Browse projects</a></div>';
}
function renderLive() {
    homeVisible = false;
    activeProject = "";
    document.title = "Live activity — Open Theoretical Physics";
    main.innerHTML = liveMarkup(liveState, data);
}
function renderResearchSubmission() {
    homeVisible = false;
    activeProject = "";
    document.title = "Submit research — Open Theoretical Physics";
    main.replaceChildren(document.querySelector("#research-submission-template").content.cloneNode(true));
    const form = main.querySelector("#research-submission-form");
    for (const [name, value] of Object.entries(researchSubmissionValues)) {
        const field = form.elements.namedItem(name);
        if (field) field.value = value;
    }
}
function route() {
    const hash = location.hash;
    if (hash === "#submit-research") {
        resizeObserver?.disconnect();
        renderResearchSubmission();
        window.scrollTo({top: 0, behavior: "instant"});
        document.querySelectorAll(".mobile-menu").forEach(menu => menu.removeAttribute("open"));
        return;
    }
    if (!data) return;
    resizeObserver?.disconnect();
    if (hash === "#live") {
        renderLive();
        window.scrollTo({ top: 0, behavior: "instant" });
    } else if (hash.startsWith("#/project/")) {
        const [id, query] = hash.slice("#/project/".length).split("?");
        renderProject(id, new URLSearchParams(query).get("task"));
        window.scrollTo({ top: 0, behavior: "instant" });
    } else {
        if (!homeVisible) renderHome();
        if (hash && hash !== "#")
            requestAnimationFrame(() => {
                const target = document.getElementById(hash.slice(1));
                if (target?.tagName === "DETAILS") target.open = true;
                target?.scrollIntoView();
            });
        else window.scrollTo({ top: 0, behavior: "instant" });
    }
    document
        .querySelectorAll(".mobile-menu")
        .forEach((menu) => menu.removeAttribute("open"));
}
let toastTimeout;
async function copyText(text, button) {
    try {
        await navigator.clipboard.writeText(text);
        const toast = document.querySelector("#toast");
        toast.textContent = button.id === "copy-agent-prompt"
            ? "Prompt copied. Paste it into your coding agent."
            : "Copied to clipboard";
        toast.classList.add("visible");
        clearTimeout(toastTimeout);
        toastTimeout = setTimeout(() => toast.classList.remove("visible"), 2500);
        button.focus();
    } catch {
        const dialog = document.querySelector("#copy-dialog");
        document.querySelector("#copy-text").value = text;
        dialog.showModal();
        document.querySelector("#copy-text").select();
    }
}
document.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.hasAttribute("data-orbit-toggle")) {
        orbitPaused = !orbitPaused;
        button.closest(".orbit-figure").classList.toggle("is-paused", orbitPaused);
        button.textContent = orbitPaused ? "Resume rotation" : "Pause rotation";
    }
    if (button.hasAttribute("data-refresh-activity")) refreshActivity?.();
    if (button.dataset.copy) copyText(button.dataset.copy, button);
    if (button.dataset.themeChoice) {
        document.documentElement.dataset.theme = button.dataset.themeChoice;
        try {
            localStorage.setItem("otp-theme", button.dataset.themeChoice);
        } catch {}
        syncThemeButtons();
    }
    if (button.dataset.projectFilter) {
        projectFilter = button.dataset.projectFilter;
        filterProjects();
    }
    if (button.hasAttribute("data-clear-search")) {
        projectSearch = "";
        projectFilter = "all";
        document.querySelector("#project-search").value = "";
        filterProjects();
    }
    if (button.dataset.selectTask) {
        const url = projectURL(
            button.dataset.project,
            button.dataset.selectTask,
        );
        history.replaceState(null, "", url);
        renderProject(button.dataset.project, button.dataset.selectTask);
        document.querySelector("#task-detail").scrollIntoView({
            behavior: matchMedia("(prefers-reduced-motion:reduce)").matches
                ? "instant"
                : "smooth",
            block: "start",
        });
    }
    if (button.dataset.taskFilter) {
        taskFilter = button.dataset.taskFilter;
        const [id, query] = location.hash.slice("#/project/".length).split("?");
        const scroll = scrollY;
        renderProject(id, new URLSearchParams(query).get("task"));
        window.scrollTo({ top: scroll, behavior: "instant" });
    }
});
document.addEventListener("input", (event) => {
    if (event.target.form?.id === "research-submission-form") {
        researchSubmissionValues = Object.fromEntries(new FormData(event.target.form));
        event.target.form.querySelector("#submission-copy-fallback").hidden = true;
    }
    if (event.target.id === "project-search") {
        projectSearch = event.target.value;
        filterProjects();
    }
});
document.addEventListener("submit", (event) => {
    if (event.target.id !== "research-submission-form") return;
    event.preventDefault();
    const form = event.target;
    const error = form.querySelector("#submission-error");
    error.hidden = true;
    try {
        const prepared = buildResearchSubmission(
            data?.repository || "Nikchik-coder/open-theoretical-physics-",
            Object.fromEntries(new FormData(form)),
        );
        if (!prepared.needsCopy) {
            window.location.assign(prepared.url);
            return;
        }
        form.querySelector("#research-submission-draft").value = prepared.draft;
        form.querySelector("#copy-research-draft").dataset.copy = prepared.draft;
        form.querySelector("#open-research-draft").href = prepared.url;
        const fallback = form.querySelector("#submission-copy-fallback");
        fallback.hidden = false;
        fallback.focus();
    } catch (problem) {
        error.textContent = problem.message;
        error.hidden = false;
    }
});
window.addEventListener("hashchange", route);
route();
try {
    const response = await fetch("data.json", { cache: "no-cache" });
    if (!response.ok) throw new Error("Could not load the research snapshot.");
    data = await response.json();
    if (data.schema_version !== "public-site/1")
        throw new Error("Unsupported research snapshot.");
    const baseline = structuredClone(data);
    liveState = {
        snapshot: data.live,
        source: "build",
        error: false,
        loading: false,
    };
    renderFooter();
    // Preserve a proposal already being typed while catalog data loads.
    if (location.hash !== "#submit-research") route();
    refreshActivity = startActivity(baseline, (state) => {
        const changed = liveState.snapshot !== state.snapshot;
        liveState = state;
        if (changed) data = applyActivity(baseline, state.snapshot);
        const scroll = scrollY;
        const focused = document.activeElement?.id;
        const selection = focused
            ? [
                  document.activeElement.selectionStart,
                  document.activeElement.selectionEnd,
              ]
            : null;
        if (location.hash === "#live") renderLive();
        else if (changed && homeVisible) renderHome();
        else if (homeVisible) {
            const summary = document.querySelector(".live-home");
            if (summary)
                summary.innerHTML = liveSummary(liveState, data.repository);
        } else if (changed && activeProject) {
            const task = new URLSearchParams(location.hash.split("?")[1]).get(
                "task",
            );
            renderProject(activeProject, task);
        }
        window.scrollTo({ top: scroll, behavior: "instant" });
        if (focused) {
            const element = document.getElementById(focused);
            element?.focus({ preventScroll: true });
            if (selection?.[0] != null && element?.setSelectionRange)
                element.setSelectionRange(...selection);
        }
    });
    document.fonts.ready.then(() => {
        if (location.hash.startsWith("#/project/")) {
            const id = location.hash.slice("#/project/".length).split("?")[0];
            const project = data.projects.find((p) => p.id === id);
            if (project) drawDependencies(project);
        }
    });
} catch (error) {
    if (location.hash !== "#submit-research") {
        main.innerHTML = `<div class="container error-state"><h1>The catalog is unavailable.</h1><p>${escape(error.message)}</p><a class="button button-primary" href="https://github.com/Nikchik-coder/open-theoretical-physics-">Browse on GitHub</a></div>`;
        if (joinPanel) main.querySelector(".error-state").append(joinPanel);
    }
}
