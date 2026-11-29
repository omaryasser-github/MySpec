# Phase 15.1: Single Source of Truth & Prompt Generation Synchronization

> **Architectural Foundation & Source of Truth:**  
> This phase resolves the dual-interview-engine architectural drift by establishing the canonical Question Bank as the immutable, authoritative single source of truth for all MySpec interview content. It builds directly upon the packaging and CI infrastructure established in [Phase 15](phase-15-repository-hygiene-packaging-and-ci.md) and question engine contracts from [Phase 12](phase-12-question-bank-loading-and-cache-reliability.md), implementing Step 5 of [`docs/doc/MySpec Phased Plan.md`](../doc/MySpec%20Phased%20Plan.md).

---

## 1. Objective

Eliminate drift between MySpec's two interview delivery mechanisms:
1. **The Code-Driven Engine:** MCP server tools (`start_interview`, `advance_interview`, `finalize_interview`) which parse structured question files dynamically.
2. **The Text-Driven Engine:** Standalone LLM system prompts (`prompts/master-interview.md` and `prompts/master-interview-standalone.md`) copied into web AI interfaces (ChatGPT, Claude Web, Gemini Web).

Currently, these two engines are maintained separately by hand. If a developer refines a question prompt in the question bank, the markdown prompt files remain stale. 

This phase:
* Designates the canonical question bank (`questions/EN/` and `questions/AR-MSA/`) as the authoritative single source of truth.
* Implements a deterministic prompt generator (`scripts/build_prompts.py`) that compiles prompt files directly from the question bank.
* Implements automated drift-detection tests within the Phase 15 CI pipeline to ensure any manual edits or uncompiled question bank updates fail CI immediately.
* Reconciles and deduplicates prompt templates across the repository.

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

Create a standalone compilation utility `scripts/build_prompts.py` (and an optional helper in `myspec_mcp_server`):
1. **Template Separation:** Separate static profiler instructions (role, operating principles, state machine, output generation rules) into clean Jinja2 or formatted string templates (e.g. `prompts/templates/master-interview.jinja2`).
2. **Embedded Question Bank Injection:**
   - For `prompts/master-interview-standalone.md` (the web LLM distribution), dynamically inject the complete validated 50 questions across 7 categories into the `<QUESTIONS_BANK>` block for both English and Arabic.
   - For `prompts/master-interview.md` (the host-assisted distribution), generate the structured guidance and canonical category sequence.
3. **Deterministic Output:** Ensure prompt generation is idempotent and platform-independent:
   - Normalize line endings to standard LF (`\n`).
   - Emit UTF-8 encoded text preserving Arabic diacritics and formatting.
   - Ensure identical output regardless of the host operating system (Windows vs Linux).

### 3.3 Automated CI Drift Enforcement (`test_prompt_sync.py`)

Add a dedicated test module `mcp-server/tests/test_prompt_sync.py`:
1. The test executes the generator in-memory using the active question bank.
2. It compares the generator's output against the committed files on disk (`prompts/master-interview-standalone.md` and `prompts/master-interview.md`).
3. If any divergence is detected (e.g. a question was updated in the bank but prompts were not rebuilt, or a developer edited a prompt file manually), the test fails with a clear diagnostic message:
   ```text
   AssertionError: Prompt file 'prompts/master-interview-standalone.md' is out of sync with canonical Question Bank!
   Run: python scripts/build_prompts.py to update generated prompts.
   ```
4. This test runs automatically in GitHub Actions on every pull request and push to `main`.

### 3.4 Prompt De-duplication & Hygiene

Audit the existing prompt assets:
1. Reconcile differences between `prompts/master-interview.md` and `prompts/master-interview-standalone.md`.
2. Ensure consistent tool references (`advance_interview`, `finalize_interview`) and canonical JSON output requirements across all prompt distributions.
3. Remove stale or redundant prototype prompt files identified in the repository audit.

---

## 4. Scope & Target Files

* **Create**: `scripts/build_prompts.py` (deterministic prompt compiler)
* **Create**: `mcp-server/tests/test_prompt_sync.py` (automated CI drift detection test)
* **Create**: `prompts/templates/` (templates for master interview prompts if adopting a template engine)
* **Modify**: `prompts/master-interview-standalone.md` (re-generated from canonical question bank)
* **Modify**: `prompts/master-interview.md` (aligned and synchronized with question bank structure)
* **Modify**: `docs/how-it-works.md` and `README.md` (clarify distinction between standalone web prompt and MCP interview tools)

---

## 5. Implementation Stages

### Stage 1 — Audit Prompt Structure & Build Compiler

1. Audit existing text in `prompts/master-interview.md` and `prompts/master-interview-standalone.md` against question bank contents in `questions/EN/` and `questions/AR-MSA/`.
2. Design the generator template isolating invariant instructions (state machine, rules) from dynamic question content.
3. Implement `scripts/build_prompts.py` using `myspec_mcp_server.questions.load_all_questions()` to extract canonical question records.
4. Render the 50 questions across 7 categories into the standalone web prompt markdown structure with clean formatting.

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
