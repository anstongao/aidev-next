#!/usr/bin/env python3
"""Install the local /aidev-boot slash command into ~/.gemini/config/skills/aidev-boot/SKILL.md."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def install_boot(repo_root: Path, dest_root: Path, dry_run: bool = False) -> dict:
    src = repo_root / "boot" / "aidev-boot" / "SKILL.md"
    if not src.is_file():
        raise FileNotFoundError(f"Missing source boot skill: {src}")
    data = src.read_bytes()
    src_sha = hashlib.sha256(data).hexdigest()

    dest = dest_root / "aidev-boot" / "SKILL.md"
    if not dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        readback_sha = hashlib.sha256(dest.read_bytes()).hexdigest()
        if readback_sha != src_sha:
            raise RuntimeError("SHA-256 readback verification failed after install")
        state = "installed"
    else:
        state = "dry_run"

    return {
        "state": state,
        "source": str(src),
        "destination": str(dest),
        "sha256": src_sha,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest-root",
        type=Path,
        default=Path.home() / ".gemini" / "config" / "skills",
        help="Target global skills directory (default: ~/.gemini/config/skills)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Verify source without writing files")
    args = parser.parse_args(argv)
    repo_root = Path(__file__).resolve().parent.parent
    result = install_boot(repo_root, args.dest_root, dry_run=args.dry_run)
    print(f"[{result['state']}] {result['destination']} (sha256={result['sha256']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
