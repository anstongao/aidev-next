#!/usr/bin/env python3
"""Antigravity PostToolUse hook: read-only deterministic syntax verification for JSON and Python files."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path


def verify_file(path_str: str) -> list[str]:
    if not path_str:
        return []
    path = Path(path_str)
    if not path.is_file():
        return []

    errors: list[str] = []
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"[POST-VERIFY] Invalid JSON in {path}: {exc}")
    elif suffix == ".py":
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except Exception as exc:
            errors.append(f"[POST-VERIFY] Python syntax error in {path}: {exc}")
    return errors


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0

    tool_input = payload.get("tool_input") or payload.get("arguments") or {}
    if not isinstance(tool_input, dict):
        return 0

    path_str = str(
        tool_input.get("Path")
        or tool_input.get("TargetFile")
        or tool_input.get("file_path")
        or tool_input.get("path")
        or ""
    )
    errors = verify_file(path_str)
    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
