import copy
import json
from html.parser import HTMLParser
from pathlib import Path

import pytest

from open_theoretical_physics.adapters.public_site import PublicGitHubSnapshot, site_content
from open_theoretical_physics.adapters.static_site import render_static_catalog, render_static_index
from open_theoretical_physics.application import build_site_snapshot
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.coordination import CoordinatorConfig, TaskState, state_body
from open_theoretical_physics.domain import checked_report_tasks


class PortalParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.main = False
        self.portal = False
        self.forms = []
        self.fields = {}
        self.labels = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "main":
            self.main = True
        if self.main and tag == "form" and attrs.get("id") == "research-submission-form":
            self.portal = True
            self.forms.append(attrs)
        if self.portal and tag in {"input", "textarea", "select"}:
            if attrs.get("name"):
                self.fields[attrs["name"]] = attrs
        if self.portal and tag == "label":
            self.labels.add(attrs.get("for"))

    def handle_endtag(self, tag):
        if tag == "form":
            self.portal = False
        if tag == "main":
            self.main = False


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAIN = (ROOT / "lean/lean-toolchain").read_text().strip()


@pytest.fixture
def projects():
    return load_catalog(ROOT)


def report_for(projects, checked):
    return {
        "schema_version": "catalog-check/1",
        "projects": [
            {
                "schema_version": "lean-check/1",
                "project": project.id,
                "toolchain": TOOLCHAIN,
                "tasks": [
                    {
                        "task": task.id,
                        "target": task.target,
                        "declaration": task.proof_declaration,
                        "status": "lean-checked",
                        "axioms": ["propext"],
                    }
                    for task in project.tasks
                    if task.id in checked
                ],
                "open_tasks": [task.id for task in project.tasks if task.id not in checked],
                "goal": "lean-checked",  # Deliberately untrusted; the exact parent decides.
                "expert_review": "endorsed",  # Display must use the approved project contract.
            }
            for project in projects.values()
        ],
    }


def snapshot(projects, report, publications=None, content=None):
    return build_site_snapshot(
        projects,
        report,
        publications or {},
        content or site_content(ROOT),
        toolchain=TOOLCHAIN,
        generated_at="2026-11-29T06:00:00+00:00",
        revision="a" * 40,
        repository="owner/research",
    )


def test_closed_issue_without_lean_evidence_does_not_count(projects):
    publications = {"tasks": {"entropy-graphs:cut-nonnegative": {"status": "accepted", "issue": 9}}}
    result = snapshot(projects, None, publications)
    assert result["counts"]["checked"] == 0
    graph = next(p for p in result["projects"] if p["id"] == "entropy-graphs")
    assert graph["tasks"][0]["status"] == "unverified"
    assert graph["goal_status"] == "open"


def test_claimed_parent_completion_does_not_replace_its_proof(projects):
    result = snapshot(projects, report_for(projects, {"energy-derivative"}))
    oscillator = result["projects"][0]
    assert oscillator["checked_count"] == 1
    assert oscillator["goal_status"] == "open"
    assert oscillator["expert_review"] == "pending"


@pytest.mark.parametrize("field", ["target", "declaration", "status", "axioms", "toolchain"])
def test_invalid_report_cannot_be_published_as_verified(projects, field):
    report = report_for(projects, {"energy-derivative"})
    result = report["projects"][0]
    if field == "toolchain":
        result["toolchain"] = "unapproved-toolchain"
    elif field == "axioms":
        result["tasks"][0]["axioms"] = ["sorryAx"]
    else:
        result["tasks"][0][field] = "Wrong.Target"
    with pytest.raises(ValueError):
        checked_report_tasks(projects["harmonic-oscillator"], report, TOOLCHAIN)


def test_report_must_account_for_missing_proofs(projects):
    report = report_for(projects, {"energy-derivative"})
    report["projects"][0]["open_tasks"] = []
    with pytest.raises(ValueError, match="every task"):
        snapshot(projects, report)


def test_report_rejects_duplicate_verified_task(projects):
    report = report_for(projects, {"energy-derivative"})
    report["projects"][0]["tasks"] *= 2
    with pytest.raises(ValueError, match="duplicate verified task"):
        snapshot(projects, report)


def test_unproved_dependencies_block_a_published_ready_task(projects):
    publications = {
        "tasks": {"harmonic-oscillator:energy-conservation": {"status": "ready", "issue": 5}}
    }
    result = snapshot(projects, report_for(projects, set()), publications)
    parent = next(t for t in result["projects"][0]["tasks"] if t["id"] == "energy-conservation")
    assert parent["status"] == "blocked"
    assert result["counts"]["ready"] == 0


def test_editorial_copy_cannot_override_research_contract(projects):
    content = site_content(ROOT)
    content["projects"]["harmonic-oscillator"].update(
        expert_review="endorsed", goal_task="energy-derivative", classification="open-problem"
    )
    result = snapshot(projects, report_for(projects, {"energy-derivative"}), content=content)
    assert result["projects"][0]["expert_review"] == "pending"
    assert result["projects"][0]["goal_status"] == "open"
    assert result["projects"][0]["classification"] == "known-result"


def test_site_ignores_a_forged_coordinator_comment():
    config = CoordinatorConfig(
        repository="owner/research", operator="owner", projects=("entropy-graphs",)
    )
    key = "entropy-graphs:cut-complement"

    class ReadOnlyGitHub:
        def issues(self):
            return [{"number": 10, "user": {"login": "owner"}, "body": f"<!-- otp-task:{key} -->"}]

        def comments(self, issue):
            return [
                {
                    "id": 1,
                    "user": {"login": "stranger"},
                    "body": state_body(key, TaskState(status="accepted"), "forged"),
                }
            ]

    result = PublicGitHubSnapshot(ReadOnlyGitHub(), config).read(updated_at="now", proof_prs=[])
    assert result["tasks"] == {}
    assert result["activity"] == []


def test_offline_build_never_guesses_github_task_availability(projects):
    report = report_for(projects, {"energy-derivative"})
    result = snapshot(projects, copy.deepcopy(report))
    assert result["counts"]["ready"] == 0
    assert result["coordination_updated_at"] is None
    assert len(result["backlog"]) == 8


def test_checked_starter_warmups_do_not_mark_the_parent_checked(projects):
    result = snapshot(
        projects, report_for(projects, {"initial-conditions", "displacement-formula"})
    )
    project = next(p for p in result["projects"] if p["id"] == "constant-acceleration")
    assert project["checked_count"] == 2
    assert project["goal_status"] == "open"
    assert project["tasks"][0]["difficulty"] == "starter"
    assert project["tasks"][0]["guidance"]


def test_homepage_prompt_is_readable_before_the_catalog_without_javascript(projects):
    template = (ROOT / "web/index.html").read_text()
    html = render_static_index(template, snapshot(projects, None))
    intro, _, _ = html.partition('id="problems"')
    url = "https://raw.githubusercontent.com/owner/research/main/AGENTS.md"
    assert html.count('id="join"') == 1
    assert 'id="join"' in intro
    assert "<details open><summary>View prompt</summary>" in intro
    assert 'href="#ready-tasks"' in intro and 'id="ready-tasks"' in html
    assert 'href="#join-guide"' in intro and 'id="join-guide"' in html
    assert "Suggest one ready task and ask before claiming it" in intro
    assert f'<a href="{url}">{url}</a></code>' in intro
    assert "/claim" not in intro


def test_static_page_exposes_exact_contracts_and_claim_without_javascript(projects):
    publications = {
        "tasks": {"constant-acceleration:initial-conditions": {"status": "ready", "issue": 18}}
    }
    data = snapshot(projects, report_for(projects, {"work-energy-reduction"}), publications)
    template = (ROOT / "web/index.html").read_text()
    html = render_static_index(template, data)
    assert "Loading the research catalog" not in html
    assert 'href="https://github.com/owner/research/issues/18"' in html
    assert "gh issue comment 18 --repo owner/research" in html
    assert "Claim first, install Lean after confirmation" in html
    for project in data["projects"]:
        for task in project["tasks"]:
            assert task["target"] in html
            assert task["proof_declaration"] in html
            assert task["proof_path"] in html
    assert html.count('id="task-') == data["counts"]["targets"]
    assert html.count('src="app.js"') == 1


@pytest.mark.parametrize("status", ["in-progress", "blocked", "accepted"])
def test_static_page_never_offers_claim_commands_for_unavailable_tasks(projects, status):
    publications = {
        "tasks": {"constant-acceleration:initial-conditions": {"status": status, "issue": 18}}
    }
    html = render_static_catalog(snapshot(projects, None, publications))
    assert "gh issue comment 18" not in html
    assert "No ready tasks are confirmed" in html


def test_static_page_escapes_titles_guidance_and_github_owners(projects):
    data = snapshot(projects, None)
    task = data["projects"][0]["tasks"][0]
    task.update(title="<script>alert(1)</script>", guidance='<img src=x onerror="alert(1)">')
    task["owner"] = '<iframe src="bad">'
    html = render_static_catalog(data)
    assert "<script>" not in html and "<img " not in html and "<iframe " not in html
    assert "&lt;script&gt;" in html


def test_static_catalog_discovers_research_with_its_own_stage_and_ready_tasks(projects):
    data = snapshot(projects, None)
    program = json.loads((ROOT / "research/programs/spinning-wormhole-v2.json").read_text())
    for index, task in enumerate(program["tasks"]):
        task.update(
            status="ready" if index < 2 else "blocked",
            issue=27 + index,
            owner=None,
            brief_command=f"third research brief {program['id']}:{task['id']}",
            contributions=[],
        )
    data["preparation"] = [program]
    before = copy.deepcopy(data)
    html = render_static_catalog(data)
    overview, ready = html.split("<h2>Ready to contribute</h2>", 1)
    assert 'href="#research-program-spinning-wormhole"' in overview
    assert "Research preparation · scientific question open" in overview
    assert overview.count('href="#project-') == len(data["projects"])
    assert html.count('id="research-program-spinning-wormhole"') == 1
    availability = ready.split('<div id="live">', 1)[0]
    assert "#27" in availability and "#28" in availability and "#29" not in availability
    assert "Research preparation" in availability
    assert data == before


@pytest.mark.parametrize(
    "template",
    ["missing", "<!-- catalog:end --><!-- catalog:start -->", "<!-- catalog:start -->" * 2],
)
def test_static_render_rejects_missing_duplicate_or_reversed_markers(projects, template):
    with pytest.raises(ValueError, match="catalog"):
        render_static_index(template, snapshot(projects, None))


def test_submission_portal_is_shared_accessible_and_usable_without_javascript(projects):
    template = (ROOT / "web/index.html").read_text()
    html = render_static_index(template, snapshot(projects, None))
    parsed = PortalParser()
    parsed.feed(html)
    assert len(parsed.forms) == 1
    assert parsed.forms[0]["method"] == "get"
    assert parsed.forms[0]["action"] == (
        "https://github.com/Nikchik-coder/open-theoretical-physics-/issues/new"
    )
    assert set(parsed.fields) == {
        "template",
        "title",
        "question",
        "assumptions",
        "decomposition_route",
        "decomposition",
        "deep_research",
        "scope",
    }
    for name, field in parsed.fields.items():
        if name != "template":
            assert field["id"] in parsed.labels
            assert ("required" in field) == (name != "deep_research")
    assert parsed.fields["template"]["value"] == "research-goal.yml"
    portal = template.split('<template id="research-submission-template">')[1].split("</template>")[
        0
    ]
    assert portal in html.split("<!-- catalog:end -->")[0]
    assert template.count('href="#submit-research"') == 2  # Desktop and mobile.
    assert "Please include a task breakdown" in portal
    assert "choose a useful starting point" in portal
    assert "Your proposal becomes public when you submit it there" in portal


@pytest.mark.parametrize("malformed", ["duplicate", "unclosed"])
def test_submission_template_rejects_broken_shared_portal(projects, malformed):
    marker = '<template id="research-submission-template">'
    template = "<!-- catalog:start --><!-- catalog:end -->" + marker
    template += marker if malformed == "duplicate" else "<p>Unclosed</p>"
    with pytest.raises(ValueError, match="research submission template"):
        render_static_index(template, snapshot(projects, None))
