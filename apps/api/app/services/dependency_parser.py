"""Parse dependency files."""

from __future__ import annotations

import json
import re
from pathlib import Path


def parse_package_json(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    return [{"ecosystem": "npm", "name": name, "version": version, "source": str(path)} for name, version in deps.items()]


def parse_requirements(path: Path) -> list[dict]:
    deps = []
    for line in path.read_text(encoding="utf-8").splitlines():
        # Drop inline comments and environment markers; skip pip options such as -r / -e.
        stripped = line.split("#", 1)[0].split(";", 1)[0].strip()
        if not stripped or stripped.startswith("-"):
            continue
        name, sep, version = stripped.partition("==")
        if not sep:
            name = re.split(r"[<>=!~\[\s]", stripped, maxsplit=1)[0]
        deps.append({"ecosystem": "python", "name": name.strip(), "version": version.strip() if sep else "unpinned", "source": str(path)})
    return deps


def parse_dockerfile(path: Path) -> list[dict]:
    deps = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [part for part in line.split() if not part.startswith("--")]
        if len(parts) >= 2 and parts[0].lower() == "from":
            image = parts[1].split("@", 1)[0]
            # The tag is after the last colon only when no "/" follows it (a registry port is not a tag).
            name, sep, version = image.rpartition(":")
            if not sep or "/" in version:
                name, version = image, ""
            deps.append({"ecosystem": "docker", "name": name, "version": version or "latest", "source": str(path)})
    return deps


def parse_files(paths: list[Path]) -> list[dict]:
    deps = []
    for path in paths:
        lower = path.name.lower()
        if lower == "package.json":
            deps.extend(parse_package_json(path))
        elif lower == "requirements.txt":
            deps.extend(parse_requirements(path))
        elif "dockerfile" in lower:
            deps.extend(parse_dockerfile(path))
        else:
            raise ValueError(f"unsupported file: {path} (expected package.json, requirements.txt or a Dockerfile)")
    return deps
