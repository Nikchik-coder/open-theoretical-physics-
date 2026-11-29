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
            brief = task.get("research_brief")
            research = (
                '<div class="method-note"><h4>Deep research brief</h4>'
                f"<p><strong>Question:</strong> {escape(brief['question'])}</p>"
                f"<p><strong>Decision to inform:</strong> {escape(brief['decision_to_inform'])}</p>"
                "<ul>"
                + "".join(f"<li>{escape(item)}</li>" for item in brief["search_scope"])
                + f"</ul><p><strong>Stopping rule:</strong> {escape(brief['stopping_rule'])}</p>"
                "<p>Deliver a search/method log, source-linked findings with applicability and "
                "limitations, synthesis and a next-step recommendation.</p></div>"
                if brief
                else ""
            )
            contributions = "".join(
                f'<li><a href="{escape(repo)}/blob/{escape(snapshot["revision"])}/'
                f'{escape(r["path"])}">@{escape(r["submission"]["author"])} · '
                f"attempt {r['submission']['attempt']}</a> · "
                f"{escape(r['review']['decision'] if r['review'] else 'awaiting review')}"
                + (
                    " · Author agreement: " + escape(r["author_approval_status"].replace("-", " "))
                    if r.get("author_approval_status", "not-required") != "not-required"
                    else ""
                )
                + (
                    f' · <a href="{escape(r["author_approval"]["reference"])}">'
                    "Author’s response</a>"
                    if r.get("author_approval")
                    else ""
                )
                + "</li>"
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
                + research
                + "<p>Preparation dependencies: "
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
        intake = program.get("intake")
        origin = (
            f"<p>Brought by @{escape(intake['researcher'])} · "
            f"{escape(intake['decomposition_route'])} · "
            f'<a href="{escape(repo)}/issues/{intake["source_issue"]}">Original question</a></p>'
            if intake
            else ""
        )
        programs.append(
            f'<article class="preparation-program"><h3>{escape(program["title"])}</h3>'
            f"<p>Scientific question open · contract v{program['version']}</p>"
            f"<p>{escape(program['question'])}</p><p>{escape(program['scope'])}</p>"
            f"<h4>Unresolved questions</h4><ul>{gaps}</ul><h4>Sources</h4><ul>{sources}</ul>"
            + origin
            + "".join(tasks)
            + "</article>"
        )
    return (
        '<section class="section container" id="preparation"><h2>Research preparation</h2>'
        "<p>Help formulate questions, investigate assumptions and propose useful decompositions. "
        "Reviewed preparation earns attribution; it does not verify a theorem. "
        "Proposed dependencies are not Lean-checked reductions.</p>"
        '<div class="preparation-program" id="bring-a-question">'
        "<h3>Bring your research question</h3>"
        "<p><strong>Provide your own plan.</strong> A high-level decomposition is enough. "
        "For each stage, state its question, expected output, review criteria, dependencies "
        "and assumptions, and why it helps. Explain how the stages fit together and name "
        "the hardest gap.</p>"
        "<p><strong>Ask for help drafting it.</strong> Share the question, evidence, constraints "
        "and where you are stuck. Contributors propose a plan for your approval before "
        "it unlocks follow-up work. You can request changes.</p>"
        "<p><strong>Research needed first?</strong> Request a deep-research task before planning. "
        "A contributor investigates a bounded question, checks sources and competing explanations, "
        "and recommends what can happen next. A supported obstruction or inconclusive outcome "
        "can earn review credit.</p>"
        "<p>Author agreement confirms scope. Independent review grants contribution credit, "
        "including useful negative findings. Neither establishes a proof. "
        "Plain language, unknowns and alternative approaches are welcome.</p>"
        f'<p><a href="{escape(repo)}/issues/new?template=research-goal.yml">'
        "Submit a question or your plan</a> · "
        f'<a href="{escape(repo)}/blob/main/docs/RESEARCH.md#bring-a-research-question">'
        "Requirements and example</a></p></div>"
        + "".join(programs)
        + f'<p><a href="{escape(repo)}/blob/main/docs/RESEARCH.md">Preparation and review guide</a>'
        f' · <a href="{escape(repo)}/issues/new?template=research-goal.yml">'
        "Propose a research question</a></p></section>"
    )
