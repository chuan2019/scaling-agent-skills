"""The tools of the agents. All of them are read-only, and none of them knows the subject."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from agent import skills
from agent.skills import Group, Skill

SCRIPT_SECONDS = 20
VERDICTS = ("change", "ok", "unsure")


class Refused(Exception):
    """A call an agent may not make. The model is told why and can try again."""


def _spec(name: str, description: str, properties: dict[str, Any]) -> dict[str, Any]:
    schema = {"type": "object", "properties": properties, "required": list(properties)}
    return {"toolSpec": {"name": name, "description": description, "inputSchema": {"json": schema}}}


TEXT = {"type": "string"}
FINDING = {
    "type": "object",
    "properties": {
        "item": {**TEXT, "description": "What the finding is about, such as an id."},
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "skill": {**TEXT, "description": "The loaded skill whose rules were applied."},
        "file": {**TEXT, "description": "The workspace file the evidence is in."},
        "quote": {**TEXT, "description": "Words copied exactly from that file."},
        "reason": TEXT,
        "proposal": {**TEXT, "description": "The change to make. Needed when the verdict is change."},
    },
    "required": ["item", "verdict", "skill", "file", "quote", "reason"],
}
LIST_FILES = _spec("list_files", "List the files under review.", {})
OPEN_GROUP = _spec("open_group", "List the skills of one group.", {"group": TEXT})
SKILL_TOOLS = [
    _spec("load_skill", "Read a skill's full instructions.", {"skill": TEXT}),
    _spec("read_skill_file", "Read a file that a skill refers to.", {"skill": TEXT, "path": TEXT}),
    _spec(
        "run_skill_script",
        "Run a Python script that belongs to a skill, on workspace files.",
        {"skill": TEXT, "path": TEXT, "files": {"type": "array", "items": TEXT}},
    ),
    LIST_FILES,
    _spec("read_file", "Read one file under review.", {"path": TEXT}),
    _spec("submit_report", "Hand in the review and finish.", {"findings": {"type": "array", "items": FINDING}}),
]
ROUTER_TOOLS = [
    LIST_FILES,
    _spec("delegate", "Give one part of the task to the worker of a group.", {"group": TEXT, "task": TEXT}),
    _spec("finish", "End the review once every part of the task has been delegated.", {}),
]


def _inside(root: Path, path: str) -> Path:
    """The file at `path`, only if it really is under `root`."""
    target = (root / path).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise Refused(f"no such file: {path}")
    return target


def _squash(text: str) -> str:
    return " ".join(text.split())


class Tools:
    """What every agent has: a workspace to list, and a report that ends its loop once it is set."""

    specs: list[dict[str, Any]]

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace
        self.report: list[dict[str, Any]] | None = None

    def call(self, name: str, arguments: dict[str, Any]) -> str:
        if name not in {spec["toolSpec"]["name"] for spec in self.specs}:
            raise Refused(f"no such tool: {name}")
        try:
            return getattr(self, name)(**arguments)
        except TypeError as error:
            raise Refused(f"wrong arguments for {name}") from error

    def list_files(self) -> str:
        return "\n".join(p.relative_to(self.workspace).as_posix() for p in sorted(self.workspace.rglob("*")) if p.is_file())


class Toolbox(Tools):
    """The tools of an agent that uses skills. With `groups`, it can also open a group."""

    def __init__(self, workspace: Path, library: dict[str, Skill], groups: dict[str, Group] | None = None) -> None:
        super().__init__(workspace)
        self.library = library
        self.groups = groups or {}
        self.specs = SKILL_TOOLS + ([OPEN_GROUP] if groups else [])
        self.loaded: set[str] = set()

    def open_group(self, group: str) -> str:
        if group not in self.groups:
            raise Refused(f"no such group: {group}")
        return skills.index(self.groups[group].skills.values())

    def load_skill(self, skill: str) -> str:
        if skill not in self.library:
            raise Refused(f"no such skill: {skill}")
        self.loaded.add(skill)
        return self.library[skill].body

    def _folder(self, skill: str) -> Path:
        if skill not in self.loaded:
            raise Refused(f"load the skill {skill} first")
        return self.library[skill].folder

    def read_skill_file(self, skill: str, path: str) -> str:
        return _inside(self._folder(skill), path).read_text(encoding="utf-8")

    def run_skill_script(self, skill: str, path: str, files: list[str]) -> str:
        script = _inside(self._folder(skill) / "scripts", path.removeprefix("scripts/"))
        inputs = [str(_inside(self.workspace, name)) for name in files]
        # The script gets no credentials: only what an interpreter needs to start.
        env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT") if key in os.environ}
        try:
            done = subprocess.run(
                [sys.executable, "-I", str(script), *inputs],
                capture_output=True, text=True, timeout=SCRIPT_SECONDS, env=env, check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise Refused(f"{path} ran out of time") from error
        if done.returncode:
            raise Refused(f"{path} failed: {done.stderr.strip()[-500:]}")
        return done.stdout

    def read_file(self, path: str) -> str:
        return _inside(self.workspace, path).read_text(encoding="utf-8")

    def submit_report(self, findings: list[dict[str, Any]]) -> str:
        problems = [problem for finding in findings for problem in self._problems(finding)]
        if problems:
            raise Refused("; ".join(problems))
        self.report = findings
        return "accepted"

    def _problems(self, finding: dict[str, Any]) -> list[str]:
        """What code can check about a finding without knowing the subject."""
        missing = [key for key in FINDING["required"] if not finding.get(key)]
        if missing:
            return [f"{finding.get('item', '?')}: missing {', '.join(missing)}"]
        item, problems = finding["item"], []
        if finding["verdict"] not in VERDICTS:
            problems.append(f"{item}: unknown verdict {finding['verdict']}")
        if finding["verdict"] == "change" and not finding.get("proposal"):
            problems.append(f"{item}: a change needs a proposal")
        if finding["skill"] not in self.loaded:
            problems.append(f"{item}: skill {finding['skill']} was never loaded")
        try:
            if _squash(finding["quote"]) not in _squash(self.read_file(finding["file"])):
                problems.append(f"{item}: the quote is not in {finding['file']}")
        except Refused as refusal:
            problems.append(f"{item}: {refusal}")
        return problems


class Router(Tools):
    """The orchestrator's tools. It sees group descriptions and file names, and passes work on."""

    specs = ROUTER_TOOLS

    def __init__(
        self, workspace: Path, groups: dict[str, Group], spawn: Callable[[str, str], list[dict[str, Any]]]
    ) -> None:
        super().__init__(workspace)
        self.groups = groups
        self.spawn = spawn
        self.findings: list[dict[str, Any]] = []

    def delegate(self, group: str, task: str) -> str:
        if group not in self.groups:
            raise Refused(f"no such group: {group}")
        found = self.spawn(group, task)
        self.findings += found
        return "\n".join(f"{finding['verdict']} {finding['item']}: {finding['reason']}" for finding in found)

    def finish(self) -> str:
        if not self.findings:
            raise Refused("nothing has been delegated yet")
        self.report = self.findings
        return "done"
