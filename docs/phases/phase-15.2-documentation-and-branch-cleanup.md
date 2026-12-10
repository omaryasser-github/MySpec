# Phase 15.2: Documentation and Branch Cleanup

## 1. Objective

Make MySpec's documentation and repository presentation match the current MCP-first product, correct the recurring question-bank spelling error, and remove the completed `refactore-v1` branch from local and remote repository views when its history is confirmed safe to retire.

This is a small repository-maintenance phase. It does not change server behavior, interview contracts, or profile formats.

## 2. Why This Cleanup Matters

* **Correct spelling improves trust and navigation.** The misspelling `Qusetions` in documentation titles or references makes the project look unfinished and can leave inconsistent names in links and search results. Correcting every documentation occurrence gives readers one predictable spelling: `Questions`.
* **The README should lead with the product's current primary path.** The local MCP server now provides the interactive interview and profile integration. A README that leads with the older manual-prompt workflow makes setup harder to discover and understates the implemented product. Manual prompts remain useful as an alternate path and should be presented accordingly.
* **Retiring a completed branch reduces repository clutter.** Keeping an obsolete refactor branch advertised locally and remotely can confuse contributors about which line of development is active. Confirm its changes are represented in the maintained history before deleting either ref.

## 3. Scope

### 3.1 Documentation Spelling

Search documentation files for the exact typo `Qusetions`, correct it to `Questions`, and update any affected filenames or links consistently. Review the resulting references so links still point to the canonical question-bank and phase documentation.

### 3.2 MCP-First README

Rewrite the root `README.md` to make the local MCP server the main user path:

* Lead with what the MCP server does and the supported local, stdio-only architecture.
* Put installation, host configuration, interview workflow, and profile location ahead of manual prompt instructions.
* Describe the server tools and core profile behavior accurately, using `mcp-server/README.md` as the detailed setup reference.
* Retain the standalone/manual prompt workflow as a clearly secondary alternative.
* Remove or revise statements that conflict with canonical JSON profile handling or the current MCP interview implementation.

### 3.3 Retire `refactore-v1`

Inspect local and remote refs, compare the branch's unique commits with the maintained branch, and confirm whether its work is merged or otherwise preserved. If its history is safely represented, delete the local `refactore-v1` branch and the matching remote branch. If not, document the unresolved commits and stop before deleting either ref.

## 4. Implementation Order

1. Inventory all documentation occurrences of `Qusetions` and inspect related links and filenames.
2. Correct the spelling and update references together.
3. Rework the root README around the MCP server and retain manual prompts as the alternate workflow.
4. Verify local and remote branch provenance and reachability before retiring `refactore-v1`.
5. Review the final documentation diff and links, then report any branch deletion that could not be performed safely.

## 5. Out of Scope

* Changes to MCP server code, profile validation, question content, or persistence behavior.
* Removal of the standalone/manual prompt workflow.
* Deleting any branch whose unique commits are not confirmed to be preserved.
