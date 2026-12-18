#!/usr/bin/env python3
"""Scans the code for anti-pattern signals, with file and line.

Usage: python scan.py <project-folder>
Each signal points to an id in references/anti-patterns-catalog.md. A signal is not a
finding: the agent confirms it by reading the code. Quoted values on secret-related lines
are masked. Standard library only.
"""
import os
import re
import sys
from pathlib import Path

IGNORE = {".git", ".claude", "node_modules", ".venv", "venv", "env", "__pycache__",
          "dist", "build", "coverage", "instance", "vendor", "target"}
EXTENSIONS = {".py", ".js", ".mjs", ".cjs", ".ts", ".go", ".java", ".kt", ".rb", ".php", ".cs"}

I = re.I
# Some patterns include Portuguese identifiers (senha, dados, tipo) on purpose:
# they are what shows up in Portuguese-language codebases.
RULES = [
    ("SEC-01", "SQL built by concatenation", re.compile(r"""(SELECT|INSERT INTO|UPDATE \w+ SET|DELETE FROM|\bWHERE\b|\bLIKE\b|\bAND\b).*(["']\s*\+|\+\s*["'])""")),
    ("SEC-01", "SQL in an f-string", re.compile(r"""\bf["'].*(SELECT|INSERT INTO|UPDATE \w+ SET|DELETE FROM).*\{""")),
    ("SEC-01", "SQL in a template string", re.compile(r"""`.*(SELECT|INSERT INTO|UPDATE \w+ SET|DELETE FROM).*\$\{""")),
    ("SEC-02", "administrative route", re.compile(r"""['"`][^'"`]*/admin""", I)),
    ("SEC-03", "possible secret in the code", re.compile(r"""(secret|password|passwd|senha|pass|api_?key|gateway_?key|token)\w*['"\]]*\s*[:=]\s*['"][^'"]{3,}['"]""", I)),
    ("SEC-03", "production key", re.compile(r"""\b(pk|sk)_live_""")),
    ("SEC-04", "weak or home-made hash", re.compile(r"""\b(md5|sha1)\b|badCrypto|toString\(['"]base64['"]\)""", I)),
    ("SEC-05", "password in a response or serialization", re.compile(r"""['"](senha|password|pass)['"]\s*:""", I)),
    ("SEC-07", "fake or predictable token", re.compile(r"""fake[-_]?(jwt|token)""", I)),
    ("SEC-08", "privileged attribute from the request", re.compile(r"""(data|dados|body)(\.get\(|\[)\s*['"](role|tipo|is_admin)['"]""")),
    ("SEC-09", "sensitive data in a log", re.compile(r"""(print|console\.\w+|log\w*\.\w+)\(.*(cart|card|senha|password|token|key|\$\{cc\})""", I)),
    ("SEC-10", "debug on", re.compile(r"""debug\s*=\s*True|["']DEBUG["']\]\s*=\s*True""", I)),
    ("SEC-10", "server exposed on all interfaces", re.compile(r"""0\.0\.0\.0""")),
    ("SEC-11", "unrestricted CORS", re.compile(r"""CORS\(\s*\w+\s*\)|\bcors\(\s*\)""")),
    ("ARC-03", "mutable global state", re.compile(r"""^\s*global\s+\w+|check_same_thread\s*=\s*False|^let\s+\w+\s*=\s*(\{\}|\[\]|0)""")),
    ("DAT-04", "query possibly inside a loop (check)", re.compile(r"""cursor\d\.execute|\.query\.get\(""")),
    ("QLT-02", "bare except", re.compile(r"""^\s*except\s*:""")),
    ("QLT-02", "generic except", re.compile(r"""^\s*except\s+Exception""")),
    ("QLT-02", "internal error returned to the client", re.compile(r"""str\(e\)""")),
    ("QLT-06", "print/console.log as logging", re.compile(r"""^\s*(print\(|console\.log\()""")),
    ("QLT-07", "datetime.utcnow (deprecated in Python 3.12)", re.compile(r"""\butcnow\b|\butcfromtimestamp\b""")),
    ("QLT-07", "Query.get (legacy in SQLAlchemy 2)", re.compile(r"""\.query\.get(_or_404)?\(""")),
    ("QLT-07", "API removed in Flask 2.3+", re.compile(r"""before_first_request|json_encoder""")),
    ("QLT-07", "API deprecated in Node", re.compile(r"""new Buffer\(|url\.parse\(|fs\.exists\(|crypto\.createCipher\(""")),
    ("QLT-07", "API removed in Express 5", re.compile(r"""\bapp\.del\(|req\.param\(""")),
]


def mask(text):
    text = re.sub(r"""(['"])[^'"]{3,}(['"])""", r"\1***\2", text)
    return re.sub(r"""\b(pk|sk)_live_\w+""", "***", text)


def unused_python_imports(lines):
    for n, text in enumerate(lines, 1):
        m = re.match(r"^import\s+([\w, ]+)$", text)
        if not m:
            continue
        rest = "\n".join(l for i, l in enumerate(lines, 1) if i != n)
        for name in (x.strip() for x in m.group(1).split(",")):
            if name and not re.search(rf"\b{re.escape(name)}\b", rest):
                yield n, name


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    signals = []
    for folder, subfolders, names in os.walk(root):
        subfolders[:] = sorted(d for d in subfolders if d not in IGNORE)
        for name in sorted(names):
            path = Path(folder) / name
            if path.suffix.lower() not in EXTENSIONS or path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            for n, text in enumerate(lines, 1):
                for ident, label, pattern in RULES:
                    if pattern.search(text):
                        snippet = text.strip()[:150]
                        if ident in ("SEC-03", "SEC-05", "SEC-09"):
                            snippet = mask(snippet)
                        signals.append((ident, label, f"{rel}:{n}", snippet))
            if path.suffix == ".py" and path.name != "__init__.py":
                for n, module in unused_python_imports(lines):
                    signals.append(("QLT-04", "unused import", f"{rel}:{n}", module))
    groups = {}
    for ident, label, location, snippet in signals:
        groups.setdefault((ident, label), []).append((location, snippet))
    print(f"{len(signals)} signals in {root.as_posix()}\n")
    for (ident, label), items in sorted(groups.items()):
        print(f"[{ident}] {label} ({len(items)})")
        for location, snippet in items:
            print(f"    {location}  |  {snippet}")
        print()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
