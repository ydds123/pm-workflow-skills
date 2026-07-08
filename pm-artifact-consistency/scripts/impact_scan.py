#!/usr/bin/env python3
"""Scan PM markdown artifacts for likely synchronization impact.

This script is intentionally conservative. It finds candidate files and reasons;
the agent still decides whether an edit is low-risk enough to apply.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}


def parse_frontmatter(text: str) -> dict[str, object]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end].strip().splitlines()
    data: dict[str, object] = {}
    current_key: str | None = None
    for raw in block:
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^[A-Za-z_][\w-]*:", line):
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if value:
                data[key] = value.strip('"')
                current_key = None
            else:
                data[key] = []
                current_key = key
            continue
        if current_key and line.strip().startswith("- "):
            value = line.strip()[2:].strip().strip('"')
            existing = data.setdefault(current_key, [])
            if isinstance(existing, list):
                existing.append(value)
    return data


def iter_markdown(root: Path):
    for path in root.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def as_list(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value]
    if isinstance(value, str) and value:
        return [value]
    return []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, help="PM artifact folder")
    parser.add_argument("--changed", required=True, help="Changed markdown file")
    parser.add_argument("--fact", default="", help="Optional changed fact trigger")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    changed = Path(args.changed)
    if not changed.is_absolute():
        changed = (root / changed).resolve()

    changed_text = changed.read_text(encoding="utf-8-sig")
    changed_meta = parse_frontmatter(changed_text)
    changed_name = changed.name
    changed_id = str(changed_meta.get("artifact_id", ""))

    candidates = []
    for path in iter_markdown(root):
        resolved = path.resolve()
        if resolved == changed:
            continue
        text = path.read_text(encoding="utf-8-sig")
        meta = parse_frontmatter(text)
        reasons: list[str] = []

        haystack = "\n".join(
            as_list(meta.get("depends_on"))
            + as_list(meta.get("upstream"))
            + as_list(meta.get("downstream"))
            + as_list(meta.get("sync_triggers"))
        )
        if changed_name and changed_name in haystack:
            reasons.append("frontmatter references changed filename")
        if changed_id and changed_id in haystack:
            reasons.append("frontmatter references changed artifact_id")
        if args.fact and args.fact in haystack:
            reasons.append(f"sync trigger matches {args.fact}")
        if changed_id and changed_id in text:
            reasons.append("body mentions changed artifact_id")
        if changed_name and changed_name in text:
            reasons.append("body mentions changed filename")

        if reasons:
            candidates.append(
                {
                    "file": str(path.relative_to(root)),
                    "lifecycle": meta.get("lifecycle", ""),
                    "artifact_id": meta.get("artifact_id", ""),
                    "reasons": reasons,
                }
            )

    report = {
        "root": str(root),
        "changed_file": str(changed.relative_to(root) if changed.is_relative_to(root) else changed),
        "changed_artifact_id": changed_id,
        "fact": args.fact,
        "candidate_count": len(candidates),
        "candidates": candidates,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
