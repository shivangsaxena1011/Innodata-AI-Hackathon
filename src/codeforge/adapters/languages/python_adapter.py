"""Python adapter: pip-installable or requirements-based projects tested with pytest."""

from __future__ import annotations

import logging
import re
import shlex

from codeforge.adapters.languages.base import LanguageAdapter
from codeforge.schemas.repository import RepositoryProfile

PYTEST_PIN = "pytest==8.3.5"
SUPPORTED_PYTHONS = ("3.13", "3.12", "3.11", "3.10", "3.9")

# Run pytest from an ISOLATED interpreter (-I: the agent-controlled working directory is not
# put first on sys.path, so a planted /app/pytest.py, pluggy.py, ... cannot replace the real
# test runner) and append /app afterwards so the repository's own modules stay importable.
# -B: never write bytecode, so mutant/original swaps can never hit a stale .pyc.
PYTEST_RUNNER = ("import sys; sys.path.append('/app'); import pytest; "
                 "raise SystemExit(pytest.main(sys.argv[1:]))")

log = logging.getLogger(__name__)


def choose_python(requires: str | None) -> str:
    """Pick the newest supported CPython that satisfies a `requires-python` spec. A bare
    version ("3.11", from a codeforge.toml override) means exactly that minor version."""
    if not requires:
        return "3.12"
    spec = requires.strip()
    if re.fullmatch(r"\d+(\.\d+)*", spec):
        spec = f"=={spec}"
    for ver in SUPPORTED_PYTHONS:
        if _satisfies(ver, spec):
            return ver
    log.warning("requires-python %r matches no supported CPython %s; using 3.12",
                requires, SUPPORTED_PYTHONS)
    return "3.12"


def _satisfies(ver: str, spec: str) -> bool:
    v = tuple(int(x) for x in ver.split("."))  # (major, minor)
    for clause in spec.split(","):
        m = re.match(r"\s*(>=|<=|==|~=|>|<|!=)\s*(\d+(?:\.\d+)*)(\.\*)?", clause)
        if not m:
            continue
        op, raw, star = m.groups()
        full = tuple(int(x) for x in raw.split("."))
        target = (full + (0, 0))[:2]
        if op == "~=":
            # ~=X.Y.Z means >=X.Y.Z, ==X.Y.*; ~=X.Y means >=X.Y, ==X.*
            prefix = full[:-1] if len(full) > 1 else full
            ok = v >= target and v[: len(prefix)] == prefix[:2]
        elif op in ("==", "!="):
            n = min(len(full), 2)
            same = v[:n] == full[:n] if (star or len(full) <= 2) else \
                v == full[:2] and all(x == 0 for x in full[2:])
            ok = same if op == "==" else not same
        else:
            ok = {">=": v >= target, "<=": v <= target, ">": v > target,
                  "<": v < target}[op]
            if op == ">" and len(full) > 2 and v == target:
                ok = True  # >3.12.1 is satisfied by later 3.12 patch releases
        if not ok:
            return False
    return True


class PythonAdapter(LanguageAdapter):
    name = "python-pytest"
    language = "python"
    supports_ast_mutation = True

    def base_image(self, profile: RepositoryProfile) -> str:
        return f"python:{choose_python(profile.runtime_version)}-slim"

    def dockerfile(self, profile: RepositoryProfile, base_image: str) -> str:
        reqs = [f for f in profile.dependency_files if re.fullmatch(
            r"(dev-|test-)?requirements([-_.][\w-]+)?\.txt", f)]
        installs = [f"pip install -r {r}" for r in sorted(reqs)]
        if profile.build_command:
            installs.append(" ".join(profile.build_command))
        # Grouped so a failing dependency install fails the build instead of being masked by
        # the `||` fallback (`a && b || c` would run c and succeed when a fails).
        installs.append(
            f'{{ python -c "import pytest" 2>/dev/null || pip install {PYTEST_PIN}; }}')
        run = " && \\\n    ".join(installs)
        return (
            f"FROM {base_image}\n\n"
            "RUN apt-get update && apt-get install -y --no-install-recommends less && "
            "rm -rf /var/lib/apt/lists/*\n\n"
            "ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \\\n"
            "    PYTHONUNBUFFERED=1\n\n"
            "WORKDIR /app\n"
            "COPY repo/ /app/\n\n"
            f"RUN {run}\n"
        )

    def test_shell(self, test_paths: list[str], junit_path: str, extra_args: str = "") -> str:
        paths = " ".join(shlex.quote(p) for p in test_paths)
        # --continue-on-collection-errors: a hidden test module that cannot import yet (the
        # feature does not exist) must not abort the regression suite in the same run.
        extra = f"{extra_args} " if extra_args else ""
        return (f'python -I -B -c "{PYTEST_RUNNER}" {extra}-p no:cacheprovider -q '
                f"--continue-on-collection-errors "
                f"--junitxml={shlex.quote(junit_path)} {paths}").rstrip()

    def stop_on_first_failure_flag(self) -> str:
        return "-x"

    def coverage_shell(self, test_paths: list[str], include: list[str], junit_path: str,
                       json_path: str) -> str | None:
        # Validation-only (CodeForge's own reference/mutants, never agent code), so the
        # standard `python -m coverage run -m pytest` form is fine here.
        paths = " ".join(shlex.quote(p) for p in test_paths)
        inc = shlex.quote(",".join(include))
        return (f"python -B -m coverage run --include={inc} -m pytest -p no:cacheprovider -q "
                f"--continue-on-collection-errors "
                f"--junitxml={shlex.quote(junit_path)} {paths}; "
                f"python -m coverage json -o {shlex.quote(json_path)}")

    def feature_test_path(self, profile: RepositoryProfile, slug: str) -> str:
        base = profile.test_dirs[0] if profile.test_dirs else "tests"
        safe = re.sub(r"[^a-z0-9_]", "_", slug.lower())
        return f"{base}/test_codeforge_{safe}.py"

    def test_style_hint(self, profile: RepositoryProfile) -> str:
        return ("Write pytest tests (plain `def test_...` functions with `assert`, use "
                "`pytest.raises` for errors). Import only from the public modules named in the "
                "interface contract and the existing package. The test file must be "
                "self-contained: build its own objects, do not rely on conftest fixtures.")
