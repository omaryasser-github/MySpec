# Phase 15: Repository Hygiene, Package Distribution & CI Automation

> **Architectural Foundation & Source of Truth:**  
> This phase establishes repository governance, packaging reliability, and automated continuous integration, building on the canonical profile persistence contracts from [Phase 14](phase-14-profile-discovery-precedence-and-persistence-consistency.md) and question engine contracts from [Phase 12](phase-12-question-bank-loading-and-cache-reliability.md). It implements Steps 2, 3, 4, and 6 from [`docs/doc/MySpec Phased Plan.md`](../doc/MySpec%20Phased%20Plan.md), transforming MySpec from a development-only checkout into a verified, installable open-source package.

---

## 1. Objective

Make the MySpec repository professional, legally clear, and reliably installable via standard Python packaging tools (`pip install`, `pip install -e`, and built wheel distributions). 

Specifically:
1. **Packaging Fix (Step 4 of Plan):** Fix the question bank path resolution bug so that question assets are properly packaged as package data and loaded via `importlib.resources`, allowing the MCP server to run anywhere outside of the git source tree.
2. **Licensing & Metadata (Step 2 of Plan):** Add a canonical MIT `LICENSE` file and declare packaging metadata, license, and extras in `pyproject.toml`.
3. **Repository Hygiene (Step 6 of Plan):** Resolve file naming typos (`docs/phases/phase-02-Qusetions-Matrix-Arch.md` $\rightarrow$ `docs/phases/phase-02-questions-matrix-arch.md`), update `.gitignore` with exact addition/removal rules to safely exclude generated runtime output in `output/` while keeping the tracked template `output/output_generation_prompt.md`, and prune stale branch references.
4. **Continuous Integration (Step 3 of Plan):** Implement a robust GitHub Actions CI workflow covering Python 3.10, 3.11, and 3.12 (matching `pyproject.toml`'s `requires-python = ">=3.10"`) that executes the test suite, builds the wheel package, and verifies installation in a clean environment.

---

## 2. Dependencies

* Complete and verify [Phase 14](phase-14-profile-discovery-precedence-and-persistence-consistency.md), ensuring `profile.json` persistence and canonical path precedence are intact.
* Reconcile packaging definitions in `mcp-server/pyproject.toml` with current dependencies (`mcp==2.2.0`, `pydantic>=2.0`).
* Coordinate with [Phase 15.1](phase-15.1-single-source-interview-and-prompt-sync.md), which will add automated prompt synchronization checks into the CI pipeline established here.

---

## 3. Core Architectural Specifications

### 3.1 Package Asset Bundling & Resource Resolution (`questions.py`)

Currently, `get_questions_root()` in `questions.py` uses a fragile relative traversal:
```python
return (Path(__file__).resolve().parents[3] / "questions").resolve()
```
When installed into site-packages via a non-editable wheel or `pip install .`, this path fails because `questions/` is located at the repository root outside `mcp-server/src/`.

**The Contract:**
1. Package Data Relocation: Package the canonical question files inside the Python package under `mcp-server/src/myspec_mcp_server/questions/` (or configure setuptools package data to include the directory).
2. Modern Resource Loading: Use `importlib.resources.files("myspec_mcp_server").joinpath("questions")` as the standard package lookup mechanism.
3. Preserved Override: Retain `MYSPEC_QUESTIONS_PATH` environment variable as the highest-precedence override for local testing and customization:
   ```python
   def get_questions_root() -> Path:
       env_override = os.environ.get("MYSPEC_QUESTIONS_PATH", "").strip()
       if env_override:
           return Path(env_override).expanduser().resolve()
       return importlib.resources.files("myspec_mcp_server").joinpath("questions")
   ```
4. Verification: A non-editable `pip install` in an isolated virtual environment must successfully load question pairs without requiring the source git repository.

### 3.2 Packaging Metadata & Optional Dependencies (`pyproject.toml`)

Update `mcp-server/pyproject.toml` to complete standard PEP 621 metadata:
1. **License & Authors:** Add `license = { text = "MIT" }` (or SPDX identifier `MIT`) and author contact information.
2. **Development Extras:** Add `[project.optional-dependencies]` with a `dev` group:
   ```toml
   [project.optional-dependencies]
   dev = [
       "pytest>=7.0",
       "pytest-cov>=4.0",
       "build>=1.0.0",
   ]
   ```
3. **Package Data Declaration:** Declare inclusion of question markdown files under setuptools package data configuration:
   ```toml
   [tool.setuptools.package-data]
   myspec_mcp_server = ["questions/**/*.md"]
   ```

### 3.3 Licensing & Repository Hygiene

1. **Root `LICENSE`:** Add standard MIT License text at the repository root: `Copyright (c) 2026 Omar Eldeeb`.
2. **Filename Consistency:** Rename `docs/phases/phase-02-Qusetions-Matrix-Arch.md` to `docs/phases/phase-02-questions-matrix-arch.md` using `git mv` with the exact casing:
   ```bash
   git mv docs/phases/phase-02-Qusetions-Matrix-Arch.md docs/phases/phase-02-questions-matrix-arch.md
   ```
   Update all references to the old name across `docs/phases/phase-09.2-system-consistency-and-profile-update.md`, `docs/phases/phase-09.4-repository-cleanup-and-naming-consistency.md`, and `docs/doc/MySpec Phased Plan.md`.
3. **Artifact Isolation (`.gitignore`):**
   - The file `output/output_generation_prompt.md` is an authoritative template and is already tracked by git. Keep it tracked.
   - Ignore generated user profiles and run artifacts in `output/` by appending the following exact lines to `.gitignore`:
     ```gitignore
     # Generated runtime output (keep template prompt tracked)
     output/*
     !output/output_generation_prompt.md
     ```
   - No existing lines need to be removed from `.gitignore`.

### 3.4 Continuous Integration Workflow (`.github/workflows/ci.yml`)

Create `.github/workflows/ci.yml` with the following contract:
1. **Triggers:** Run on `push` to `main` and on `pull_request` targeting `main`.
2. **Runner & Matrix:** Run on `ubuntu-latest` with a matrix matching `pyproject.toml` (`requires-python = ">=3.10"`):
   ```yaml
   strategy:
     matrix:
       python-version: ["3.10", "3.11", "3.12"]
   ```
3. **Test Job Steps:**
   - Checkout repository (`actions/checkout@v4`).
   - Setup Python environment (`actions/setup-python@v5`).
   - Install package in editable mode with development dependencies: `pip install -e "./mcp-server[dev]"`.
   - Run test suite: `pytest -q mcp-server/tests`.
   - Build package distribution: `python -m build mcp-server`.
   - Test isolated wheel install: install the built `.whl` into a clean environment without repo context and execute `myspec-mcp-server --help` and a Python smoke test loading Question Pair 0.

---

## 4. Scope & Target Files

* **Create**: `LICENSE` (MIT license text at repo root)
* **Create**: `.github/workflows/ci.yml` (multi-version test and packaging CI workflow)
* **Modify**: `mcp-server/pyproject.toml` (license metadata, dev extras, package-data configuration)
* **Modify**: `mcp-server/src/myspec_mcp_server/questions.py` (replace fragile parent traversal with `importlib.resources`)
* **Relocate/Copy**: Move or synchronize question bank files to `mcp-server/src/myspec_mcp_server/questions/`
* **Rename**: `docs/phases/phase-02-Qusetions-Matrix-Arch.md` $\rightarrow$ `docs/phases/phase-02-questions-matrix-arch.md`
* **Modify**: `.gitignore` (add rules to ignore `output/*` while preserving `!output/output_generation_prompt.md`)
* **Modify**: `README.md` and `mcp-server/README.md` (add CI badge, update interview tool descriptions, align package name)
* **Modify**: `mcp-server/tests/test_questions.py` and `test_server.py` (verify package-relative question bank loading)

---

## 5. Implementation Stages

### Stage 1 — Licensing, File Hygiene & Packaging Metadata

1. Create `LICENSE` at the root directory with MIT terms and copyright holder.
2. Update `mcp-server/pyproject.toml` to include license metadata, authors, package-data directives, and `[project.optional-dependencies]` dev table.
3. Execute `git mv docs/phases/phase-02-Qusetions-Matrix-Arch.md docs/phases/phase-02-questions-matrix-arch.md` and update referring phase documents (`phase-09.2`, `phase-09.4`, `MySpec Phased Plan.md`).
4. Update `.gitignore` with exact lines:
   ```gitignore
   # Generated runtime output (keep template prompt tracked)
   output/*
   !output/output_generation_prompt.md
   ```

#### Stage 1 Acceptance Criteria
* `LICENSE` exists and matches standard MIT terms.
* `pyproject.toml` contains valid PEP 621 metadata with `[project.optional-dependencies] dev`.
* `git grep -i "qusetions"` returns zero unintended hits across codebase and documentation.
* `output/` runtime test/profile files are ignored by git; `output/output_generation_prompt.md` remains tracked.

### Stage 2 — Asset Relocation & `importlib.resources` Resolution

1. Relocate or mirror `questions/` into `mcp-server/src/myspec_mcp_server/questions/`.
2. Refactor `get_questions_root()` in `questions.py` to use `importlib.resources.files("myspec_mcp_server").joinpath("questions")`.
3. Ensure directory and file existence checks seamlessly support Traversable path objects returned by `importlib.resources`.
4. Verify that `MYSPEC_QUESTIONS_PATH` override continues to take precedence when set.
5. Update unit tests in `test_questions.py` to test both standard package-resource loading and custom environment override paths.

#### Stage 2 Acceptance Criteria
* The server and question engine run without requiring `questions/` to exist at the git repository root.
* All 50 canonical questions across EN and AR-MSA load correctly via `importlib.resources`.
* `MYSPEC_QUESTIONS_PATH` override continues to operate reliably.

### Stage 3 — Continuous Integration & Smoke Test Verification

1. Create `.github/workflows/ci.yml` defining the matrix test and wheel smoke-test jobs.
2. Add a local verification script or test step validating non-editable wheel installation:
   ```bash
   pip install build
   python -m build mcp-server
   pip install mcp-server/dist/*.whl
   python -c "from myspec_mcp_server.questions import load_all_questions; assert len(load_all_questions('en')) == 50"
   ```
3. Add the GitHub Actions workflow status badge to `README.md`.
4. Run full pytest suite across installed packages to verify zero regressions.

#### Stage 3 Acceptance Criteria
* GitHub Actions workflow syntax validates successfully.
* Test suite passes completely on Python 3.10, 3.11, and 3.12.
* Wheel distribution builds cleanly and installs in an isolated virtual environment without errors.
* Question loading functions flawlessly from the installed wheel in a different working directory.
