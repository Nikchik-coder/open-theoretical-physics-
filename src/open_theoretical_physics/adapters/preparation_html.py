"""Readable preparation tasks for visitors without JavaScript."""

from html import escape


def render_preparation(snapshot: dict) -> str:
    repo = "https://github.com/" + snapshot["repository"]
    programs = []
    for program in snapshot.get("preparation", []):
        tasks = []
        for task in program["tasks"]:
            issue = task["issue"]
            link = (
                f'<a href="{escape(repo)}/issues/{issue}">Open research Issue #{issue}</a>'
                if issue
                else "Not published as a claimable Issue yet."
            )
            criteria = "".join(f"<li>{escape(c)}</li>" for c in task["acceptance_criteria"])
            contributions = "".join(
                f'<li><a href="{escape(repo)}/blob/{escape(snapshot["revision"])}/'
                f'{escape(r["path"])}">@{escape(r["submission"]["author"])} · '
                f"attempt {r['submission']['attempt']}</a> · "
                f"{escape(r['review']['decision'] if r['review'] else 'awaiting review')}</li>"
                for r in task["contributions"]
            )
            tasks.append(
                f'<details class="source-details" id="research-{program["id"]}-{task["id"]}">'
                f"<summary>{escape(task['title'])} · {escape(task['status'])}</summary>"
                f'<div class="static-task"><p>{link}</p><p>Kind: {escape(task["kind"])}. '
                f"Reviewer: @{escape(task['reviewer'])}. "
                f"Owner: {escape(task['owner'] or 'No confirmed owner')}.</p>"
                f"<p><strong>Milestone:</strong> {escape(task['milestone'])}</p>"
                f"<p><strong>Deliverable:</strong> {escape(task['deliverable'])}</p>"
                "<p>Preparation dependencies: "
                f"{escape(', '.join(task['depends_on']) or 'None')}</p>"
                f"<ul>{criteria}</ul><pre><code>{escape(task['brief_command'])}</code></pre>"
                "<p>Post /claim on the Issue when ready and wait for confirmed ownership. "
                f"No Lean installation is required for preparation.</p><ul>{contributions}</ul>"
                "</div></details>"
            )
        sources = "".join(
            f'<li><a href="{escape(s["url"])}">{escape(s["title"])}</a> · '
            f"{escape(s['version'])}</li>"
            for s in program["sources"]
        )
        gaps = "".join(f"<li>{escape(item)}</li>" for item in program["uncertainties"])
        programs.append(
            f'<article class="preparation-program"><h3>{escape(program["title"])}</h3>'
            f"<p>Scientific question open · contract v{program['version']}</p>"
            f"<p>{escape(program['question'])}</p><p>{escape(program['scope'])}</p>"
            f"<h4>Unresolved questions</h4><ul>{gaps}</ul><h4>Sources</h4><ul>{sources}</ul>"
            + "".join(tasks)
            + "</article>"
        )
    return (
        '<section class="section container" id="preparation"><h2>Research preparation</h2>'
        "<p>Help formulate questions, investigate assumptions and propose useful decompositions. "
        "Reviewed preparation earns attribution; it does not verify a theorem. "
        "Proposed dependencies are not Lean-checked reductions.</p>"
        + "".join(programs)
        + f'<p><a href="{escape(repo)}/blob/main/docs/RESEARCH.md">Preparation and review guide</a>'
        f' · <a href="{escape(repo)}/issues/new?template=research-goal.yml">'
        "Propose a research question</a></p></section>"
    )
