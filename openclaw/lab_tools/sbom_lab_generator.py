"""Dependency-free SBOM generator for OpenClaw lab workspace manifests."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import tomllib


WORKSPACE_ROOT = Path(__file__).resolve().parents[1] / "workspace"
MANIFEST_NAMES = {"package.json", "requirements.txt", "pyproject.toml"}
MAX_MANIFESTS = 200


def _workspace_path(value: str) -> Path:
    path = (WORKSPACE_ROOT / value).resolve()
    if WORKSPACE_ROOT.resolve() not in path.parents and path != WORKSPACE_ROOT.resolve():
        raise ValueError("path must stay inside openclaw/workspace")
    if not path.exists():
        raise FileNotFoundError(str(path))
    return path


def _iter_manifests(root: Path) -> list[Path]:
    if root.is_file():
        if root.name not in MANIFEST_NAMES:
            raise ValueError("supported manifests are package.json, requirements.txt, and pyproject.toml")
        return [root]
    manifests: list[Path] = []
    for item in root.rglob("*"):
        if len(manifests) >= MAX_MANIFESTS:
            break
        if item.is_file() and item.name in MANIFEST_NAMES:
            manifests.append(item)
    return manifests


def _component(name: str, version: str, ecosystem: str, source: Path, group: str = "") -> dict[str, str]:
    return {
        "name": name,
        "version": version or "unknown",
        "ecosystem": ecosystem,
        "group": group,
        "source": source.relative_to(WORKSPACE_ROOT).as_posix(),
    }


def _parse_requirements(path: Path) -> list[dict[str, str]]:
    components: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        item = line.strip()
        if not item or item.startswith(("#", "-")):
            continue
        match = re.match(r"([A-Za-z0-9_.-]+)\s*(==|>=|<=|~=|>|<|===)?\s*([^;\s]+)?", item)
        if match:
            components.append(_component(match.group(1), match.group(3) or "unknown", "pypi", path, "dependencies"))
    return components


def _parse_package_json(path: Path) -> list[dict[str, str]]:
    data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    components: list[dict[str, str]] = []
    for group in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        deps = data.get(group, {})
        if isinstance(deps, dict):
            for name, version in deps.items():
                components.append(_component(str(name), str(version), "npm", path, group))
    return components


def _parse_pyproject(path: Path) -> list[dict[str, str]]:
    data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
    components: list[dict[str, str]] = []
    project = data.get("project", {})
    if isinstance(project, dict):
        deps = project.get("dependencies", [])
        if isinstance(deps, list):
            for dep in deps:
                match = re.match(r"([A-Za-z0-9_.-]+)\s*(==|>=|<=|~=|>|<|===)?\s*([^;\s]+)?", str(dep))
                if match:
                    components.append(_component(match.group(1), match.group(3) or "unknown", "pypi", path, "dependencies"))
        optional = project.get("optional-dependencies", {})
        if isinstance(optional, dict):
            for group, deps in optional.items():
                if isinstance(deps, list):
                    for dep in deps:
                        match = re.match(r"([A-Za-z0-9_.-]+)\s*(==|>=|<=|~=|>|<|===)?\s*([^;\s]+)?", str(dep))
                        if match:
                            components.append(_component(match.group(1), match.group(3) or "unknown", "pypi", path, str(group)))
    return components


def generate(path_value: str) -> dict[str, object]:
    root = _workspace_path(path_value)
    manifests = _iter_manifests(root)
    components: list[dict[str, str]] = []
    errors: list[dict[str, str]] = []
    for manifest in manifests:
        try:
            if manifest.name == "requirements.txt":
                components.extend(_parse_requirements(manifest))
            elif manifest.name == "package.json":
                components.extend(_parse_package_json(manifest))
            elif manifest.name == "pyproject.toml":
                components.extend(_parse_pyproject(manifest))
        except (OSError, ValueError, json.JSONDecodeError, tomllib.TOMLDecodeError) as exc:
            errors.append({"source": manifest.relative_to(WORKSPACE_ROOT).as_posix(), "error": str(exc)})

    return {
        "tool": "openclaw.sbom_lab_generator",
        "path": root.relative_to(WORKSPACE_ROOT).as_posix(),
        "format": "openclaw-lite-sbom-v1",
        "manifest_count": len(manifests),
        "component_count": len(components),
        "components": components[:2000],
        "errors": errors,
        "truncated": len(components) > 2000 or len(manifests) >= MAX_MANIFESTS,
        "network_used": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a lightweight SBOM from lab manifests without network access.")
    parser.add_argument("--path", required=True)
    args = parser.parse_args(argv)
    try:
        result = generate(args.path)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
