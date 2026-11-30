"""Language detection by file extension, weighted by line count."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

EXTENSIONS: dict[str, str] = {
    ".py": "python", ".pyi": "python",
    ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".java": "java", ".kt": "kotlin", ".go": "go", ".rs": "rust", ".rb": "ruby",
    ".php": "php", ".cs": "csharp", ".cpp": "cpp", ".cc": "cpp", ".c": "c", ".h": "c",
    ".swift": "swift", ".scala": "scala",
}

TEST_DIRS = {"tests", "test", "__tests__", "testing", "spec"}
_TEST_NAME = re.compile(
    r"^(test_.+|.+_test\.\w+|.+\.(test|spec)\.\w+|tests?\.\w+|conftest\.py)$")


def language_of(path: str) -> str | None:
    return EXTENSIONS.get(Path(path).suffix.lower())


def is_test_path(path: str) -> bool:
    """True for files in a test directory or with a test-style file name. Matches whole path
    segments and file-name patterns only, so `latest_prices.py` or `testimonials.py` are not
    tests."""
    parts = path.replace("\\", "/").lower().strip("/").split("/")
    return any(d in TEST_DIRS for d in parts[:-1]) or bool(_TEST_NAME.match(parts[-1]))


def detect_languages(root: Path, files: list[str]) -> dict[str, int]:
    """Return {language: source line count}, largest first."""
    counts: Counter[str] = Counter()
    for rel in files:
        lang = language_of(rel)
        if not lang:
            continue
        try:
            with open(root / rel, encoding="utf-8", errors="ignore") as fh:
                counts[lang] += sum(1 for _ in fh)
        except OSError:
            continue
    return dict(counts.most_common())
