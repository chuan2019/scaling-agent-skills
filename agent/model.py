"""Where model calls go: Amazon Bedrock, or scripted turns for running without AWS."""

import json
from pathlib import Path
from typing import Any, Protocol

MAX_TOKENS = 4096


class Model(Protocol):
    def converse(self, agent: str, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> Any: ...


def request(model_id: str, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "modelId": model_id, "system": [{"text": system}], "messages": messages,
        "toolConfig": {"tools": tools}, "inferenceConfig": {"maxTokens": MAX_TOKENS},
    }


class BedrockModel:
    def __init__(self, client: Any, model_id: str) -> None:
        self.client, self.model_id = client, model_id

    def converse(self, agent: str, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> Any:
        return self.client.converse(**request(self.model_id, system, messages, tools))


class ReplayModel:
    """Plays back scripted model turns, kept per agent, so that everything else can run without AWS."""

    def __init__(self, path: Path) -> None:
        script = json.loads(path.read_text(encoding="utf-8"))
        self.turns = {agent: iter(turns) for agent, turns in script.items()}
        self.requests: list[tuple[str, dict[str, Any]]] = []

    def converse(self, agent: str, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> Any:
        self.requests.append((agent, request("replay", system, list(messages), tools)))
        turn = len(self.requests)
        content = [
            {"toolUse": {"toolUseId": f"t{turn}-{at}", "name": name, "input": arguments}}
            for at, (name, arguments) in enumerate(next(self.turns[agent]))
        ]
        return {"output": {"message": {"role": "assistant", "content": content}}, "stopReason": "tool_use"}


class Meter:
    """Wraps a model and records, per agent, its turns and the largest context it was sent."""

    def __init__(self, model: Model) -> None:
        self.model = model
        self.turns: dict[str, int] = {}
        self.peak: dict[str, int] = {}

    def converse(self, agent: str, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> Any:
        size = len(system) + len(json.dumps(messages, ensure_ascii=False))
        self.turns[agent] = self.turns.get(agent, 0) + 1
        self.peak[agent] = max(self.peak.get(agent, 0), size)
        return self.model.converse(agent, system, messages, tools)
