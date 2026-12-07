"""Scan the repository for leftover mentions of other database engines.

Reports every occurrence of PostgreSQL / Postgres / pgAdmin / pgvector /
Redis / MySQL / MongoDB / psycopg2 so the cleanup can be verified.

Run:  python scripts/scan_db_residue.py
"""
from __future__ import annotations

import collections
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    "venv",
    ".pytest_cache",
    ".mypy_cache",
    ".idea",
    ".vscode",
}

EXTS = {
    ".md",
    ".py",
    ".sql",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".json",
    ".yml",
    ".yaml",
    ".txt",
    ".bat",
    ".ps1",
    ".html",
    ".css",
    ".toml",
    ".cfg",
    ".ini",
}

SPECIAL_FILES = {".env", ".env.example", ".gitignore", "Dockerfile", "Makefile"}

KEYWORDS = [
    "PostgreSQL",
    "Postgres",
    "postgres",
    "pgAdmin",
    "pgadmin",
    "pgvector",
    "Redis",
    "redis",
    "MySQL",
    "mysql",
    "MongoDB",
    "mongodb",
    "psycopg2",
    "psycopg",
]

# The scanner itself necessarily contains every keyword, so skip it.
SELF = Path(__file__).resolve()


def main() -> int:
    hits: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            if path.resolve() == SELF:
                continue
            ext = path.suffix.lower()
            if ext not in EXTS and name not in SPECIAL_FILES:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for kw in KEYWORDS:
                count = text.count(kw)
                if count:
                    hits[str(path.relative_to(ROOT))].append((kw, count))

    total = sum(count for found in hits.values() for _, count in found)
    print(f"Files with hits : {len(hits)}")
    print(f"Total occurrences: {total}")
    print("-" * 70)
    for rel in sorted(hits):
        detail = ", ".join(f"{kw}={count}" for kw, count in hits[rel])
        print(f"{rel}\n    {detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
