import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from open_theoretical_physics.adapters.json_repository import JsonProjectRepository
from open_theoretical_physics.adapters.lean import LeanVerifier, audit_axioms, strip_comments
from open_theoretical_physics.application import task_brief, verify_project
from open_theoretical_physics.catalog import load_catalog
from open_theoretical_physics.domain import Project

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def raw():
    return json.loads((ROOT / "research/project.json").read_text())


@pytest.mark.parametrize(
    "mutation", ["cycle", "unknown-dependency", "unknown-assumption", "duplicate"]
)
def test_rejects_broken_decompositions(raw, mutation):
    if mutation == "cycle":
        raw["tasks"][0]["depends_on"] = ["energy-conservation"]
    elif mutation == "unknown-dependency":
        raw["tasks"][0]["depends_on"] = ["missing"]
    elif mutation == "unknown-assumption":
        raw["tasks"][0]["assumptions"] = ["unstated"]
    else:
        raw["tasks"].append(copy.deepcopy(raw["tasks"][0]))
    with pytest.raises(ValidationError):
        Project.model_validate(raw)


def test_reduction_can_be_checked_before_its_obligations(raw):
    project = Project.model_validate(raw)
    reduction = next(t for t in project.tasks if t.kind == "reduction")
    assert reduction.depends_on == ()
    assert project.ordered_tasks()[-1].id == project.goal_task


def test_brief_exposes_target_assumptions_and_dependencies(raw):
    brief = task_brief(Project.model_validate(raw), "energy-conservation")
    assert "HarmonicOscillator.EnergyConservation" in brief
    assert "newton-hooke" in brief
    assert "energy-derivative, force-cancellation, conservation-reduction" in brief


def test_expert_endorsement_needs_a_review(raw):
    raw["expert_review"] = "endorsed"
    with pytest.raises(ValidationError, match="public review reference"):
        Project.model_validate(raw)


@pytest.mark.parametrize("axiom", ["sorryAx", "Lean.ofReduceBool", "InventedPhysics"])
def test_axiom_audit_rejects_unproved_or_native_shortcuts(axiom):
    with pytest.raises(ValueError, match="forbidden axioms"):
        audit_axioms(f"'Physics.proof' depends on axioms: [propext, {axiom}]", "Physics.proof")


def test_axiom_audit_fails_closed():
    with pytest.raises(ValueError, match="missing axiom report"):
        audit_axioms("everything passed", "Physics.proof")
    assert audit_axioms("'Physics.proof' does not depend on any axioms", "Physics.proof") == []


def test_nested_comments_do_not_hide_live_code():
    source = "/- outer /- sorry -/ comment -/\ntheorem test := by\n  sorry -- live gap"
    assert "sorry" in strip_comments(source)
    assert "outer" not in strip_comments(source)
    with pytest.raises(ValueError, match="unterminated"):
        strip_comments("/- open")


def test_modified_statement_is_rejected_before_lean_runs(raw, tmp_path):
    raw["pinned_files"] = [{"path": "Statement.lean", "sha256": "0" * 64}]
    (tmp_path / "Statement.lean").write_text("def Target : Prop := True\n")
    with pytest.raises(ValueError, match="approved statement/model changed"):
        LeanVerifier(tmp_path).verify(Project.model_validate(raw))


def test_application_accepts_an_independent_verifier(raw):
    class MemoryReader:
        def load(self, source):
            return Project.model_validate(raw)

    class RecordingVerifier:
        def verify(self, project, *, allow_open=False):
            return {"goal": "open", "expert_review": project.expert_review}

    assert verify_project("memory", MemoryReader(), RecordingVerifier()) == {
        "goal": "open",
        "expert_review": "pending",
    }


def test_real_catalog_is_readable():
    assert (
        JsonProjectRepository().load(str(ROOT / "research/project.json")).classification
        == "known-result"
    )


def test_starter_warmups_do_not_replace_the_work_energy_obligations():
    project = load_catalog(ROOT)["constant-acceleration"]
    tasks = {task.id: task for task in project.tasks}
    assert tasks["initial-conditions"].difficulty == "starter"
    assert tasks["initial-conditions"].guidance
    assert tasks["work-energy-reduction"].depends_on == ()
    assert set(tasks["work-energy"].depends_on) == {
        "velocity-square",
        "energy-scaling",
        "work-energy-reduction",
    }
    assert not {"initial-conditions", "displacement-formula"} & set(tasks["work-energy"].depends_on)
