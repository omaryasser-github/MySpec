# Phase 15.3: Question Bank Prompt Generation and Drift Guard

## 1. Objective

Make the packaged bilingual question bank the only authored source for interview question content. Generate the standalone interview prompt from that bank, keep the MCP-assisted prompt focused on its tool-driven flow, and make prompt drift actionable and independent of Windows versus Unix line endings.

This phase refines [Phase 15.1](phase-15.1-single-source-interview-and-prompt-sync.md). It preserves the local-only stdio MCP architecture and does not change the interview's question wording or profile contract.

## 2. Source Audit and Decisions

The current assets have three relevant properties:

1. `mcp-server/src/myspec_mcp_server/questions/EN/*.md` and `questions/AR-MSA/*.md` contain the bilingual question IDs, titles, question text, and context/guidance bullets. These files are already parsed as runtime data by the MCP server.
2. `prompts/master-interview-standalone.md` contains its own full English and Arabic copy of all 50 questions, along with rubric prose. This is a second authored question source and can drift from the runtime bank.
3. `prompts/master-interview.md` contains no full question copy. It describes the MCP-assisted interview, but its edge-case note incorrectly says the question bank is embedded directly in that prompt. It should remain hand-written and direct the model to use the MCP tools, which return the current questions.

Decisions:

* The bilingual Markdown files under `mcp-server/src/myspec_mcp_server/questions/` remain the source of truth and remain data files. Do not copy question or rubric prose into Python source code.
* Treat existing `Context & Guidance` bullets as the bank's canonical per-question guidance. The standalone prompt generator will render this data for both languages; it will not retain a separate hand-authored rubric list.
* Keep `prompts/master-interview.md` hand-written because it does not contain the question bank. Correct the stale embedded-bank claim and keep its interview content tool-driven.
* Generate only `prompts/master-interview-standalone.md`. Every generated prompt must start with the exact header: `Generated from the question bank. Do not edit by hand.`
* Keep prompt prose and layout in a readable Markdown template file. Use Python standard-library string templating or straightforward placeholder replacement; do not add Jinja2 or another template dependency.

## 3. Scope and Files

### 3.1 Preserve Guidance as Structured Question Data

Extend the existing question parser and its question record/model as needed to retain the `Context & Guidance` bullets currently present in each language's Markdown bank. Keep category ordering, question IDs, titles, prompts, and guidance sourced from those files. Do not hard-code any question content, category content, or guidance text in the generator.

The parser should continue to validate the complete canonical Q01–Q50 bank and English/Arabic parity. Malformed or incomplete guidance blocks should fail clearly if guidance is part of the generated prompt contract.

### 3.2 Generate the Standalone Prompt

Add:

* `prompts/templates/master-interview-standalone.md.tmpl` — readable prompt instructions and layout with one explicit question-bank insertion marker. It must not contain a copied question list.
* `scripts/build_prompts.py` — a deterministic Python command that loads the validated bank, renders each language's question text and guidance in canonical order, inserts it into the template, prepends the required generated-file header, and writes UTF-8 with LF newlines. Resolve the repository, template, and question-bank paths from the script location so the command does not depend on the caller's working directory.

The generated block should include the category names, Q01–Q50 IDs, titles, English prompts and guidance, and Arabic prompts and guidance. Use explicit language labels so the standalone model can present the correct text. Remove the former standalone-only rubric prose; question guidance now comes from the canonical bank.

The command to regenerate the committed output must be:

```powershell
python scripts/build_prompts.py
```

Run this command from the repository root in the project's installed development environment (the question-bank loader's declared runtime dependencies must be available). The generator should overwrite the committed standalone prompt deterministically and should not require Jinja2 or any additional template dependency.

### 3.3 Keep the MCP Prompt Tool-Driven

Update `prompts/master-interview.md` to remove the statement that the question bank is embedded directly in it. State that the MCP server supplies each pair from its validated question bank through `start_interview` and `advance_interview`. Keep the prompt's orchestration rules, examples, and non-question prose hand-written. Do not generate this prompt because it contains no duplicate question text to synchronize.

### 3.4 Enforce Drift and Newline Behavior

Add `mcp-server/tests/test_prompt_sync.py` and keep it in the existing pytest suite used by CI. The drift check must:

* Build the expected standalone prompt in memory from the same renderer used by the generator.
* Read the committed prompt using UTF-8 text mode with universal newline handling, then normalize line endings to LF before comparing.
* Ensure the generator writes LF (`\n`) on disk, including on Windows.
* Fail if the output differs and include the exact regeneration instruction in the assertion message:

  ```text
  Regenerate it with: python scripts/build_prompts.py
  ```

* Include a regression check proving that equivalent CRLF input is normalized and does not create a false drift failure.
* Check that the generated bank contains exactly Q01–Q50 in order, both language versions for every ID, and the corresponding canonical title, prompt, and guidance text.

The test module may use small synthetic input fixtures for parser and newline edge cases, but question data itself must remain in Markdown data files, not prose literals in Python test or generator code.

## 4. Implementation Order and Commit Boundaries

Keep each implementation step in a separate commit so a failure can be isolated and reverted independently:

1. **Question data model and parser:** retain and validate bilingual context/guidance from the Markdown bank; add focused parser coverage.
2. **Template and generator:** add the Markdown template and standard-library builder, render the standalone prompt, and add the exact generated header.
3. **MCP prompt alignment:** correct the stale embedded-bank statement in `master-interview.md` and clarify that questions come from MCP tools.
4. **Drift and newline tests:** add the sync test, actionable command output, universal-newline comparison, and LF-on-write regression checks.
5. **Documentation and CI integration:** document the generator command and generated-file ownership in the relevant guides; confirm the existing CI test discovery runs the new test without adding a template-engine dependency.

The phase document itself is committed before these implementation steps. Push each commit after review, and do not combine multiple implementation steps into one commit.

## 5. Out of Scope

* Changing any of the 50 question texts, translations, IDs, or category assignments.
* Changing interview progression, answer validation, profile assembly, or persistence behavior.
* Generating `prompts/master-interview.md`, `prompts/project_onboarding.md`, or `prompts/profile_update.md`.
* Adding Jinja2, another template package, or a network build dependency.
* Introducing a second JSON/YAML/Python copy of the question bank.

## 6. Acceptance Criteria

1. The question-bank Markdown remains the only authored source of question IDs, titles, bilingual question text, and generated guidance; no question prose is embedded in Python generator code or duplicated in the template.
2. The parser exposes the canonical guidance for both languages, and existing bank validation still requires the complete ordered Q01–Q50 set with language parity.
3. `python scripts/build_prompts.py` works from the repository root using the standard library for templating and writes `prompts/master-interview-standalone.md` deterministically as UTF-8 with LF line endings.
4. The generated standalone file begins with exactly `Generated from the question bank. Do not edit by hand.` and contains both language variants and canonical guidance for all 50 questions.
5. The standalone output contains no separately authored question rubric list that can diverge from bank guidance.
6. `prompts/master-interview.md` contains no full duplicated question list and no claim that the bank is embedded directly in that prompt; it directs the model to retrieve questions through MCP tools.
7. The drift test fails on changed generated content and prints `Regenerate it with: python scripts/build_prompts.py` in the failure message.
8. The test reads with universal newline handling, compares normalized LF content, proves CRLF-only differences do not fail, and verifies LF output from the generator.
9. The new test is discovered by the existing CI pytest command, and no Jinja2 dependency is introduced.
10. The generated prompt and the MCP-assisted prompt agree on the question-bank ownership and tool-driven versus standalone workflows.
