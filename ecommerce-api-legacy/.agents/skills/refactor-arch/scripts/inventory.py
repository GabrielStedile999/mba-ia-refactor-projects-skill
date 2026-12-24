"""Inventário estático, sem carregar código nem imprimir linhas da aplicação."""

import os
import re
import sys
from collections import Counter
from pathlib import Path

LANGUAGES = {
    "Python": "py",
    "JavaScript": "js jsx cjs mjs",
    "TypeScript": "ts tsx",
    "Java": "java",
    "Kotlin": "kt",
    "Go": "go",
    "Rust": "rs",
    "PHP": "php",
    "Ruby": "rb",
    "C#": "cs",
    "C++": "cpp hpp",
    "C": "c h",
    "Swift": "swift",
}
EXTENSIONS = {
    f".{ext}": lang for lang, group in LANGUAGES.items() for ext in group.split()
}
SKIP = {
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    "__pycache__",
    "venv",
    "env",
    "migrations",
    "tests",
    "test",
    "coverage",
}
SIGNALS = {
    "Flask": r"\b(?:from|import) flask\b",
    "Express": r"""(?:require\(\s*|from\s*)['"]express['"]""",
    "SQLite": r"\bsqlite3?\b",
    "SQLAlchemy": r"\b(?:flask_)?sqlalchemy\b",
    "Django": r"\b(?:from|import) django\b",
    "Spring": r"org\.springframework",
    "A12 Query.get": r"\.query\.get\(",
    "A12 utcnow": r"\.utcnow\b",
    "A12 Buffer": r"\bnew Buffer\(",
}


def inventory(root):
    counts, lines = Counter(), Counter()
    for folder, directories, files in os.walk(root):
        directories[:] = sorted(
            d for d in directories if d not in SKIP and not d.startswith(".")
        )
        for name in sorted(files):
            path = Path(folder) / name
            lang = EXTENSIONS.get(path.suffix.lower())
            if (
                not lang
                or path.is_symlink()
                or re.search(r"\.(?:test|spec|min)\.", name)
            ):
                continue
            source = path.read_text(encoding="utf-8", errors="replace").splitlines()
            counts[lang] += 1
            lines[lang] += len(source)
            print(f"{path.relative_to(root)} ({len(source)})")
            for label, pattern in SIGNALS.items():
                matches = [
                    str(i)
                    for i, line in enumerate(source, 1)
                    if re.search(pattern, line, re.IGNORECASE)
                ]
                if matches:
                    print(f"  {label} — {', '.join(matches)}")
    for lang in counts:
        print(f"{lang} | {counts[lang]} arquivos | {lines[lang]} linhas")


if __name__ == "__main__":
    inventory(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve(strict=True))
