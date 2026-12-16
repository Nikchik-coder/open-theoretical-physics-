// Reviewed preparation never supplies formal verification evidence.
const escape = (value = "") => String(value).replace(/[&<>"']/g,
    (c) => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"})[c]);
const labels = {
    ready: "Ready to claim", blocked: "Prior research review pending",
    "in-progress": "Claimed", "in-review": "Awaiting research review",
    reviewed: "Research contribution reviewed", unpublished: "Not yet published",
    unverified: "Review refresh pending", expired: "Claim expired · check GitHub",
    "awaiting-author": "Reviewed · author agreement pending",
};
const approvalLabels = {
    "author-provided": "Author supplied this plan", approved: "Author approved this version",
    "awaiting-author": "Author agreement pending", "changes-requested": "Author requested changes",
    withdrawn: "Author withdrew agreement",
};
const list = (items) => `<ul>${items.map(x => `<li>${escape(x)}</li>`).join("")}</ul>`;

export function taskInstruction(repository, issue, track = "proof") {
    const preparation = track === "preparation";
    const instructions = `https://raw.githubusercontent.com/${repository}/main/AGENTS.md`;
    const prompt = `Help me claim ${preparation ? "research " : ""}Issue #${issue} only. ` +
        `Read ${instructions} and follow it. Check availability on GitHub. ` +
        "If unavailable, report that and stop without choosing another task. " +
        "Ask before posting a claim. Wait for the coordinator to confirm ownership before starting.";
    return preparation
        ? prompt + " Follow docs/RESEARCH.md and the preparation brief. Keep the scientific question open."
        : prompt;
}

// Discovery combines both tracks; formal verification records remain separate.
export function catalogProjects(data, filter = "all", search = "") {
    const projects = [
        ...data.projects.map(project => ({...project, track: "proof", href: `#/project/${encodeURIComponent(project.id)}`})),
        ...(data.preparation || []).map(program => ({
            ...program, track: "preparation", name: program.title,
            discipline: "Open research", summary: program.question, goal_status: "open",
            ready_count: program.tasks.filter(task => task.status === "ready" && task.issue).length,
            href: `#research-program-${encodeURIComponent(program.id)}`,
        })),
    ];
    const query = search.trim().toLowerCase();
    return projects.filter(project => {
        const text = [project.name, project.question, project.discipline,
            project.track === "preparation" ? "research preparation" : "formal proof",
            ...project.tasks.flatMap(task => [task.title, task.id, task.target, task.kind, task.milestone, task.deliverable])
        ].filter(Boolean).join(" ").toLowerCase();
        return text.includes(query) && (
            filter === "all" || (filter === "ready" && project.ready_count > 0) ||
            (filter === "checked" && project.track === "proof" && project.goal_status === "lean-checked")
        );
    });
}

export function catalogReadyTasks(data) {
    const priority = {starter: 0, standard: 1, advanced: 2};
    return catalogProjects(data).flatMap(project => project.tasks
        .filter(task => task.status === "ready" && Number.isSafeInteger(task.issue) && task.issue > 0)
        .map(task => ({...task, project, href: project.track === "proof"
            ? `${project.href}?task=${encodeURIComponent(task.id)}`
            : `#research-${encodeURIComponent(project.id)}-${encodeURIComponent(task.id)}`})))
        .sort((a, b) => (priority[a.difficulty] ?? 3) - (priority[b.difficulty] ?? 3) || a.issue - b.issue);
}

export function readyTasksMarkup(data) {
    const tasks = catalogReadyTasks(data);
    if (!tasks.length) {
        return `<p>No tasks are confirmed available. <a class="text-link" href="https://github.com/${escape(data.repository)}/issues">Check GitHub</a></p>`;
    }
    return tasks.map(task => {
        const research = task.project.track === "preparation";
        const label = research ? "Research" : task.difficulty === "starter" ? "Starter proof" : "Proof";
        const prompt = taskInstruction(data.repository, task.issue, task.project.track);
        const title = escape(task.title);
        return `<div class="ready-row">
          <a class="task-preview" href="${escape(task.href)}">
            <span class="task-type">${label}</span><span>${title}</span>
          </a>
          <button class="button button-small button-secondary" id="copy-task-${task.issue}"
              data-copy="${escape(prompt)}" aria-label="Copy prompt for ${title}">Copy prompt</button>
        </div>`;
    }).join("");
}

export function buildResearchSubmission(repository, fields) {
    if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(repository)) throw new Error("Invalid repository.");
    const labels = {
        title: "Research title", question: "Question and intended scope",
        assumptions: "Evidence, assumptions and references", decomposition_route: "Starting route",
        decomposition: "Task breakdown or help needed", deep_research: "Deep research needed first",
        scope: "What remains open?",
    };
    const values = Object.fromEntries(Object.keys(labels).map(key => [key, String(fields[key] || "").trim()]));
    for (const key of Object.keys(labels).filter(key => key !== "deep_research")) {
        if (!values[key]) throw new Error(`Please complete: ${labels[key]}.`);
    }
    if (values.title.length > 180) throw new Error("Please keep the research title under 181 characters.");
    if (!["I will provide a high-level decomposition", "I would like help drafting a decomposition for my approval", "Research is needed before I choose a decomposition route"].includes(values.decomposition_route)) {
        throw new Error("Please choose one of the starting routes.");
    }
    const base = `https://github.com/${repository}/issues/new`;
    const title = values.title.startsWith("[Goal]") ? values.title : `[Goal] ${values.title}`;
    const parameters = new URLSearchParams({template: "research-goal.yml", ...values, title});
    const prefilled = `${base}?${parameters}`;
    const draft = Object.entries(labels).map(([key, label]) => `## ${label}\n\n${values[key] || "Not requested."}`).join("\n\n");
    const needsCopy = prefilled.length > 7000;
    return {url: needsCopy ? `${base}?${new URLSearchParams({title})}` : prefilled, draft, needsCopy};
}

export function researchMarkup(data) {
    const repo = `https://github.com/${data.repository}`;
    const source = (path) => `${repo}/blob/${data.revision}/${path}`;
    return `<section class="section container preparation-section" id="preparation" aria-labelledby="preparation-title">
      <div class="section-heading"><h1 id="preparation-title">Research tasks</h1><p>Investigate an open question or break it into smaller tasks. No Lean setup needed.</p></div>
      <details class="source-details" id="bring-a-question">
        <summary>How to submit a research question</summary>
        <div class="static-task">
        <p><strong>Provide your own plan.</strong> Submit a high-level decomposition. For each stage, state its question, expected output, review criteria, dependencies and assumptions, and why it helps. Explain how the stages fit together and identify the hardest gap. Plain language is enough to start.</p>
        <p><strong>Ask for help drafting it.</strong> Share the question, evidence, constraints and where you are stuck. Contributors propose a plan for your approval before it unlocks follow-up work. You can request changes.</p>
        <p><strong>Research needed first?</strong> Request a deep-research task before planning. A contributor investigates a bounded question, checks sources and competing explanations, and recommends what can happen next. A supported obstruction or inconclusive outcome can earn review credit.</p>
        <p class="subtle">Author agreement confirms scope. Independent review grants contribution credit, including useful negative findings. Neither establishes a proof. Unknowns and alternative approaches are welcome.</p>
        <div class="actions"><a class="button button-primary" href="#submit-research">Submit a question or your plan</a><a class="text-link" href="${source("docs/RESEARCH.md")}#bring-a-research-question">Requirements and example</a></div>
        </div>
      </details>
      ${(data.preparation || []).map((program) => `<article class="preparation-program" id="research-program-${escape(program.id)}">
        <div class="small-heading"><h3>${escape(program.title)}</h3><span class="badge pending">Scientific question open</span></div>
        <p>${escape(program.question)}</p><p class="subtle">${escape(program.scope)}</p>
        ${program.intake ? `<p class="subtle">Brought by @${escape(program.intake.researcher)} · ${program.intake.decomposition_route === "author-provided" ? "Author provides the initial plan" : "Assisted planning for author approval"} · <a class="text-link" href="${repo}/issues/${program.intake.source_issue}">Original question</a></p>` : ""}
        <details class="source-details"><summary>Evidence, uncertainties and sources · contract v${program.version}</summary><div class="static-task"><h4>Known evidence</h4>${list(program.known)}<h4>Unresolved questions</h4>${list(program.uncertainties)}<h4>Sources</h4><ul>${program.sources.map((s)=>`<li><a class="text-link" href="${escape(s.url)}">${escape(s.title)}</a> · ${escape(s.version)}<p>${escape(s.relevance)}</p></li>`).join("")}</ul></div></details>
        ${program.tasks.map((task) => `<details class="source-details research-task" id="research-${program.id}-${task.id}"><summary>${escape(task.title)} · ${escape(labels[task.status] || task.status)}</summary><div class="static-task">
          <p><span class="badge">${escape(task.kind)}</span> Assigned reviewer: @${escape(task.reviewer)}${task.owner ? ` · Claimed by @${escape(task.owner)}` : ""}</p>
          <p><strong>Milestone:</strong> ${escape(task.milestone)}</p><p><strong>Deliverable:</strong> ${escape(task.deliverable)}</p>
          ${task.research_brief ? `<div class="method-note"><h4>Deep research brief</h4><p><strong>Question:</strong> ${escape(task.research_brief.question)}</p><p><strong>Decision to inform:</strong> ${escape(task.research_brief.decision_to_inform)}</p>${list(task.research_brief.search_scope)}<p><strong>Stopping rule:</strong> ${escape(task.research_brief.stopping_rule)}</p><p>Deliver a search/method log, source-linked findings with applicability and limitations, a synthesis and a next-step recommendation. <a class="text-link" href="${source("docs/RESEARCH.md")}#deep-research-before-further-progress">Deep-research requirements</a></p></div>` : ""}
          <p><strong>Preparation dependencies:</strong> ${escape(task.depends_on.join(", ") || "None")}</p>
          <h4>Review criteria</h4>${list(task.acceptance_criteria)}<pre><code>${escape(task.brief_command)}</code></pre>
          <div class="actions">${task.issue ? `<a class="button button-secondary" href="${repo}/issues/${task.issue}">Open task #${task.issue}</a>` : `<p class="subtle">This milestone has not been published as a claimable Issue.</p>`}${task.status === "ready" && task.issue ? `<button class="button button-primary" data-copy="${escape(taskInstruction(data.repository, task.issue, "preparation"))}">Copy task for your agent</button>` : ""}</div>
          <h4>Contribution record</h4>${task.contributions.length ? task.contributions.map((r)=>`<p><a class="text-link" href="${source(r.path)}">@${escape(r.submission.author)} · attempt ${r.submission.attempt}</a> · ${escape(r.review ? r.review.decision : "awaiting review")}${r.review ? ` · <a class="text-link" href="${escape(r.review.reference)}">Review by @${escape(r.review.reviewer)}</a>` : ""}${approvalLabels[r.author_approval_status] ? `<br>${escape(approvalLabels[r.author_approval_status])}${r.author_approval ? ` · <a class="text-link" href="${escape(r.author_approval.reference)}">Author’s response</a>` : ""}` : ""}<br>${escape(r.submission.summary)}</p>`).join("") : `<p class="subtle">No submitted artifacts in this build. Alternative approaches and substantiated negative findings are welcome.</p>`}
        </div></details>`).join("")}
      </article>`).join("")}
      <div class="actions"><a class="button button-secondary" href="#submit-research">Propose a research question</a><a class="text-link" href="${source("docs/RESEARCH.md")}">Preparation and review guide</a></div>
      <p class="graph-note">Post a progress update every 72 hours. Each task allows up to 14 days. Reviewed research earns credit. Proposed proof steps still need Lean verification.</p>
    </section>`;
}
