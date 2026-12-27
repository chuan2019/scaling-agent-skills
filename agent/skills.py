"""Finds skills on disk, sorted into groups, and hands them out one level of detail at a time."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    body: str
    folder: Path


@dataclass(frozen=True)
class Group:
    name: str
    description: str
    skills: dict[str, Skill]


def _split(path: Path) -> tuple[dict[str, Any], str]:
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    return yaml.safe_load(header), body.strip()


def read(folder: Path) -> Skill:
    meta, body = _split(folder / "SKILL.md")
    if meta["name"] != folder.name:
        raise ValueError(f"skill name {meta['name']!r} does not match its folder {folder.name!r}")
    return Skill(meta["name"], meta["description"].strip(), body, folder)


def discover(root: Path) -> dict[str, Group]:
    groups = {}
    for path in sorted(root.glob("*/GROUP.md")):
        meta, _ = _split(path)
        found = (read(skill.parent) for skill in sorted(path.parent.glob("*/SKILL.md")))
        groups[meta["name"]] = Group(meta["name"], meta["description"].strip(), {skill.name: skill for skill in found})
    return groups


def everything(groups: dict[str, Group]) -> dict[str, Skill]:
    """All skills in one flat library. A name may be used only once across groups."""
    library: dict[str, Skill] = {}
    for group in groups.values():
        clash = library.keys() & group.skills.keys()
        if clash:
            raise ValueError(f"skill name used in two groups: {min(clash)}")
        library.update(group.skills)
    return library


def index(entries: Iterable[Skill | Group]) -> str:
    """One line per skill or per group. This is all a model sees before it chooses."""
    return "\n".join(f"- {entry.name}: {entry.description}" for entry in entries)
