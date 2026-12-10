from __future__ import annotations

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
BUILDER_PATH = REPOSITORY_ROOT / "scripts" / "build_prompts.py"
PROMPT_PATH = REPOSITORY_ROOT / "prompts" / "master-interview-standalone.md"
REGENERATION_COMMAND = "Regenerate it with: python scripts/build_prompts.py"

SPEC = importlib.util.spec_from_file_location("myspec_build_prompts", BUILDER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Could not load prompt generator from {BUILDER_PATH}")
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


def _read_universal_newlines(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline=None) as prompt_file:
        return prompt_file.read()


def _assert_prompt_in_sync(actual: str, expected: str) -> None:
    actual_normalized = BUILDER.normalize_newlines(actual)
    expected_normalized = BUILDER.normalize_newlines(expected)
    if actual_normalized != expected_normalized:
        raise AssertionError(
            "Standalone interview prompt is out of sync with the canonical question bank.\n"
            f"{REGENERATION_COMMAND}"
        )


class PromptSyncTests(unittest.TestCase):
    def test_committed_standalone_prompt_matches_question_bank(self) -> None:
        expected = BUILDER.render_prompt()
        actual = _read_universal_newlines(PROMPT_PATH)
        _assert_prompt_in_sync(actual, expected)

    def test_drift_failure_prints_regeneration_command(self) -> None:
        with self.assertRaisesRegex(AssertionError, re.escape(REGENERATION_COMMAND)):
            _assert_prompt_in_sync("manually edited", "generated")

    def test_crlf_only_difference_does_not_create_prompt_drift(self) -> None:
        expected = BUILDER.render_prompt()
        with tempfile.TemporaryDirectory() as temp_dir:
            simulated_windows_file = Path(temp_dir) / "prompt.md"
            simulated_windows_file.write_bytes(expected.replace("\n", "\r\n").encode("utf-8"))
            actual = _read_universal_newlines(simulated_windows_file)

        _assert_prompt_in_sync(actual, expected)

    def test_generator_writes_utf8_with_lf_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "generated.md"
            with patch.object(BUILDER, "OUTPUT_PATH", output_path):
                BUILDER.write_generated_prompt()

            raw = output_path.read_bytes()

        self.assertNotIn(b"\r", raw)
        self.assertTrue(raw.endswith(b"\n"))
        self.assertTrue(raw.decode("utf-8").startswith(BUILDER.GENERATED_HEADER + "\n\n"))

    def test_every_question_is_rendered_with_both_language_records(self) -> None:
        english, arabic = BUILDER.load_bilingual_question_banks()
        rendered = _read_universal_newlines(PROMPT_PATH)
        bank_match = re.search(r"(?s)^<QUESTIONS_BANK>\n(.*?)^</QUESTIONS_BANK>$", rendered, re.MULTILINE)
        self.assertIsNotNone(bank_match, "Generated question-bank section is missing.")
        assert bank_match is not None
        bank_text = bank_match.group(1)
        rendered_ids = re.findall(r"(?m)^#### (Q\d{2}):", bank_text)

        self.assertEqual(rendered_ids, list(BUILDER.CANONICAL_QUESTION_IDS))
        for question_id in BUILDER.CANONICAL_QUESTION_IDS:
            with self.subTest(question_id=question_id):
                self.assertIn(english[question_id]["title"], bank_text)
                self.assertIn(english[question_id]["prompt"], bank_text)
                self.assertIn(arabic[question_id]["title"], bank_text)
                self.assertIn(arabic[question_id]["prompt"], bank_text)
                for guidance in english[question_id]["guidance"]:
                    self.assertIn(guidance, bank_text)
                for guidance in arabic[question_id]["guidance"]:
                    self.assertIn(guidance, bank_text)


if __name__ == "__main__":
    unittest.main()
