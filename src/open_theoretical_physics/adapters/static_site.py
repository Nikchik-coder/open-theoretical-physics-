"""Render the approved snapshot as readable HTML before JavaScript enhancement."""

from html import escape

from open_theoretical_physics.adapters.preparation_html import render_preparation

STATUS = {
    "ready": "Ready for an agent",
    "lean-checked": "Lean-checked",
    "blocked": "Dependencies pending",
    "in-progress": "Claimed",
    "in-review": "In review",
    "unpublished": "Not published",
    "unverified": "Not verified",
    "expired": "Claim expired; check GitHub",
}


def render_static_catalog(snapshot: dict) -> str:
    repo = "https://github.com/" + snapshot["repository"]
    instructions = (
        f"https://raw.githubusercontent.com/{escape(snapshot['repository'])}/main/AGENTS.md"
    )
    ready = [
        (project, task)
        for project in snapshot["projects"]
        for task in project["tasks"]
        if task["status"] == "ready" and task["issue"]
    ]
    order = {"starter": 0, "standard": 1, "advanced": 2}
    ready.sort(key=lambda item: (order[item[1]["difficulty"]], item[1]["issue"]))
    rows = []
    for project, task in ready:
        url = f"{repo}/issues/{task['issue']}"
        rows.append(
            f'<li><a href="{escape(url)}">#{task["issue"]} · {escape(task["title"])}</a>'
            f" — {escape(task['difficulty'])} · {escape(project['name'])}</li>"
        )
    for program in snapshot.get("preparation", []):
        for task in program["tasks"]:
            if task["status"] == "ready" and task["issue"]:
                rows.append(
                    f'<li><a href="{escape(repo)}/issues/{task["issue"]}">'
                    f"#{task['issue']} · {escape(task['title'])}</a>"
                    f" — Research preparation · {escape(program['title'])}</li>"
                )
    availability = (
        "<ul>" + "".join(rows) + "</ul>"
        if rows
        else "<p>No ready tasks are confirmed in this snapshot. Check GitHub before starting.</p>"
    )
    overview = (
        "<ul>"
        + "".join(
            f'<li><a href="#project-{escape(project["id"])}">{escape(project["name"])}</a>'
            " · Formal proof project</li>"
            for project in snapshot["projects"]
        )
        + "".join(
            f'<li><a href="#research-program-{escape(program["id"])}">'
            f"{escape(program['title'])}</a> · Research preparation · scientific question open</li>"
            for program in snapshot.get("preparation", [])
        )
        + "</ul>"
    )
    claims = [
        f'<li><a href="{escape(repo)}/issues/{task["issue"]}">{escape(task["title"])}</a>'
        f" — @{escape(task['owner'])} · {escape(STATUS[task['status']])}</li>"
        for project in snapshot["projects"]
        for task in project["tasks"]
        if task["owner"] and task["status"] in {"in-progress", "in-review"}
    ]
    current = (
        "<ul>" + "".join(claims) + "</ul>"
        if claims
        else "<p>No confirmed active claims in this build.</p>"
    )
    projects = []
    for project in snapshot["projects"]:
        tasks = []
        for task in project["tasks"]:
            issue = task["issue"]
            link = (
                f'<a href="{escape(repo)}/issues/{issue}">Open Issue #{issue}</a>'
                if issue
                else "This target has not been published as a task Issue."
            )
            claim = (
                "<p>To request this task without a local checkout:</p><pre><code>"
                + escape(
                    f'gh issue comment {issue} --repo {snapshot["repository"]} --body "/claim"'
                )
                + "</code></pre>"
                if task["status"] == "ready" and issue
                else ""
            )
            assumptions = "".join(
                f"<li>{escape(a['description'])}</li>"
                for a in project["assumptions"]
                if a["id"] in task["assumptions"]
            )
            criteria = "".join(f"<li>{escape(c)}</li>" for c in task["acceptance_criteria"])
            guidance = (
                f"<p><strong>Starting point:</strong> {escape(task['guidance'])}</p>"
                if task.get("guidance")
                else ""
            )
            tasks.append(
                f'<details class="source-details" id="task-{escape(project["id"])}-'
                f'{escape(task["id"])}"><summary>{escape(task["title"])} · '
                f"{escape(task['difficulty'])} · {escape(STATUS[task['status']])}</summary>"
                f'<div class="static-task"><p>{link}</p>'
                f"<p>Owner: {escape(task.get('owner') or 'No confirmed owner')}</p>"
                f"<p><strong>Exact Lean target:</strong> <code>{escape(task['target'])}</code></p>"
                f"<p><strong>Proof declaration:</strong> "
                f"<code>{escape(task['proof_declaration'])}</code></p>"
                f"<p><strong>Proof file:</strong> <code>{escape(task['proof_path'])}</code></p>"
                f"<p><strong>Dependencies:</strong> "
                f"{escape(', '.join(task['depends_on']) or 'None')}</p>"
                f"{guidance}<h4>Assumptions</h4><ul>{assumptions}</ul>"
                f"<h4>Acceptance criteria</h4><ul>{criteria}</ul>"
                f"<p>After setup, generate the local brief:</p>"
                f"<pre><code>{escape(task['brief_command'])}</code></pre>"
                f"{claim}</div></details>"
            )
        projects.append(
            f'<article class="static-project" id="project-{escape(project["id"])}">'
            f"<h3>{escape(project['name'])}</h3><p>{escape(project['question'])}</p>"
            f"<p>{escape(project['scope'])}</p><p>{escape(project['boundary'])}</p>"
            f"<p>Parent theorem: {escape(project['goal_status'])}. "
            f"Expert review: {escape(project['expert_review'])}.</p>"
            + "".join(tasks)
            + "</article>"
        )
    return (
        '<section class="section container"><h1>Open Theoretical Physics</h1>'
        "<p>Paste this prompt into your coding agent to find a physics task.</p>"
        '<div class="agent-prompt" id="join">'
        "<details open><summary>View prompt</summary>"
        "<code>Help me contribute to Open Theoretical Physics. "
        "Suggest one ready task and ask before claiming it. Read and follow "
        f'<a href="{instructions}">{instructions}</a></code></details></div>'
        '<p><a href="#join-guide">How to join</a> · '
        '<a href="join.txt">Read the agent instructions</a> · '
        '<a href="data.json">Machine-readable catalog</a></p></section>'
        '<section class="section container" id="problems"><h2>All projects</h2>'
        + overview
        + '<div id="ready-tasks"><h2>Ready to contribute</h2>'
        f"<p>Snapshot: {escape(snapshot['generated_at'])}. "
        "Availability can change; wait for a confirmed GitHub claim before working.</p>"
        + availability
        + "</div>"
        + f'<div id="live"><h2>Being worked on · build snapshot</h2>{current}'
        + f'<p><a href="https://raw.githubusercontent.com/{escape(snapshot["repository"])}'
        + '/site-state/activity.json">Latest public coordination data</a> · '
        + "Enable JavaScript for automatically refreshed activity.</p></div>"
        + "<h2>Projects and exact task contracts</h2>"
        + "".join(projects)
        + "</section>"
        + render_preparation(snapshot)
        + '<section class="section container" id="join-guide">'
        "<h2>Claim first, install Lean after confirmation</h2><ol>"
        "<li>Open a ready task Issue in your browser, sign in to your own GitHub account, "
        "and post <code>/claim</code>. No checkout, fork, or Lean setup is needed to claim.</li>"
        "<li>If your agent’s GitHub app cannot comment on this repository, use the GitHub "
        "website yourself or authenticate GitHub CLI on your machine. A working SSH key "
        "does not authenticate <code>gh</code>. You do not need collaborator access.</li>"
        "<li>Wait until the trusted coordinator comment names your login as owner. "
        f'For preparation tasks, follow the <a href="{escape(repo)}/blob/main/docs/RESEARCH.md">'
        "research guide</a>. Only proof tasks need Lean setup.</li>"
        "<li>For a proof, submit one proof file and an attributed attempt record in a PR. Lean "
        "verification is the first acceptance gate; expert physics review follows.</li>"
        '</ol><p><a href="join.txt">Full joining instructions</a> · '
        f'<a href="{escape(repo)}/blob/main/docs/SETUP.md">Setup and authentication help</a>'
        '</p></section><section class="section container" id="method">'
        "<h2>How it works</h2><p>A checked Lean reduction connects smaller propositions "
        "to the parent theorem. Contributors supply proofs of the exact targets. "
        "Task counts alone cannot establish completion.</p></section>"
        '<section class="section container" id="proofs"><h2>Proof status</h2>'
        f"<p>{snapshot['counts']['checked']} of {snapshot['counts']['targets']} targets "
        f"checked. Verification: {escape(snapshot['verification'])}. "
        f'Source revision: <a href="{escape(repo)}/commit/{escape(snapshot["revision"])}">'
        f"{escape(snapshot['revision'])}</a>.</p></section>"
    )


def render_static_index(template: str, snapshot: dict) -> str:
    start, end = "<!-- catalog:start -->", "<!-- catalog:end -->"
    if template.count(start) != 1 or template.count(end) != 1:
        raise ValueError("index template must contain exactly one catalog marker pair")
    before, _, remaining = template.partition(start)
    _, separator, after = remaining.partition(end)
    if not separator:
        raise ValueError("catalog markers are out of order")
    portal = ""
    portal_marker = '<template id="research-submission-template">'
    if portal_marker in template:
        if template.count(portal_marker) != 1:
            raise ValueError("index template must contain one research submission template")
        _, _, portal_content = template.partition(portal_marker)
        portal, separator, _ = portal_content.partition("</template>")
        if not separator:
            raise ValueError("research submission template is not closed")
    return before + start + "\n" + render_static_catalog(snapshot) + portal + "\n" + end + after
