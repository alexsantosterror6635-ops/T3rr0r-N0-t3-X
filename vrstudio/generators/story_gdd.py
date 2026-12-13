"""Phase 1 and 2: story/concept and game design document generation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vrstudio.llm import MistralClient
from vrstudio.offline_data import OFFLINE_GDD, OFFLINE_STORY
from vrstudio.prompts import GDD_SYSTEM, STORY_SYSTEM


def generate_story(description: str, client: MistralClient | None, offline: bool) -> dict[str, Any]:
    if offline or client is None:
        return OFFLINE_STORY
    return client.complete_json(STORY_SYSTEM, f"Game description:\n{description}")


def generate_gdd(description: str, story: dict[str, Any], client: MistralClient | None, offline: bool) -> dict[str, Any]:
    if offline or client is None:
        return OFFLINE_GDD
    prompt = (
        f"Game description:\n{description}\n\n"
        f"Approved story concept:\n{json.dumps(story, ensure_ascii=False)}"
    )
    return client.complete_json(GDD_SYSTEM, prompt)


def write_story_docs(out_dir: Path, story: dict[str, Any]) -> list[Path]:
    story_dir = out_dir / "docs" / "story"
    story_dir.mkdir(parents=True, exist_ok=True)
    written = []

    concept = story_dir / "CONCEPT.md"
    concept.write_text(
        f"# {story.get('title', 'Untitled')}\n\n"
        f"## Logline\n{story.get('logline', '')}\n\n"
        f"## Premise\n{story.get('premise', '')}\n\n"
        f"## Setting\n{story.get('setting', '')}\n\n"
        f"## Visual tone\n{story.get('tone_visual', '')}\n",
        encoding="utf-8",
    )
    written.append(concept)

    characters = story_dir / "CHARACTERS.md"
    rows = ["| Name | Role | Motivation |", "| --- | --- | --- |"]
    for character in story.get("characters", []):
        rows.append(
            f"| {character.get('name', '')} | {character.get('role', '')} | {character.get('motivation', '')} |"
        )
    characters.write_text("# Characters\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    written.append(characters)

    arc = story_dir / "STORY_ARC.md"
    acts = [
        f"## {act.get('act', 'Act')}\n{act.get('summary', '')}\n"
        for act in story.get("story_arc", [])
    ]
    arc.write_text("# Story arc\n\n" + "\n".join(acts), encoding="utf-8")
    written.append(arc)
    return written


def write_gdd(out_dir: Path, gdd: dict[str, Any]) -> Path:
    docs = out_dir / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    loop = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(gdd.get("core_loop", [])))
    mechanics = "\n".join(
        f"- **{m.get('name', '')}** - {m.get('description', '')}\n"
        f"  - VR interaction: {m.get('vr_interaction', '')}"
        for m in gdd.get("mechanics", [])
    )
    ui = "\n".join(f"- {item}" for item in gdd.get("ui_ux", []))
    comfort = "\n".join(f"- {item}" for item in gdd.get("comfort", []))
    content = (
        "# Game Design Document\n\n"
        f"## Core loop\n{loop}\n\n"
        f"## Mechanics\n{mechanics}\n\n"
        f"## Progression\n{gdd.get('progression', '')}\n\n"
        f"## UI / UX\n{ui}\n\n"
        f"## VR comfort\n{comfort}\n"
    )
    path = docs / "GDD.md"
    path.write_text(content, encoding="utf-8")
    return path
