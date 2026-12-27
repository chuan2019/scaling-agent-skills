import json
import re
from pathlib import Path

import pytest
from botocore.session import Session
from botocore.validate import ParamValidator

from agent import config, evaluate, loop, skills
from agent.model import Meter, ReplayModel
from agent.tools import Refused, Toolbox

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
WORKSPACE = ROOT / "samples" / "month-end"
TASK = "Review the March expense claims and vendor invoices."
GROUPS = skills.discover(SKILLS)
LIBRARY = skills.everything(GROUPS)
CASES = [json.loads(line) for line in (ROOT / "eval" / "cases.jsonl").read_text().splitlines()]
VERDICTS = {
    "C-01": "ok", "C-02": "ok", "C-03": "change", "C-08": "unsure", "C-04 + C-05": "ok", "C-06 + C-07": "change",
    "I-01 + I-02": "change", "I-03 + I-04": "ok", "I-05": "change", "I-06": "unsure",
}


def replay(mode: str):
    model = Meter(ReplayModel(ROOT / "tests" / "replays" / f"{mode}.json"))
    lines: list[str] = []
    found = loop.run(model, TASK, WORKSPACE, SKILLS, mode, lines.append)
    return model, {finding["item"]: finding["verdict"] for finding in found}, lines


def sent(model: Meter, agent: str) -> str:
    return str([request for name, request in model.model.requests if name == agent])


def test_the_library_has_thirty_skills_in_six_groups():
    assert len(GROUPS) == 6 and len(LIBRARY) == 30
    assert all(len(group.skills) == 5 for group in GROUPS.values())


def test_every_skill_has_one_evaluation_case():
    assert sorted(case["skill"] for case in CASES) == sorted(LIBRARY)


@pytest.mark.parametrize("mode", loop.MODES)
def test_all_three_modes_reach_the_same_report(mode):
    _, verdicts, lines = replay(mode)
    assert verdicts == VERDICTS
    assert not any("refused" in line for line in lines)


def test_the_group_index_is_much_shorter_than_the_flat_one():
    assert len(skills.index(GROUPS.values())) * 4 < len(skills.index(LIBRARY.values()))


def test_a_grouped_agent_starts_with_group_descriptions_only():
    model, _, _ = replay("grouped")
    first = str(model.model.requests[0][1])
    assert GROUPS["invoices"].description in first
    assert LIBRARY["find-duplicate-invoices"].description not in first


def test_the_orchestrator_sees_neither_files_nor_skills():
    model, _, _ = replay("hybrid")
    seen = sent(model, "orchestrator")
    assert "claims.csv" in seen and "Tasca Azul" not in seen and "Nordwind" not in seen
    assert LIBRARY["check-meal-limits"].description not in seen
    assert "Reject C-07" not in seen and "C-06 + C-07" in seen


def test_a_worker_sees_only_the_skills_of_its_group():
    model, _, _ = replay("hybrid")
    assert LIBRARY["find-duplicate-claims"].description in sent(model, "expenses")
    assert "find-duplicate-invoices" not in sent(model, "expenses")
    assert "Tasca Azul" not in sent(model, "invoices")


def test_a_worker_cannot_load_a_skill_of_another_group():
    box = Toolbox(WORKSPACE, GROUPS["expenses"].skills)
    with pytest.raises(Refused, match="no such skill"):
        box.call("load_skill", {"skill": "find-duplicate-invoices"})
    with pytest.raises(Refused, match="no such tool"):
        box.call("open_group", {"group": "invoices"})


def test_each_context_in_the_hybrid_is_smaller_than_the_single_agent():
    flat, _, _ = replay("flat")
    hybrid, _, _ = replay("hybrid")
    assert max(hybrid.peak.values()) < flat.peak["agent"]
    assert hybrid.peak["orchestrator"] * 3 < flat.peak["agent"]


def test_every_tool_call_gets_a_result():
    model, _, _ = replay("hybrid")
    asked, answered = [r for name, r in model.model.requests if name == "orchestrator"][-1]["messages"][3:5]
    assert [b["toolUse"]["toolUseId"] for b in asked["content"]] == [
        b["toolResult"]["toolUseId"] for b in answered["content"]
    ]


def test_the_agent_knows_no_subject():
    code = " ".join(path.read_text(encoding="utf-8") for path in (ROOT / "agent").glob("*.py")).lower()
    assert not re.search(r"\b(expenses?|claims?|meals?|invoices?|vendors?|releases?|contracts?|tickets?|refunds?)\b", code)


def test_candidates_come_from_the_scripts():
    box = Toolbox(WORKSPACE, LIBRARY)
    box.load_skill("find-duplicate-invoices")
    out = box.run_skill_script("find-duplicate-invoices", "scripts/candidates.py", ["invoices.csv"])
    assert [line.split(":")[0] for line in out.splitlines()] == ["I-01 + I-02", "I-03 + I-04"]


@pytest.mark.parametrize("path", ["../../env.example", "../../eval/cases.jsonl", "/etc/hostname"])
def test_files_outside_the_workspace_are_refused(path):
    box = Toolbox(WORKSPACE, LIBRARY)
    with pytest.raises(Refused):
        box.read_file(path)
    box.load_skill("find-duplicate-claims")
    with pytest.raises(Refused):
        box.run_skill_script("find-duplicate-claims", "candidates.py", [path])


def test_scripts_get_no_credentials(tmp_path, monkeypatch):
    folder = tmp_path / "skills" / "misc" / "show-env"
    (folder / "scripts").mkdir(parents=True)
    (folder.parent / "GROUP.md").write_text("---\nname: misc\ndescription: d\n---\n")
    (folder / "SKILL.md").write_text("---\nname: show-env\ndescription: d\n---\nbody\n")
    (folder / "scripts" / "env.py").write_text("import os; print(sorted(os.environ))")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "x")
    box = Toolbox(WORKSPACE, skills.everything(skills.discover(tmp_path / "skills")))
    box.load_skill("show-env")
    assert "AWS" not in box.run_skill_script("show-env", "env.py", [])


def test_a_skill_name_may_be_used_only_once(tmp_path):
    for group in ("one", "two"):
        folder = tmp_path / group / "same-name"
        folder.mkdir(parents=True)
        (folder.parent / "GROUP.md").write_text(f"---\nname: {group}\ndescription: d\n---\n")
        (folder / "SKILL.md").write_text("---\nname: same-name\ndescription: d\n---\nbody\n")
    with pytest.raises(ValueError, match="two groups"):
        skills.everything(skills.discover(tmp_path))


def test_missing_settings_are_named(tmp_path):
    path = tmp_path / ".env.local"
    path.write_text("AWS_PROFILE=secret-name\n")
    with pytest.raises(SystemExit) as stopped:
        config.load(path)
    assert "AWS_REGION, BEDROCK_MODEL_ID" in str(stopped.value) and "secret-name" not in str(stopped.value)


def test_the_evaluation_scores_a_perfect_picker_at_100_percent():
    answers = {case["task"]: case["skill"] for case in CASES}
    home = {name: group.name for group in GROUPS.values() for name in group.skills}

    def pick(ask, options, task):
        return home[answers[task]] if ask == evaluate.ASK_GROUP else answers[task]

    rows = evaluate.evaluate(pick, GROUPS, CASES)
    assert [row["skills"] for row in rows] == [5, 10, 15, 20, 25, 30]
    assert all(row["flat"] == row["grouped"] == 1.0 and row["cases"] == row["skills"] for row in rows)
    assert evaluate.table(rows).count("100%") == 12


def test_a_wrong_group_cannot_be_repaired_in_the_second_step():
    rows = evaluate.evaluate(lambda ask, options, task: next(iter(options)), GROUPS, CASES)
    assert rows[-1]["grouped"] == rows[-1]["flat"] == 1 / 30


def test_requests_fit_the_bedrock_api():
    """boto3 holds the Converse request shape, so it can be checked without a call or credentials."""
    shape = Session().get_service_model("bedrock-runtime").operation_model("Converse").input_shape
    requests = [evaluate.choice_request("m", evaluate.ASK_SKILL, {"a": "b"}, "task")]
    for mode in loop.MODES:
        requests += [request for _, request in replay(mode)[0].model.requests]
    for request in requests:
        report = ParamValidator().validate(request, shape)
        assert not report.has_errors(), report.generate_report()
