"""Dataclasses shared by all pipeline phases."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SceneSpec:
    name: str
    purpose: str
    checklist: list[str] = field(default_factory=list)


@dataclass
class SystemSpec:
    name: str
    summary: str
    behaviours: list[str] = field(default_factory=list)
    public_api: list[str] = field(default_factory=list)


@dataclass
class EntitySpec:
    name: str
    description: str
    systems: list[str] = field(default_factory=list)


@dataclass
class Blueprint:
    title: str
    genre: str
    platform: str
    locomotion: list[str]
    scenes: list[SceneSpec]
    systems: list[SystemSpec]
    entities: list[EntitySpec]
    assembly_name: str = "Game.Runtime"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Blueprint":
        return cls(
            title=str(data.get("title", "Untitled")),
            genre=str(data.get("genre", "unknown")),
            platform=str(data.get("platform", "PCVR + Standalone")),
            locomotion=[str(x) for x in data.get("locomotion", ["Teleport"])],
            scenes=[
                SceneSpec(
                    name=str(s.get("name", "Scene")),
                    purpose=str(s.get("purpose", "")),
                    checklist=[str(c) for c in s.get("checklist", [])],
                )
                for s in data.get("scenes", [])
            ],
            systems=[
                SystemSpec(
                    name=_pascal(str(s.get("name", "System"))),
                    summary=str(s.get("summary", "")),
                    behaviours=[_pascal(str(b)) for b in s.get("behaviours", [])],
                    public_api=[str(a) for a in s.get("public_api", [])],
                )
                for s in data.get("systems", [])
            ],
            entities=[
                EntitySpec(
                    name=_pascal(str(e.get("name", "Entity"))),
                    description=str(e.get("description", "")),
                    systems=[str(x) for x in e.get("systems", [])],
                )
                for e in data.get("entities", [])
            ],
            assembly_name=str(data.get("assembly_name", "Game.Runtime")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "genre": self.genre,
            "platform": self.platform,
            "locomotion": self.locomotion,
            "assembly_name": self.assembly_name,
            "scenes": [
                {"name": s.name, "purpose": s.purpose, "checklist": s.checklist}
                for s in self.scenes
            ],
            "systems": [
                {
                    "name": s.name,
                    "summary": s.summary,
                    "behaviours": s.behaviours,
                    "public_api": s.public_api,
                }
                for s in self.systems
            ],
            "entities": [
                {"name": e.name, "description": e.description, "systems": e.systems}
                for e in self.entities
            ],
        }

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.title.strip():
            errors.append("blueprint.title is empty")
        if not self.scenes:
            errors.append("blueprint.scenes must have at least one scene")
        if not self.systems:
            errors.append("blueprint.systems must have at least one system")
        scene_names = {s.name for s in self.scenes}
        if len(scene_names) != len(self.scenes):
            errors.append("blueprint.scenes has duplicate names")
        for system in self.systems:
            for behaviour in system.behaviours:
                if not behaviour.isidentifier():
                    errors.append(
                        f"system '{system.name}' behaviour '{behaviour}' is not a valid C# identifier"
                    )
        return errors


def _pascal(name: str) -> str:
    parts = [p for p in name.replace("-", " ").replace("_", " ").split() if p]
    return "".join(p[:1].upper() + p[1:] for p in parts) or "Unnamed"
