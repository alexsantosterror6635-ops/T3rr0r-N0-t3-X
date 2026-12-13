"""Pipeline orchestration: runs every phase in order and writes the project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vrstudio.generators.story_gdd import (
    generate_gdd,
    generate_story,
    write_gdd,
    write_story_docs,
)
from vrstudio.generators.unity_code import (
    write_project_root,
    write_unity_project,
    write_unity_tests,
)
from vrstudio.llm import MistralClient
from vrstudio.models import Blueprint
from vrstudio.offline_data import OFFLINE_BLUEPRINT
from vrstudio.prompts import BLUEPRINT_SYSTEM


@dataclass
class PipelineResult:
    out_dir: Path
    offline: bool
    files: list[Path]
    warnings: list[str]


def generate_blueprint(
    description: str,
    client: MistralClient | None,
    offline: bool,
) -> tuple[Blueprint, list[str]]:
    warnings: list[str] = []
    if offline or client is None:
        blueprint = Blueprint.from_dict(OFFLINE_BLUEPRINT)
        warnings.append("offline mode: using the sample blueprint (Echoes of the Void)")
    else:
        blueprint = Blueprint.from_dict(client.complete_json(BLUEPRINT_SYSTEM, description))
    errors = blueprint.validate()
    if errors:
        raise ValueError("Invalid blueprint generated: " + "; ".join(errors))
    return blueprint, warnings


def run_pipeline(
    description: str,
    out_dir: Path,
    offline: bool = False,
    client: MistralClient | None = None,
) -> PipelineResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    warnings: list[str] = []

    story = generate_story(description, client, offline)
    files.extend(write_story_docs(out_dir, story))

    gdd = generate_gdd(description, story, client, offline)
    files.append(write_gdd(out_dir, gdd))

    blueprint, blueprint_warnings = generate_blueprint(description, client, offline)
    warnings.extend(blueprint_warnings)

    blueprint_path = out_dir / "docs" / "BLUEPRINT.json"
    blueprint_path.parent.mkdir(parents=True, exist_ok=True)
    import json

    blueprint_path.write_text(
        json.dumps(blueprint.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    files.append(blueprint_path)

    files.extend(write_unity_project(out_dir, blueprint))
    files.extend(write_unity_tests(out_dir, blueprint))
    files.append(write_project_root(out_dir))

    return PipelineResult(out_dir=out_dir, offline=offline, files=files, warnings=warnings)
