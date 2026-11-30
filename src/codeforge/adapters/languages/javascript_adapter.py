"""Node.js adapter (experimental): projects tested with node:test, vitest or jest.

Repository analysis is fully supported for JavaScript. Execution uses each framework's own
JUnit reporter. AST mutation is not implemented for JavaScript; CodeForge reports it as
unsupported and relies on LLM-generated semantic mutants for test-quality evidence.
"""

from __future__ import annotations

import re
import shlex

from codeforge.adapters.languages.base import LanguageAdapter
from codeforge.schemas.repository import RepositoryProfile


class JavaScriptAdapter(LanguageAdapter):
    name = "node"
    language = "javascript"
    supports_ast_mutation = False

    def __init__(self, framework: str | None = None):
        self.framework = framework or "node:test"
        # The framework is part of the name so `adapter_by_name(profile.adapter)` rebuilds the
        # same adapter (a bare "node" would silently fall back to node:test).
        self.name = self.framework if self.framework.startswith("node") else \
            f"node:{self.framework}"

    def base_image(self, profile: RepositoryProfile) -> str:
        return "node:22-slim"

    def dockerfile(self, profile: RepositoryProfile, base_image: str) -> str:
        pm = profile.package_manager or "npm"
        install = {"npm": "npm ci || npm install", "yarn": "corepack enable && yarn install "
                   "--frozen-lockfile", "pnpm": "corepack enable && pnpm install --frozen-lockfile"}
        return (
            f"FROM {base_image}\n\nWORKDIR /app\nCOPY repo/ /app/\n\n"
            f"RUN {install.get(pm, install['npm'])}\n"
        )

    # Verifier hardening: the agent's /app (including node_modules) is copied into the
    # verifier, so dependencies are stashed at build time and restored before grading;
    # the grader needs python3, which node images do not ship.
    def verifier_dockerfile_extra(self) -> str:
        return ("RUN command -v python3 >/dev/null || (apt-get update && apt-get install -y "
                "--no-install-recommends python3 && rm -rf /var/lib/apt/lists/*)\n"
                "RUN if [ -d /app/node_modules ]; then cp -a /app/node_modules "
                "/opt/verifier_node_modules; fi\n")

    def verifier_restore_shell(self) -> str:
        return ("if [ -d /opt/verifier_node_modules ]; then rm -rf /app/node_modules && "
                "cp -a /opt/verifier_node_modules /app/node_modules; fi")

    def test_shell(self, test_paths: list[str], junit_path: str, extra_args: str = "") -> str:
        paths = " ".join(shlex.quote(p) for p in test_paths)
        junit_path = shlex.quote(junit_path)
        if self.framework == "vitest":
            return f"npx vitest run --reporter=junit --outputFile={junit_path} {paths}"
        if self.framework == "jest":
            return (f"JEST_JUNIT_OUTPUT_FILE={junit_path} npx jest --ci "
                    f"--reporters=default --reporters=jest-junit {paths}")
        return (f"node --test --test-reporter=junit --test-reporter-destination={junit_path} "
                f"{paths}")

    def feature_test_path(self, profile: RepositoryProfile, slug: str) -> str:
        base = profile.test_dirs[0] if profile.test_dirs else "test"
        safe = re.sub(r"[^a-z0-9-]", "-", slug.lower())
        return f"{base}/codeforge-{safe}.test.js"

    def test_style_hint(self, profile: RepositoryProfile) -> str:
        return f"Write {self.framework} tests using the project's module system."
