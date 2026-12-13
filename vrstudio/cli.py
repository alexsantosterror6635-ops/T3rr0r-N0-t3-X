"""Command line entry point.

Usage:
    vrstudio create "a VR climbing game in a collapsing orbital station" --out MyGame
    vrstudio create "..." --offline   # no API key needed, uses the sample blueprint
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from vrstudio import __version__
from vrstudio.llm import LLMError, MistralClient
from vrstudio.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vrstudio",
        description="AI studio: turns a game description into a Unity VR/3D project structure",
    )
    parser.add_argument("--version", action="version", version=f"vrstudio {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="run the full pipeline: story, GDD, blueprint, code, tests")
    create.add_argument("description", help="short description of the game you want")
    create.add_argument("--out", default="GeneratedGame", help="output directory (default: GeneratedGame)")
    create.add_argument("--offline", action="store_true", help="skip the API and use the sample blueprint")
    create.add_argument("--api-key", default=None, help="Mistral API key (or set MISTRAL_API_KEY)")
    create.add_argument("--model", default=None, help="Mistral model (default: mistral-large-latest)")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "create":
        return _create(args)
    return 1


def _create(args: argparse.Namespace) -> int:
    client = None
    try:
        if not args.offline:
            client = MistralClient(api_key=args.api_key)
    except LLMError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("tip: run with --offline to try the tool without an API key", file=sys.stderr)
        return 2

    result = run_pipeline(
        description=args.description,
        out_dir=Path(args.out),
        offline=args.offline,
        client=client,
    )

    print(f"Project generated in {result.out_dir}/")
    if result.warnings:
        for warning in result.warnings:
            print(f"note: {warning}")
    print(f"Files written: {len(result.files)}")
    print("Next steps:")
    print("  1. Open the folder as a Unity project (Unity 2022.3 LTS + URP)")
    print("  2. Install XR Interaction Toolkit and enable the OpenXR plugin")
    print("  3. Follow docs/SCENES.md checklists to build each scene")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
