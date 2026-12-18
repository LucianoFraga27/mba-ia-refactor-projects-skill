#!/usr/bin/env python3
"""Collects the facts of a backend project for Phase 1 of refactor-arch.

Usage: python map_project.py <project-folder>
Prints JSON. Writes nothing inside the project. Standard library only.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

IGNORE = {".git", ".claude", "node_modules", ".venv", "venv", "env", "__pycache__",
          "dist", "build", "coverage", "instance", ".idea", ".vscode", "vendor", "target"}
LANGUAGES = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
             ".ts": "TypeScript", ".go": "Go", ".java": "Java", ".kt": "Kotlin",
             ".rb": "Ruby", ".php": "PHP", ".cs": "C#"}
MANIFESTS = ["requirements.txt", "pyproject.toml", "Pipfile", "package.json", "go.mod",
             "pom.xml", "build.gradle", "Gemfile", "composer.json"]
ROUTES = [
    re.compile(r"""@\w+\.(?:route|get|post|put|patch|delete)\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""add_url_rule\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""\b(?:app|router)\.(?:get|post|put|patch|delete)\(\s*['"`]([^'"`]+)['"`]"""),
    re.compile(r"""@(?:Get|Post|Put|Patch|Delete)(?:Mapping)?\(\s*['"]([^'"]*)['"]"""),
]
TABLES = [
    re.compile(r"CREATE TABLE (?:IF NOT EXISTS )?[`\"]?(\w+)", re.I),
    re.compile(r"""__tablename__\s*=\s*['"](\w+)['"]"""),
]
ENTRY_POINTS = re.compile(r"""__name__\s*==\s*['"]__main__['"]|\.listen\(|\bapp\.run\(|func main\(""")


def dependencies(root):
    deps = {}
    req = root / "requirements.txt"
    if req.is_file():
        for line in req.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.split("#")[0].strip()
            m = re.match(r"([A-Za-z0-9_.-]+)\s*(.*)", line)
            if m and not line.startswith("-"):
                deps[m.group(1)] = m.group(2).lstrip("=") or "unpinned"
    pkg = root / "package.json"
    if pkg.is_file():
        deps.update(json.loads(pkg.read_text(encoding="utf-8")).get("dependencies", {}))
    return deps


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    files, routes, tables, entries, languages = [], [], [], [], {}
    for folder, subfolders, names in os.walk(root):
        subfolders[:] = sorted(d for d in subfolders if d not in IGNORE)
        for name in sorted(names):
            path = Path(folder) / name
            language = LANGUAGES.get(path.suffix.lower())
            if not language or path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            files.append({"file": rel, "lines": len(lines)})
            languages[language] = languages.get(language, 0) + len(lines)
            for n, text in enumerate(lines, 1):
                for pattern in ROUTES:
                    for m in pattern.finditer(text):
                        routes.append({"path": m.group(1), "location": f"{rel}:{n}",
                                       "snippet": text.strip()[:160]})
                for pattern in TABLES:
                    for m in pattern.finditer(text):
                        if m.group(1) not in tables:
                            tables.append(m.group(1))
                if ENTRY_POINTS.search(text):
                    entries.append(f"{rel}:{n}")
    folders = sorted({f["file"].rsplit("/", 1)[0] for f in files if "/" in f["file"]})
    work = Path(tempfile.gettempdir()).resolve() / "refactor-arch" / root.name
    print(json.dumps({
        "project": root.as_posix(),
        "work_dir": work.as_posix(),
        "manifests": [m for m in MANIFESTS if (root / m).is_file()],
        "dependencies": dependencies(root),
        "lines_by_language": languages,
        "total_files": len(files),
        "total_lines": sum(f["lines"] for f in files),
        "files": sorted(files, key=lambda f: -f["lines"]),
        "code_folders": folders,
        "entry_points": entries,
        "tables": tables,
        "routes": routes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
