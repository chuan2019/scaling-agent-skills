"""python -m agent.evaluate

Measures how often the model picks the right skill, from one flat list and through groups,
as the library grows one group at a time. It needs Bedrock and a model that supports tool choice.
"""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import boto3

from agent import config, skills
from agent.skills import Group

ROOT = Path(__file__).resolve().parent.parent
Pick = Callable[[str, dict[str, str], str], str | None]
ASK_SKILL = "Choose the one skill that fits the task."
ASK_GROUP = "Choose the one group whose skills fit the task."


def choice_request(model_id: str, ask: str, options: dict[str, str], task: str) -> dict[str, Any]:
    """A request that makes the model answer with exactly one of the option names."""
    schema = {"type": "object", "properties": {"name": {"type": "string", "enum": list(options)}}, "required": ["name"]}
    listed = "\n".join(f"- {name}: {description}" for name, description in options.items())
    return {
        "modelId": model_id,
        "system": [{"text": f"{ask}\n\n{listed}"}],
        "messages": [{"role": "user", "content": [{"text": task}]}],
        "toolConfig": {
            "tools": [{"toolSpec": {"name": "choose", "description": ask, "inputSchema": {"json": schema}}}],
            "toolChoice": {"tool": {"name": "choose"}},
        },
        "inferenceConfig": {"maxTokens": 100, "temperature": 0},
    }


def bedrock_pick(client: Any, model_id: str) -> Pick:
    def pick(ask: str, options: dict[str, str], task: str) -> str | None:
        reply = client.converse(**choice_request(model_id, ask, options, task))
        calls = [block["toolUse"] for block in reply["output"]["message"]["content"] if "toolUse" in block]
        return calls[0]["input"].get("name") if calls else None

    return pick


def flat(pick: Pick, groups: dict[str, Group], task: str) -> str | None:
    library = skills.everything(groups)
    return pick(ASK_SKILL, {name: skill.description for name, skill in library.items()}, task)


def grouped(pick: Pick, groups: dict[str, Group], task: str) -> str | None:
    group = pick(ASK_GROUP, {name: group.description for name, group in groups.items()}, task)
    if group not in groups:
        return None
    return pick(ASK_SKILL, {name: skill.description for name, skill in groups[group].skills.items()}, task)


def evaluate(pick: Pick, groups: dict[str, Group], cases: list[dict[str, str]]) -> list[dict[str, Any]]:
    """One row per library size. The library grows by one group at a time, in folder order."""
    rows = []
    for count in range(1, len(groups) + 1):
        part = dict(list(groups.items())[:count])
        library = skills.everything(part)
        asked = [case for case in cases if case["skill"] in library]
        row: dict[str, Any] = {"groups": count, "skills": len(library), "cases": len(asked)}
        for name, route in (("flat", flat), ("grouped", grouped)):
            row[name] = sum(route(pick, part, case["task"]) == case["skill"] for case in asked) / len(asked)
        rows.append(row)
    return rows


def table(rows: list[dict[str, Any]]) -> str:
    lines = ["| Groups | Skills | Cases | Flat list | Through groups |", "|---|---|---|---|---|"]
    lines += [f"| {r['groups']} | {r['skills']} | {r['cases']} | {r['flat']:.0%} | {r['grouped']:.0%} |" for r in rows]
    return "\n".join(lines)


def main() -> None:
    settings = config.load()
    session = boto3.Session(profile_name=settings.profile, region_name=settings.region)
    lines = (ROOT / "eval" / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    pick = bedrock_pick(session.client("bedrock-runtime"), settings.model_id)
    print(table(evaluate(pick, skills.discover(ROOT / "skills"), cases)))


if __name__ == "__main__":
    main()
