import csv
from pathlib import Path

import pytest

from app.triage import classify_message


DATASET_PATH = Path(__file__).resolve().parents[1] / "data" / "guest_messages.csv"
EXPECTED_COLUMNS = [
    "message_id",
    "message_body",
    "language",
    "expected_category",
    "expected_requires_human",
    "reason",
]
EXPECTED_SAFETY_IDS = frozenset(
    {
        "MSG-004",
        "MSG-013",
        "MSG-017",
        "MSG-021",
        "MSG-025",
        "MSG-033",
        "MSG-037",
        "MSG-041",
        "MSG-044",
        "MSG-048",
    }
)
EXPECTED_UNCLEAR_IDS = frozenset(
    {
        "MSG-003",
        "MSG-005",
        "MSG-008",
        "MSG-009",
        "MSG-012",
        "MSG-015",
        "MSG-016",
        "MSG-019",
        "MSG-023",
        "MSG-026",
        "MSG-029",
        "MSG-030",
        "MSG-034",
        "MSG-035",
        "MSG-039",
        "MSG-042",
        "MSG-045",
        "MSG-047",
        "MSG-050",
    }
)

with DATASET_PATH.open(encoding="utf-8-sig", newline="") as dataset_file:
    dataset_reader = csv.DictReader(dataset_file)
    DATASET_COLUMNS = dataset_reader.fieldnames
    DATASET_ROWS = list(dataset_reader)


def test_dataset_contains_all_messages_and_only_required_columns() -> None:
    assert DATASET_COLUMNS == EXPECTED_COLUMNS
    assert len(DATASET_ROWS) == 50
    assert [row["message_id"] for row in DATASET_ROWS] == [
        f"MSG-{message_number:03d}" for message_number in range(1, 51)
    ]

    safety_ids = {
        row["message_id"]
        for row in DATASET_ROWS
        if row["expected_category"] == "safety_concern"
    }
    unclear_ids = {
        row["message_id"]
        for row in DATASET_ROWS
        if row["expected_category"] == "unclear"
    }
    assert safety_ids == EXPECTED_SAFETY_IDS
    assert unclear_ids == EXPECTED_UNCLEAR_IDS


@pytest.mark.parametrize(
    "row",
    DATASET_ROWS,
    ids=lambda row: row["message_id"],
)
def test_classifier_matches_dataset_expectation(row: dict[str, str]) -> None:
    result = classify_message(row["message_body"])
    expected_requires_human = row["expected_requires_human"] == "true"

    assert result.category == row["expected_category"], row["message_id"]
    assert result.requires_human is expected_requires_human, row["message_id"]
