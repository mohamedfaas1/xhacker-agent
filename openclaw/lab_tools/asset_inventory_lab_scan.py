"""Read-only asset inventory for OpenClaw lab workspace paths."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MAX_FILES = 5000
SENSITIVE_NAMES = {".env", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519"}
SENSITIVE_SUFFIXES = {".key", ".pem", ".p12", ".pfx"}


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.exists():
        raise FileNotFoundError(str(path))
    return path


def inventory(path_value: str) -> dict[str, object]:
    root = _workspace_path(path_value)
    files = 0
    dirs = 0
    extensions: Counter[str] = Counter()
    sensitive_candidates: list[str] = []
    truncated = False

    iterator = root.rglob("*") if root.is_dir() else iter([root])
    for item in iterator:
        try:
            rel = item.relative_to(WORKSPACE_ROOT).as_posix()
        except ValueError:
            continue
        if item.is_dir():
            dirs += 1
            continue
        if not item.is_file():
            continue
        files += 1
        if files > MAX_FILES:
            truncated = True
            break
        suffix = item.suffix.lower() or "[none]"
        extensions[suffix] += 1
        lowered = item.name.lower()
        if lowered in SENSITIVE_NAMES or item.suffix.lower() in SENSITIVE_SUFFIXES:
            sensitive_candidates.append(rel)

    return {
        "tool": "openclaw.asset_inventory_lab_scan",
        "path": root.relative_to(WORKSPACE_ROOT).as_posix(),
        "file_count": min(files, MAX_FILES),
        "directory_count": dirs,
        "extension_counts": dict(sorted(extensions.items())),
        "sensitive_name_candidates": sensitive_candidates[:50],
        "truncated": truncated,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inventory files under an OpenClaw lab workspace path.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = inventory(args.path)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
