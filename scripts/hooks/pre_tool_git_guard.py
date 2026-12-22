#!/usr/bin/env python3
"""Antigravity PreToolUse hook: blocks destructive git commands and accidental secret writes.

Upgrades mattpocock/skills' Claude-only git-guardrails-claude-code into an Antigravity-native
deterministic safety guard. Reads tool call JSON from stdin; exits 0 to allow or 2 to block.
"""

from __future__ import annotations

import json
import re
import sys

_GIT = r"\bgit(?:\s+(?:-C|--git-dir|--work-tree|-c)\s+\S+|\s+--[a-z-]+(?:=\S+)?)*"

DANGEROUS_GIT_PATTERNS = [
    (rf"{_GIT}\s+push\b[^\n]*(?:--force\b|-f\b|--force-with-lease\b)", "Destructive git force-push is blocked by AiDev-Next guardrails."),
    (rf"{_GIT}\s+reset\s+--hard\b", "git reset --hard discards uncommitted work and is blocked by default."),
    (rf"{_GIT}\s+clean\s+[^\n]*-[a-zA-Z]*f", "git clean -f permanently deletes untracked files and is blocked by default."),
    (rf"{_GIT}\s+branch\s+[^\n]*-D\b", "git branch -D force-deletes unmerged branches and is blocked by default."),
    (rf"{_GIT}\s+checkout\s+--\s+\.", "git checkout -- . discards working-tree changes and is blocked by default."),
    (rf"{_GIT}\s+config\s+--global\b", "Modifying global ~/.gitconfig violates zero local account pollution."),
    (r"\bgh\s+auth\s+(?:login|logout|switch|refresh)\b", "Modifying local gh auth violates zero local account pollution."),
    (r"\bsecurity\s+(?:add|delete)-(?:generic|internet)-password\b", "Mutating macOS Keychain credentials violates zero local account pollution."),
]

SECRET_PATTERNS = [
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "Private key material detected."),
    (r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b", "GitHub personal/OAuth token detected."),
    (r"\bAIza[0-9A-Za-z_-]{35}\b", "Google API key detected."),
    (r"\bsk-[A-Za-z0-9]{32,}\b", "API secret key detected."),
    (r"RCLONE_CONFIG_B64\s*=\s*['\"]?[A-Za-z0-9+/=]{40,}", "Hardcoded rclone config secret detected."),
]


def _collect_text_fields(tool_input: dict) -> str:
    fields: list[str] = []
    for key in (
        "Content",
        "Replacement",
        "CodeContent",
        "ReplacementContent",
        "content",
        "new_string",
        "CommandLine",
        "command",
    ):
        val = tool_input.get(key)
        if val:
            fields.append(str(val))
    for list_key, item_key in (("Edits", "Replacement"), ("ReplacementChunks", "ReplacementContent")):
        items = tool_input.get(list_key)
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and item.get(item_key):
                    fields.append(str(item[item_key]))
    return "\n".join(fields)


def check_payload(payload: dict) -> list[str]:
    issues: list[str] = []
    tool_name = str(payload.get("tool_name") or payload.get("tool") or "")
    tool_input = payload.get("tool_input") or payload.get("arguments") or {}
    if not isinstance(tool_input, dict):
        tool_input = {"raw": str(tool_input)}

    cmd = str(tool_input.get("CommandLine") or tool_input.get("command") or "")
    if cmd:
        for pattern, message in DANGEROUS_GIT_PATTERNS:
            if re.search(pattern, cmd):
                issues.append(f"[GIT-GUARD] {message}")

    target_path = str(
        tool_input.get("Path")
        or tool_input.get("TargetFile")
        or tool_input.get("file_path")
        or tool_input.get("path")
        or ""
    )
    if target_path and re.search(r"(?:^|/)\.gitconfig$|(?:^|/)\.ssh/", target_path):
        issues.append(f"[ACCOUNT-GUARD] Refusing write to local account config path: {target_path}")
    if target_path and re.search(r"(?:^|/)(?:pacs-boot|umf-boot|pacs-next|umf-next)(?:/|$)", target_path):
        issues.append(f"[ISOLATION-GUARD] Refusing mutation to independent peer system path: {target_path}")

    combined = _collect_text_fields(tool_input)
    if combined and tool_name != "read_file":
        for pattern, message in SECRET_PATTERNS:
            if re.search(pattern, combined):
                issues.append(f"[SECRET-GUARD] {message}")

    return issues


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

    issues = check_payload(payload)
    if issues:
        sys.stderr.write("\n".join(issues) + "\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
