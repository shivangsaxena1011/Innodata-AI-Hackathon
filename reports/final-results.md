# CodeForge AI: final results

Team TECH TITAN (Shivang Saxena, Rani Malviya) · Innodata AI Hackathon 2026, Track 1 (Coding Task Factory).
Every number here comes from executed tests in Docker and from Harbor 0.26.0 trials. The
raw evidence is linked from each section. Nothing was edited by hand.

> **Target Repository:** Built and validated on the official compulsory hackathon repository **`pallets/click`** @ pinned baseline commit `08b803cf32ceb2ae6a772c62d5da42757a897d44`.

---

## 1. Validated Harbor tasks on the official repository (`pallets/click`)
Repository `click` @ `08b803cf32ceb2ae6a772c62d5da42757a897d44` (pinned commit).
Run ID: `20261130-021905-click`. Baseline test suite: **2,628 passing original tests**, 0 failing, 0 flaky across 3 runs.

| # | Task | Archetype | Hidden tests | Regression tests | Validity Score | AST mutants killed | Semantic mutants | Changed-line coverage | Oracle / nop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Enable dry-run state tracking for commands | state_machine | 9 | 2,628 | 97.7 | 69% (11/16) | 4/4 (100%) | 100% | 1.0 / 0.0 |
| 2 | Interactive confirmation for sensitive options | component_interaction | 8 | 2,628 | 98.1 | 100% (8/8) | 3/4 (75%) | 100% | 1.0 / 0.0 |

For both tasks, all verification gates passed:
- **Baseline control:** 2,628 original Click tests pass consistently across 3 Docker runs;
- **Negative control (RED):** each hidden test fails cleanly on the original baseline commit (exit code non-zero);
- **Positive control (GREEN):** each hidden test passes with the reference implementation;
- **Regression control:** 2,628/2,628 original Click tests still pass with the reference patch;
- **Stability control:** 3 repeated Docker test runs produce identical results;
- **Independence & Traceability:** every acceptance criterion is traced to tests (0 errors, 0 warnings);
- **Mutation control:** killed 11/16 AST mutants and 4/4 semantic mutants for Task 1; 8/8 AST mutants and 3/4 semantic mutants for Task 2;
- **Leakage & Shortcut check:** zero leakage, zero hardcoded test literals in code;
- **`harbor lint`:** no findings;
- **Harbor Oracle & Nop:** Oracle reward 1.0 (100%), Nop reward 0.0 (0%).

**Autonomous Self-Healing Loops Observed:**
- **Dynamic Repair (Task 1):** Positive control initially failed due to test setup assertion; diagnosis isolated the failure, regenerated hidden tests with specific test fixtures, and attempt 2 passed all controls.
- **Regression Repair (Task 2):** Reference implementation initially broke an existing Click invariant in regression tests (`test_context`); blame analysis isolated the break to reference implementation, generated a surgically scoped reference patch, and attempt 2 passed all 2,628 regression tests.
- **AST Counter-Example Strengthening (Task 2):** Surviving mutants were fed back into the test generator as counter-examples, increasing the mutation kill rate from 87.5% to **100% (8/8 killed)**!

---

## 2. Cross-task discrimination matrix on `pallets/click` (2 × 2)
`codeforge crosscheck click` evaluates hidden tests from Task $i$ against reference solutions from Task $j$ using official Harbor packages. Saved in [`cross_task_validation_click.json`](cross_task_validation_click.json).

| tests \ reference | R1: Dry-Run State Tracking | R2: Interactive Confirmation |
|---|---|---|
| **T1** Dry-Run State Tracking | **pass** | fail |
| **T2** Interactive Confirmation | fail | **pass** |

- **Diagonal:** **2/2 (100%)** pass.
- **Off-Diagonal:** **2/2 (100%)** fail.
- **Discrimination Rate:** **1.0 (100%)** — empirical proof of zero cross-task leakage and high specificity.
- **Pairwise Similarity:** **0.0754** (mean), **Diversity Score: 0.9246 (92.5%)**.

---

## 3. Harbor Agent Benchmarks on `pallets/click`
Official Harbor benchmark trials (`codeforge benchmark --repo click`):

| Agent | Task | Archetype | Outcome | Reward | Feature Pass | Regression Pass | Total Time (s) |
|---|---|---|---|---|---|---|---|
| **nop** | Dry-run state tracking | state_machine | unsolved | **0.0** | 0.0 | 1.0 | 40.0s |
| **nop** | Interactive confirmation | component_interaction | unsolved | **0.0** | 0.0 | 1.0 | 41.6s |
| **oracle** | Dry-run state tracking | state_machine | solved | **1.0** | 1.0 | 1.0 | 42.0s |
| **oracle** | Interactive confirmation | component_interaction | solved | **1.0** | 1.0 | 1.0 | 42.3s |

- **nop Control:** **0% pass rate** (0 solved, 2 unsolved). Confirms tasks cannot be cheated by no-ops.
- **oracle Control:** **100% pass rate** (2 solved, 0 unsolved). Confirms tasks are 100% solvable in Harbor 0.26.0 container runtime.

---

## 4. Validated Harbor tasks on the sample repository (`shopcart`)
Repository `shopcart` @ `e4eee2fdf7755a6ffef7253e9b11621f85fd92f2` (deterministic sample commit).

| # | Task | Archetype | Hidden tests | Regression tests | Validity | AST mutants killed | Semantic mutants | Changed-line coverage | Oracle / nop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Support promotional discount codes in cart pricing | business rule | 10 | 27 | 98.5 | 80% (12/15) | 4/4 | 100% | 1.0 / 0.0 |
| 2 | Add order refund and return lifecycle states | state machine | 7 | 27 | 99.2 | 89.5% | 4/4 | 100% | 1.0 / 0.0 |
| 3 | Add inventory valuation and stock report aggregation | query / aggregation | 7 | 27 | 95.7 | 92% (23/25) | 2/4 | 100% | 1.0 / 0.0 |
| 4 | Add volume-based discount configuration policy | configuration policy | 13 | 27 | 99.2 | 90% (27/30) | 4/4 | 97.1% | 1.0 / 0.0 |

For every task, these gates passed:
- negative control: each hidden test fails on the original code;
- positive control: each hidden test passes with the reference;
- regression: 27/27 original tests still pass;
- stability: three identical runs;
- independence: every acceptance criterion is traced to tests;
- leakage: none found;
- `harbor lint`: no findings.

Tasks 1–3 come from `codeforge run sample -n 3` (run `reports/20261120-001449-shopcart/`).
Task 4 comes from the dashboard's **Forge** button (`reports/20261120-002426-web-2acafa/`).

**What the loops did:**
- **Test strengthening** (task 1): the 8 mutants that survived the first round went back to
  the test generator as counter-examples. The new tests killed 16 mutants instead of 11,
  with every control still passing, so they were adopted.
- **Repair** (task 3): the first reference failed the positive control. The loop
  regenerated only the reference, and attempt 2 passed.
- **Rejections** (earlier runs): tasks whose generated tests misused the existing API were
  rejected. That led to the traceback-based repair diagnosis.

## 2. Cross-task validation: the full 4 × 4 matrix
`codeforge crosscheck shopcart` uses only the shipped packages: tests from `tests/feature/`,
references decoded from `solution/solve.sh`, and the environment from `environment/`.
Saved in [`cross_task_validation.json`](cross_task_validation.json).

| tests \ reference | R1 inventory | R2 refund | R3 volume discount | R4 promo codes |
|---|---|---|---|---|
| **T1** inventory valuation | **pass** | fail | fail | fail |
| **T2** refund lifecycle | fail | **pass** | fail | fail |
| **T3** volume discount | fail | fail | **pass** | fail |
| **T4** promo codes | fail | fail | fail | **pass** |

Each reference passes its own tests (**4/4**) and fails every other task's tests: **12/12**
cross-task combinations fail. The tasks test genuinely different behaviour. They come from
4 distinct archetypes, and the mean pairwise similarity of the 3-task run was 0.045.

### 2b. All seven shipped packages: 7 × 7 discrimination matrix
`codeforge crosscheck all` runs on every shipped package across `click`, `shopcart`, and `cachetools`.
Saved in [`cross_task_validation_all.json`](cross_task_validation_all.json).

| tests \ reference | R1 cachetools | R2 click dry-run | R3 click confirm | R4 inventory | R5 refund | R6 vol discount | R7 promo codes |
|---|---|---|---|---|---|---|---|
| **T1** cachetools | **pass** | fail | fail | fail | fail | fail | fail |
| **T2** click dry-run | fail | **pass** | fail | fail | fail | fail | fail |
| **T3** click confirm | fail | fail | **pass** | fail | fail | fail | fail |
| **T4** inventory | fail | fail | fail | **pass** | fail | fail | fail |
| **T5** refund | fail | fail | fail | fail | **pass** | fail | fail |
| **T6** vol discount | fail | fail | fail | fail | fail | **pass** | fail |
| **T7** promo codes | fail | fail | fail | fail | fail | fail | **pass** |

- **Diagonal:** **7/7 (100%)** pass.
- **Off-diagonal:** **42/42 (100%)** fail: 14/14 same-repository and 28/28 cross-repository combinations fail cleanly.
- **Empirical result:** All expectations met = `True`. Genuinely distinct specifications, zero cross-task contamination.

## 3. Controls through Harbor (no model involved)

| Check | Result | Evidence |
|---|---|---|
| Oracle agent (reference solution) on every package | reward **1.0**, 4/4 | `validation/validation.json` in each package |
| Final re-validation: oracle on all 5 shipped packages (4 shopcart + 1 cachetools), 2026-11-20 | **5/5 solved**, reward 1.0, feature and regression pass rate 1.0 | `reports/benchmark-20261120-055508-oracle/benchmark.md` |
| `harbor lint` on all 5 shipped packages | no findings (5/5) | final audit run |
| `nop` agent (no changes) on every package | reward **0.0**, 4/4 graded | `reports/benchmark-20261120-030556-nop/benchmark.md` |
| `codeforge evaluate <refund task> --agent oracle` | solved, reward 1.0 | rerun during the audit |

## 4. Generalization on public repositories (not the Innodata repository)

| Repository | License | Commit | Analysis | Environment + baseline (3 runs) | Task generation |
|---|---|---|---|---|---|
| [tkem/cachetools](https://github.com/tkem/cachetools) | MIT | `c5de5137153b` | python, pytest, `src/` layout | **476** pass, 0 fail, 0 flaky | **VALID**: "Add hit_ratio property to CacheInfo" (query/aggregation). 8 hidden tests protecting 476 regression tests; validity **100**; AST 100%, semantic 4/4, coverage 100%; oracle 1.0 / nop 0.0; the reference also updated the `.pyi` type stub |
| [msiemens/tinydb](https://github.com/msiemens/tinydb) | MIT | `edff96aeb261` | python, pytest, uv-managed | **227** pass, 0 fail, 0 flaky | **REJECTED** (honest): "Add Document Validation Rules". After 3 repair attempts with `gemini-3.1-flash-lite`, the reference still passed only 6/9 hidden tests (atomic validation in `update`/`upsert`/`update_multiple`). No package was shipped. |
| [lukeed/clsx](https://github.com/lukeed/clsx) | MIT | `925494cf31bc` | javascript detected | not attempted | **Unsupported**: tests use `uvu`, which the Node adapter (node:test / vitest / jest) does not cover. Reported, not faked. |

Evidence: `reports/20261120-052818-cachetools/`, `reports/20261120-052944-cachetools/`,
`reports/20261120-052856-tinydb/`, `reports/20261120-053444-tinydb/`, and
`generated_tasks/cachetools/`.

## 5. Agent benchmark (real AI agent)
**Pending, not executed yet. No results exist, and none are claimed.** The status was checked
at 2026-11-20 11:16 IST: the scheduled task `codeforge-agent-benchmark` had **0 runs**, and
`reports/benchmark.json` / `reports/benchmark.md` did not exist yet. To avoid a duplicate job,
it was not started manually.

The real-agent benchmark (Harbor's `gemini-cli` agent on the free Gemini tier) could not run
earlier because every free Flash model had used its daily quota
(`GenerateRequestsPerDayPerProjectPerModel-FreeTier = 20`). The one-time run is scheduled for
**2026-11-20 14:00 IST**, after the 13:30 IST reset:

```
uv run python -m codeforge.main benchmark --agent gemini-cli --repo shopcart \
  --models "gemini/gemini-2.5-flash,gemini/gemini-3.5-flash,gemini/gemini-3.6-flash,gemini/gemini-3.7-flash"
```

When it finishes, it will write `reports/benchmark.json` and `reports/benchmark.md` and
update this section. A task counts as solved only on verifier reward 1.0. Quota and
infrastructure errors are reported separately.

## 6. CodeForge's own test suite

| Suite | Result |
|---|---|
| Unit tests (`python -m pytest tests/unit`) | **55 passed** |
| Integration (`python -m pytest tests/integration`; real Docker + Harbor oracle/nop) | **3 passed** |
| Lint (`ruff check src tests`) | clean |
| Clean install in a fresh copy (`uv sync` → doctor → analyze → tests → serve) | passed (see `final_project_audit.md` §5) |
