#!/usr/bin/env python3
"""Run the bundled Amazon VOC analyzer from any working directory."""

from pathlib import Path
import runpy
import sys


SKILL_DIR = Path(__file__).resolve().parents[1]
ENGINE_DIR = SKILL_DIR / "scripts" / "amazon-voc-skill"
DEFAULT_CONFIG = ENGINE_DIR / "configs" / "open_ear_headphones.yaml"
DEFAULT_TEMPLATE = ENGINE_DIR / "templates" / "voc_report.md.j2"


def ensure_default_arg(flag: str, value: Path) -> None:
    if flag not in sys.argv:
        sys.argv.extend([flag, str(value)])


def main() -> None:
    if not ENGINE_DIR.exists():
        raise SystemExit(f"Bundled analyzer not found: {ENGINE_DIR}")
    ensure_default_arg("--config", DEFAULT_CONFIG)
    ensure_default_arg("--template", DEFAULT_TEMPLATE)
    sys.path.insert(0, str(ENGINE_DIR))
    runpy.run_module("src.cli", run_name="__main__")


if __name__ == "__main__":
    main()
