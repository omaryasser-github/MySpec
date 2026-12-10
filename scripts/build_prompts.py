"""Build the standalone MySpec interview prompt from its question bank."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from string import Template


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_SOURCE = REPOSITORY_ROOT / "mcp-server" / "src"
QUESTIONS_ROOT = PACKAGE_SOURCE / "myspec_mcp_server" / "questions"
TEMPLATE_PATH = REPOSITORY_ROOT / "prompts" / "templates" / "master-interview-standalone.md.tmpl"
OUTPUT_PATH = REPOSITORY_ROOT / "prompts" / "master-interview-standalone.md"
GENERATED_HEADER = "Generated from the question bank. Do not edit by hand."

if str(PACKAGE_SOURCE) not in sys.path:
    sys.path.insert(0, str(PACKAGE_SOURCE))

from myspec_mcp_server.questions import (  # noqa: E402
    CANONICAL_QUESTION_IDS,
    CATEGORIES_METADATA,
    clear_question_cache,
    load_all_questions,
)


def normalize_newlines(text: str) -> str:
    """Return text with every supported newline form represented as LF."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def load_bilingual_question_banks() -> tuple[dict, dict]:
    """Load the checked-out package's validated English and Arabic banks."""
    previous_override = os.environ.get("MYSPEC_QUESTIONS_PATH")
    os.environ["MYSPEC_QUESTIONS_PATH"] = str(QUESTIONS_ROOT)
    clear_question_cache()
    try:
        return load_all_questions("en"), load_all_questions("ar")
    finally:
        if previous_override is None:
            os.environ.pop("MYSPEC_QUESTIONS_PATH", None)
        else:
            os.environ["MYSPEC_QUESTIONS_PATH"] = previous_override
        clear_question_cache()


def render_question_bank(english: dict, arabic: dict) -> str:
    """Render bilingual question records without embedding question prose here."""
    expected_ids = list(CANONICAL_QUESTION_IDS)
    if list(english) != expected_ids or list(arabic) != expected_ids:
        raise ValueError("Both language banks must contain Q01-Q50 in canonical order.")

    lines: list[str] = []
    for category_id, category in sorted(CATEGORIES_METADATA.items()):
        start, end = category["id_range"]
        range_label = f"Q{start:02d}–Q{end:02d}"
        lines.extend(
            [
                f"### Category {category_id}: {category['name_en']} / {category['name_ar']} ({range_label})",
                "",
            ]
        )
        for number in range(start, end + 1):
            question_id = f"Q{number:02d}"
            en = english[question_id]
            ar = arabic[question_id]
            lines.extend(
                [
                    f"#### {question_id}: {en['title']} / {ar['title']}",
                    f"- **EN question:** {en['prompt']}",
                    "- **EN context & guidance:**",
                ]
            )
            lines.extend(f"  - {item}" for item in en["guidance"])
            lines.extend(
                [
                    f"- **AR السؤال:** {ar['prompt']}",
                    "- **AR السياق والإرشاد:**",
                ]
            )
            lines.extend(f"  - {item}" for item in ar["guidance"])
            lines.append("")

    return "\n".join(lines).rstrip()


def render_prompt(template_text: str | None = None) -> str:
    """Render the standalone prompt in memory using the canonical question bank."""
    if template_text is None:
        with TEMPLATE_PATH.open("r", encoding="utf-8", newline=None) as template_file:
            template_text = template_file.read()

    english, arabic = load_bilingual_question_banks()
    question_bank = render_question_bank(english, arabic)
    body = Template(normalize_newlines(template_text)).substitute(
        QUESTIONS_BANK=question_bank
    )
    rendered = f"{GENERATED_HEADER}\n\n{body.lstrip()}"
    return normalize_newlines(rendered).rstrip("\n") + "\n"


def write_generated_prompt() -> Path:
    """Write the generated standalone prompt as UTF-8 with LF newlines."""
    content = render_prompt()
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(content)
    return OUTPUT_PATH


def main() -> None:
    output_path = write_generated_prompt()
    print(f"Generated {output_path.relative_to(REPOSITORY_ROOT)}")


if __name__ == "__main__":
    main()
