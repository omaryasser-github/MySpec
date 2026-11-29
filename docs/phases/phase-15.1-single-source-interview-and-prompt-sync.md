# Phase 15.1: Single Source of Truth & Prompt Generation Synchronization

> **Architectural Foundation & Source of Truth:**  
> This phase resolves the dual-interview-engine architectural drift by establishing the canonical Question Bank as the immutable, authoritative single source of truth for all MySpec interview content. It builds directly upon the packaging and CI infrastructure established in [Phase 15](phase-15-repository-hygiene-packaging-and-ci.md) and question engine contracts from [Phase 12](phase-12-question-bank-loading-and-cache-reliability.md), implementing Step 5 of [`docs/doc/MySpec Phased Plan.md`](../doc/MySpec%20Phased%20Plan.md).

---

## 1. Objective

Eliminate drift between MySpec's interview delivery mechanisms:
1. **The Code-Driven Engine:** MCP server tools (`start_interview`, `advance_interview`, `finalize_interview`) which parse structured question files dynamically from the package.
2. **The Standalone Web LLM Prompt (`prompts/master-interview-standalone.md`):** Monolithic system prompt copied into web AI interfaces (ChatGPT, Claude Web, Gemini Web) that embeds the full 50-question bank.

**Prompt Categorization (Generated vs. Hand-Written):**
* **GENERATED:** `prompts/master-interview-standalone.md` is compiled deterministically by `scripts/build_prompts.py` using Python standard library string templates. It embeds the canonical Question Bank (Q01–Q50) for both English and Modern Standard Arabic. It must never be manually edited.
* **HAND-WRITTEN:** `prompts/master-interview.md` (the MCP-assisted system prompt directing the AI to call `start_interview` / `advance_interview` / `finalize_interview`), `prompts/project_onboarding.md`, and `prompts/profile_update.md` remain authoritative hand-written prompt templates.

This phase:
* Designates the canonical question bank (`questions/EN/` and `questions/AR-MSA/`) as the authoritative single source of truth.
* Implements a deterministic prompt generator (`scripts/build_prompts.py`) using Python standard library string templates (no Jinja2 or external dependencies) that compiles `prompts/master-interview-standalone.md` directly from the question bank.
* Implements automated drift-detection tests within the Phase 15 CI pipeline to ensure any manual edits or uncompiled question bank updates fail CI immediately.

---

## 2. Dependencies

* Complete [Phase 15](phase-15-repository-hygiene-packaging-and-ci.md) first: Phase 15 establishes package data resolution (`importlib.resources`) and the GitHub Actions CI pipeline required to run drift verification.
* Build upon [Phase 12](phase-12-question-bank-loading-and-cache-reliability.md), which guarantees schema validation, question pair ordering (Q01–Q50), and bilingual parity between EN and AR-MSA banks.
* Preserves canonical profile output contracts established in [Phase 13](phase-13-profile-validation-and-contracts.md) and [Phase 14](phase-14-profile-discovery-precedence-and-persistence-consistency.md).

---

## 3. Core Architectural Specifications

### 3.1 The Question Bank as Single Source of Truth

No question text, category title, or question prompt shall be authored directly in markdown prompt files.
* Every question prompt, translation, category definition, and module mapping lives exclusively in the canonical question bank files:
  - English: `mcp-server/src/myspec_mcp_server/questions/EN/*.md`
  - Arabic: `mcp-server/src/myspec_mcp_server/questions/AR-MSA/*_MSA.md`
* The question bank files are parsed, validated against the Phase 12 Pydantic schema, and used to feed both the runtime Python MCP tools and the generated static prompts.

### 3.2 Deterministic Prompt Compilation Pipeline (`scripts/build_prompts.py`)

Create a standalone compilation utility `scripts/build_prompts.py` using Python's standard library:
1. **Zero External Dependencies:** Use Python standard string templates (`string.Template` or modular string formatting functions) rather than Jinja2 or external libraries, keeping build tooling lightweight and zero-dependency.
2. **Embedded Question Bank Injection:**
   - Inject the complete validated 50 questions across 7 categories into the `<QUESTIONS_BANK>` block of `prompts/master-interview-standalone.md` for both English and Modern Standard Arabic.
   - Format each question cleanly with its ID, category name, title, and prompt text.
3. **Deterministic Output:** Ensure prompt generation is idempotent and platform-independent:
   - Normalize all line endings to standard LF (`\n`).
   - Emit UTF-8 encoded text preserving Arabic diacritics and formatting without BOM.
   - Ensure identical byte-for-byte output regardless of host operating system (Windows vs Linux).

### 3.3 Automated CI Drift Enforcement (`test_prompt_sync.py`)

Add a dedicated test module `mcp-server/tests/test_prompt_sync.py`:
1. The test executes the generator in-memory using the active question bank.
2. It compares the generator's output against the committed file `prompts/master-interview-standalone.md`.
3. If any divergence is detected (e.g. a question was updated in the bank but prompts were not rebuilt, or a developer edited the prompt file manually), the test fails with a clear diagnostic message:
   ```text
   AssertionError: Prompt file 'prompts/master-interview-standalone.md' is out of sync with canonical Question Bank!
   Run: python scripts/build_prompts.py to update generated prompts.
   ```
4. This test runs automatically in GitHub Actions on every pull request and push to `main`.

### 3.4 Prompt Scope & Boundaries

Audit the existing prompt assets:
1. Keep `prompts/master-interview.md` as the focused, hand-written prompt directing the AI to use MCP tools (`start_interview`, `advance_interview`, `finalize_interview`) without embedded questions.
2. Maintain `prompts/master-interview-standalone.md` strictly as the generated target.
3. Ensure consistent tool references and canonical JSON output requirements across all prompt distributions.

---

## 4. Scope & Target Files

* **Create**: `scripts/build_prompts.py` (deterministic prompt compiler using standard library string formatting)
* **Create**: `mcp-server/tests/test_prompt_sync.py` (automated CI drift detection test)
* **Modify**: `prompts/master-interview-standalone.md` (re-generated from canonical question bank)
* **Modify**: `docs/how-it-works.md` and `README.md` (clarify distinction between standalone generated web prompt and hand-written MCP interview tools)

---

## 5. Implementation Stages

### Stage 1 — Audit Prompt Structure & Build Compiler

1. Audit existing text in `prompts/master-interview-standalone.md` against question bank contents in `questions/EN/` and `questions/AR-MSA/`.
2. Implement `scripts/build_prompts.py` using Python standard library string formatting, calling `myspec_mcp_server.questions.load_all_questions()` to extract canonical question records.
3. Render the 50 questions across 7 categories into the `<QUESTIONS_BANK>` section of `prompts/master-interview-standalone.md`.
4. Keep `prompts/master-interview.md` hand-written as the authoritative prompt for MCP hosts.

#### Stage 1 Acceptance Criteria
* `python scripts/build_prompts.py` executes cleanly without errors.
* The generated output contains all 50 questions accurately mapped to their canonical IDs and categories.
* Generated markdown matches standard UTF-8 formatting with consistent line endings.

### Stage 2 — Implement CI Drift Detection Test

1. Create `mcp-server/tests/test_prompt_sync.py`.
2. Implement assertions comparing the committed prompt files with the runtime output of the prompt builder.
3. Verify that modifying a question file in the question bank without running the builder causes `test_prompt_sync.py` to fail.
4. Verify that running `python scripts/build_prompts.py` restores test passing status.

#### Stage 2 Acceptance Criteria
* `pytest mcp-server/tests/test_prompt_sync.py` passes cleanly when prompt files match the question bank.
* The test detects intentional differences and provides actionable failure instructions.
* The drift test executes as part of the standard `pytest` suite in GitHub Actions CI.

### Stage 3 — Reconcile Documentation & Clean Duplicates

1. Re-generate all target prompt files and commit them alongside the generator script.
2. Remove any obsolete, unreferenced prompt drafts.
3. Update `README.md` and `docs/how-it-works.md` to reference the generator and explain how prompt files are kept synchronized.
4. Verify the complete end-to-end test suite passes in both local and CI environments.

#### Stage 3 Acceptance Criteria
* Full test suite (`pytest`) passes with 100% success rate.
* No duplicated or divergent question definitions exist outside the canonical question bank.
* The repository is fully prepared for future remote/online MCP extensions (Phase 16).
