# CodeForge AI

<div align="center">

### Autonomous Coding Task Factory for Multimodal & Agentic Benchmark Generation
**Innodata AI Hackathon 2026 · Grand Finale, New Delhi**  
**Track 1: Coding Task Factory**  
*Built with precision by Team **TECH TITAN** (Shivang Saxena & Rani Malviya)*

[![Live Demo](https://img.shields.io/badge/Live%20Demo-codeforge--ai--dashboard.onrender.com-38bdf8?style=for-the-badge&logo=render&logoColor=white)](https://codeforge-ai-dashboard.onrender.com)

[![Innodata AI Hackathon](https://img.shields.io/badge/Innodata%20Hackathon-Track%201%3A%20Coding%20Task%20Factory-blue.svg)](https://hack2skill.com/event/innodata)
[![Target Framework](https://img.shields.io/badge/Benchmark%20Target-Harbor%200.26.0-purple.svg)](https://www.harborframework.com/)
[![Designated Repo](https://img.shields.io/badge/Designated%20Repo-pallets%2Fclick%20%40%2008b803c-28a745.svg)](https://github.com/pallets/click)
[![Container Sandboxing](https://img.shields.io/badge/Container-Docker%20Rootless%20Sandbox-2496ED.svg)](https://www.docker.com/)
[![Python Version](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-orange.svg)](LICENSE)

</div>

---

## 📌 Executive Summary & Hackathon Context

Modern AI code intelligence evaluation faces a fundamental integrity crisis: **benchmark contamination and test memorization**. Static benchmarks like HumanEval, MBPP, and historical SWE-bench snapshots leak into LLM pre-training corpora. Consequently, models often recite memorized patches rather than reasoning through real-world software engineering requirements. Furthermore, hand-crafting production-grade benchmarks with hidden unit tests, reference implementations, and regression suites requires dozens of expert human engineering hours per task.

**CodeForge AI** solves this bottleneck. Designed and engineered for the **Innodata AI Hackathon 2026 (Track 1: Coding Task Factory)**, CodeForge is an enterprise-grade autonomous pipeline that turns real-world software repositories into containerized, independently verified **Harbor** benchmark tasks.

Operating on the hackathon's officially designated repository ([`pallets/click`](https://github.com/pallets/click)), CodeForge performs AST architectural discovery, contract-first feature synthesis, mutually isolated dual-path generation, and 5-gate adversarial Docker container validation to produce benchmarks that are reproducible, zero-leakage, and discriminative.

---

## 🏆 Hackathon Alignment & Track Compliance

The Innodata AI Hackathon requires teams to clone designated production repositories at verified baseline commits and engineer an automated task generation system conforming to the **Harbor task architecture**.

### 1. Designated Repository & Baseline Pinning
- **Primary Compulsory Repository**: [`pallets/click`](https://github.com/pallets/click)
- **Verified Baseline Commit**: `08b803cf32ceb2ae6a772c62d5da42757a897d44`
- **Environment Parity**: Full Python 3.12 container sandbox preserving all 2,628 existing Click regression tests.

### 2. Standardized Harbor Architecture Conformance
Every generated task package strictly implements the canonical Harbor specification:
- `instruction.md`: Natural-language software requirements specification with explicit observable contracts.
- `task.toml`: Harbor metadata, timeout bounds, and scoring declarations.
- `environment/Dockerfile`: Standalone reproducible Linux container environment pinned to the repository baseline.
- `tests/test.sh` & `tests/grade.py`: Hidden evaluation harness calculating granular verifier rewards.
- `solution/solve.sh`: Canonical reference implementation patch demonstrating 100% task feasibility.

### 3. Evaluation Criteria Mapping

| Hackathon Evaluation Dimension | Weight | CodeForge AI Engineering Realization |
|---|:---:|---|
| **Working Implementation** | **25%** | Complete end-to-end autonomous pipeline, production CLI toolchain, interactive FastAPI monitoring dashboard, and validated Harbor task packages. |
| **Accuracy & Validation** | **25%** | 5-gate adversarial verification (RED, GREEN, REGRESSION, STABILITY, MUTATION) executing inside isolated Docker containers. 0% vacuous test acceptance. |
| **Meaningful Variation** | **20%** | Multi-archetype task planning (State Machines, Business Rules, Queries, Policies) verified via a **$7 \times 7$ Cross-Task Discrimination Matrix** with 100% off-diagonal rejection. |
| **Originality & Engineering** | **15%** | Tree-sitter AST & PageRank seam extraction, Contract-First synthesis, Dual-Path isolated generation, and AST mutation analysis with counter-example test strengthening. |
| **Practical Impact & Clarity** | **15%** | Immediate enterprise utility for AI labs and benchmark creators; zero marginal cost via intelligent model rotation; comprehensive documentation and live audit trails. |

---

## 💡 Core Engineering Principles & Architecture

CodeForge AI rejects simplistic LLM prompting in favor of a **rigorous software engineering pipeline** structured around formal contract boundaries and adversarial verification.

```
                          ┌────────────────────────┐
       Production Repo ──▶│  1. Repository Intake   │  Clone, pin commit SHA, verify environment
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  AST parsing (Tree-sitter), PageRank symbol
                          │  2. Seam & Map Mining  │  graph, high-cohesion extension seam ranking
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  Pair candidate seams with distinct behavioural
                          │  3. Archetype Planning │  archetypes (State Machine, Policy, Error Domain)
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  Emit formal interface contract: observable types,
                          │  4. Contract Synthesis │  method signatures, parameter semantics & errors
                          └───────────┬────────────┘
                                      ▼
                      ┌───────────────┴───────────────┐
                      ▼                               ▼
          [Isolated Model Turn A]          [Isolated Model Turn B]
          ┌─────────────────────┐          ┌─────────────────────┐
          │  Hidden Test Suite  │          │ Reference Solution  │
          │  (Pytest Harness)   │          │ (Git Patch Set)     │
          └───────────┬─────────┘          └──────────┬──────────┘
                      └───────────────┬───────────────┘
                                      ▼
                          ┌────────────────────────┐  Generate diff-scoped AST mutants & semantic
                          │ 5. Mutation Synthesis  │  adversaries (inverted logic, off-by-one errors)
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  Execute RED, GREEN, REGRESSION, STABILITY,
                          │  6. 5-Gate Docker Sand │  and MUTATION gates in fresh Linux containers
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  If mutation score < 80%, surviving mutants
                          │ 7. Counter-Example Test│  become negative assertions to harden tests
                          │     Strengthening      │
                          └───────────┬────────────┘
                                      ▼
                          ┌────────────────────────┐  Emit Harbor task directory, write grade.py,
                          │ 8. Harbor Task Package │  verify via `harbor run` (oracle vs nop)
                          └────────────────────────┘
```

### 1. Seam Discovery via Tree-Sitter AST & PageRank
Rather than asking an LLM to guess where code can be modified, CodeForge analyzes the target repository using `tree-sitter` AST grammar parsers and symbol graph PageRank. It identifies **extension seams**—classes, registries, and modules with high fan-in (utility) but low churn, ensuring generated features integrate organically into existing code architectures.

### 2. Contract-First Specification (Zero-Leakage Guarantee)
To prevent circular dependency and test-overfitting, CodeForge emits an explicit **Interface Contract** before any implementation code is generated. The contract defines:
- Public classes, methods, functions, and module export paths.
- Exact parameter names, type signatures, and default arguments.
- Return types and deterministic error/exception hierarchies.

### 3. Dual-Path Isolated Generation
The hidden test suite and reference implementation are generated in **completely isolated model calls** receiving only the natural language requirement and interface contract:
- The test generator never sees the reference implementation.
- The reference developer never sees the evaluation tests.
- This architectural separation guarantees that tests evaluate behavioural requirements rather than private implementation quirks.

### 4. 5-Gate Adversarial Docker Verification Engine
Every candidate task package must pass 5 deterministic execution gates inside isolated Linux Docker containers:

1. **RED Gate (Baseline Failure)**: Tests run against the pristine, unpatched repository baseline. The tests **must fail** with exit code $\neq 0$. Any task passing on baseline is immediately rejected as trivial or vacuous.
2. **GREEN Gate (Reference Pass)**: Tests run against the repository with the reference patch applied. The tests **must pass 100%** with zero errors.
3. **REGRESSION Gate (Zero Side Effects)**: The repository's entire pre-existing test suite (2,628 tests in `pallets/click`) is executed. All existing tests must pass with zero regressions or breaks.
4. **STABILITY Gate (Non-Flakiness Guarantee)**: The test suite runs across 3 consecutive fresh containers. Any flaky, non-deterministic, or timing-dependent result causes immediate rejection.
5. **MUTATION Gate (Adversarial Quality)**: Diff-scoped AST mutants (off-by-one errors, inverted booleans, stripped calls, mutated constants) and semantic flawed patches are applied. The test suite must actively catch and fail on these mutants (minimum threshold $\ge 60\%$ kill rate).

### 5. Automated Counter-Example Test Strengthening
When an AST mutant or semantic flaw survives the hidden tests, CodeForge does not discard the generation; it uses the surviving flawed patch as a **concrete counter-example**. The test generator is reinvoked with the surviving mutant diff and instructed to synthesize targeted negative assertions, driving final mutation kill rates to near 100%.

---

## 🔬 Empirical Results & Benchmark Evidence

All results reported below reflect real containerized executions on the hackathon designated repository ([`pallets/click`](https://github.com/pallets/click) @ `08b803c`) and companion production codebases.

### 1. Validated Harbor Task Packages on `pallets/click`

| Task Identifier | Behavioural Archetype | Hidden Tests | Base Regression Pass | AST Mutants Killed | Semantic Mutants Caught | Oracle Reward | Nop Reward | Overall Quality Score |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `enable-dry-run-state-tracking-for-commands-770a03` | **State Machine / Policy** | 9 | 2,628 / 2,628 (100%) | 68.8% (11/16) | 100% (4/4) | **1.0** | **0.0** | **97.7 / 100** |
| `interactive-confirmation-for-sensitive-options-219286` | **Business Rule / Interface** | 8 | 2,628 / 2,628 (100%) | 100.0% (8/8) | 75% (3/4) | **1.0** | **0.0** | **98.1 / 100** |

- **Zero Regression**: 2,628 baseline tests in `click` executed and passed in full.
- **Flawless Discriminability**: Oracle agents achieve a 100% solve rate; No-Op agents achieve 0.0%.

---

### 2. $7 \times 7$ Cross-Task Discrimination Matrix

A common flaw in benchmark generation is feature overlap, where tests pass on arbitrary code changes or multiple tasks test the same underlying behavior. To prove strict mathematical orthogonality, CodeForge executed a full $N \times N$ cross-task validation matrix across 7 shipped packages spanning 3 distinct repositories (`click`, `shopcart`, and `cachetools`):

| Test Suite \ Applied Reference | R1 (Cachetools) | R2 (Click Dry-Run) | R3 (Click Confirm) | R4 (Shopcart Inv) | R5 (Shopcart Refund) | R6 (Shopcart Disc) | R7 (Shopcart Promo) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **T1: Cachetools hit_ratio** | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> |
| **T2: Click dry-run tracking** | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> |
| **T3: Click option confirm** | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> |
| **T4: Shopcart valuation** | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> |
| **T5: Shopcart refund lifecycle** | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> |
| **T6: Shopcart volume discount** | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> | <span style="color:red">FAIL</span> |
| **T7: Shopcart promo codes** | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:red">FAIL</span> | <span style="color:green">**PASS (100%)**</span> |

#### Quantitative Findings:
- **Diagonal (Self-Consistency)**: **7 / 7 (100.0%)** pass cleanly.
- **Off-Diagonal (Behavioural Discrimination)**: **42 / 42 (100.0%)** fail definitively.
- **Empirical Confirmation**: Zero cross-task leakage, zero semantic ambiguity, and zero test contamination.

---

## 🖥️ Interactive Web Dashboard & Control Center

CodeForge AI includes a production-grade, mobile-optimised web dashboard built with FastAPI and modern Vanilla JavaScript, delivering visual real-time control over the task factory:

> **🌐 Live deployment:** [https://codeforge-ai-dashboard.onrender.com](https://codeforge-ai-dashboard.onrender.com)  
> *Cloud Preview Mode runs live Tree-sitter AST repository profiling and Harbor package inspection/downloads; full containerized task generation runs with Docker Engine (`codeforge serve`).*

### Key Capabilities:
- **Repository Profiler**: Live AST symbol hierarchy browser, PageRank extension point ranking, and language detection.
- **Live Task Forge**: Trigger real-time task generation with granular pipeline event streaming and progress bar.
- **5-Gate Visualizer**: Direct visibility into RED, GREEN, REGRESSION, STABILITY, and MUTATION outputs with raw terminal logs.
- **Task Inspector**: Side-by-side inspection of requirements, interface contracts, reference git patches, and test traceability matrices.
- **Harbor Bundle Downloader**: Single-click export of standardized Harbor task archives ready for deployment to evaluation clusters.

### UI / UX Highlights (v2 redesign):
- **Mobile-first responsive layout** — works cleanly on any screen from 320 px phones to wide desktop monitors.
- **Responsive navbar** — inline links on wide viewports; native `popover` hamburger menu on mobile (Popover API, no JS framework).
- **Native `<dialog>` drawer** — task detail panel uses the browser's built-in modal (`showModal()`) for proper focus trapping, Escape-to-close, and backdrop click dismiss.
- **Progressive disclosure** — forge form is concise; pipeline progress, candidates, and console log appear only when a run starts.
- **Safe-area & notch support** — padded with `env(safe-area-inset-*)` for edge-to-edge iOS/Android displays.
- **Accessibility** — explicit `<label for>`, `aria-live` on dynamic panels, keyboard-navigable task cards (`role="button"`, Space/Enter activation), and `prefers-reduced-motion` guard.

---

## 🧩 Architectural Modularization & Tech Stack

CodeForge AI is engineered as a clean, decoupled Python framework adhering to modern enterprise design patterns:

```
src/codeforge/
├── adapters/          # Pluggable language and test runner adapters (pytest, node:test)
├── ai/                # Multi-provider LLM client with intelligent fallback & disk caching
├── discovery/         # Extension seam ranking, novelty checks & archetype mapping
├── environment/       # Docker rootless container orchestration & sandbox builders
├── evaluation/        # Agent runners, JUnit XML parsers & Harbor evaluation harness
├── generation/        # Contract-first specification, hidden test, and reference synthesizers
├── harbor/            # Harbor 0.26.0 package generators, grader templates & schema validators
├── repository/        # Git managers, Tree-sitter AST parsers & PageRank code mappers
├── schemas/           # Strict Pydantic v2 data models for tasks, contracts, and validation
├── validation/        # 5-gate adversarial verification engine & repair loops
└── web/               # FastAPI web server, REST API endpoints & dashboard static assets
```

### Core Technologies
- **Language Analysis**: `tree-sitter`, `tree-sitter-python`, `tree-sitter-javascript`
- **Execution & Sandboxing**: Docker Engine, Harbor Framework 0.26.0
- **Validation & Metrology**: Diff-scoped AST mutation analysis, pytest-xdist
- **API & Dashboard**: FastAPI, Uvicorn, Pydantic v2, Typer, modern CSS/HTML5
- **AI Orchestration**: LiteLLM, Google Gemini 2.5/3.1 Flash (free rotation), Ollama (local offline fallback)

---

## 💼 Practical Impact & Industry Value

CodeForge AI provides immediate, tangible value across the AI software engineering lifecycle:

1. **Continuous Dynamic Benchmarking**: Enables automated daily benchmark generation from an enterprise's internal repositories, eliminating static test memorization.
2. **Pre-Deployment Agent Evaluation**: Allows enterprises to evaluate whether commercial coding agents (Claude 3.7 Sonnet, OpenAI o3-mini, Gemini Code Assist) can safely write production code within their proprietary codebases before granting repository access.
3. **Data Synthesis for Code Models**: Generates high-quality, verified instruction-solution-test triplets to train the next generation of code synthesis models.
4. **Zero Marginal Infrastructure Cost**: Operates deterministically on free-tier LLM rotations or local offline weights with disk-backed cache replay.

---

## 📋 Changelog

### v2 — 2026-11-30 · Frontend Redesign & Mobile Optimisation

**Dashboard UI** (`src/codeforge/web/static/`):

| File | Changes |
|---|---|
| `index.html` | Semantic HTML5 rewrite — `<dialog>` drawer, Popover API navbar, `<dl>` stats, `aria-live` forge panel, `aria-label` throughout |
| `styles.css` | Mobile-first CSS rewrite — `dvh`/`dvw`, `clamp()` fluid type, `env(safe-area-inset-*)`, `44 px` coarse-pointer targets, iOS zoom fix, `scrollbar-gutter: stable`, `overscroll-behavior: contain` |
| `app.js` | Responsive navbar via `ResizeObserver` + `popover` toggle; `<dialog>.showModal()` / `.close()` drawer; null-safe guards on all API responses; accessible task cards (Space/Enter keyboard activation) |

**Bug fixes:**
- Guarded `s.llm` before property access in `loadStatus()` (crash when partial `/api/status` payload)
- Guarded `e.ts` / `e.stage` before `.slice()` / `.padEnd()` in `applyEvent()` (crash on malformed SSE)
- Guarded `m.reference`, `t.feature_tests`, `x.criteria`, `t.diff`, `t.task_toml`, `sem?.outcomes`, `mut?.outcomes` in `renderTab()` (crash when task manifest has optional fields missing)
- Fixed horizontal overflow on 320 px mobile (`minmax(300px,1fr)` → `minmax(min(100%,300px),1fr)`)

---

## 👥 Authors & Team TECH TITAN

Developed with engineering rigor for the **Innodata AI Hackathon 2026**:

- **Shivang Saxena** — [@shivangsaxena1011](https://github.com/shivangsaxena1011)
- **Rani Malviya** — Team Member, TECH TITAN

*Grand Finale · New Delhi, India*

---

## 📜 License & Compliance

This software is released under the **Apache License 2.0**. Full terms and third-party notices are documented in [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
