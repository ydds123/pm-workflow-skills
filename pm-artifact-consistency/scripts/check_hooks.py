#!/usr/bin/env python3
"""Validate that PM skills are wired to pm-artifact-consistency.

This is a release-time guard. It does not enforce runtime behavior by itself,
but it catches the common failure where a new or existing pm-* skill forgets to
declare the consistency gate.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


EXEMPT_SKILLS = {
    "pm-artifact-consistency",
    "pm-image2proto",
}

REQUIRED_PHRASES = [
    "PM artifact consistency rule",
    "/pm-artifact-consistency",
]

WORKFLOW_REQUIRED = [
    "/pm-artifact-consistency",
    "跨文件同步",
]

CONSISTENCY_REQUIRED = [
    "artifact-index.yml",
    "impact_scan.py",
    "Auto-Sync Policy",
    "Fact Ownership Defaults",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="pm-workflow-skills repository root")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    problems: list[str] = []
    checked: list[str] = []

    for skill_dir in sorted(root.glob("pm-*")):
        if not skill_dir.is_dir() or skill_dir.name in EXEMPT_SKILLS:
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        text = read(skill_md)
        checked.append(skill_dir.name)
        for phrase in REQUIRED_PHRASES:
            if phrase not in text:
                problems.append(f"{skill_dir.name}: missing {phrase!r}")

    workflow = root / "pm-workflow" / "SKILL.md"
    if workflow.exists():
        workflow_text = read(workflow)
        for phrase in WORKFLOW_REQUIRED:
            if phrase not in workflow_text:
                problems.append(f"pm-workflow: missing {phrase!r}")
    else:
        problems.append("pm-workflow: SKILL.md missing")

    consistency = root / "pm-artifact-consistency" / "SKILL.md"
    if consistency.exists():
        consistency_text = read(consistency)
        for phrase in CONSISTENCY_REQUIRED:
            if phrase not in consistency_text:
                problems.append(f"pm-artifact-consistency: missing {phrase!r}")
    else:
        problems.append("pm-artifact-consistency: SKILL.md missing")

    report = {
        "checked_skills": checked,
        "problem_count": len(problems),
        "problems": problems,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
