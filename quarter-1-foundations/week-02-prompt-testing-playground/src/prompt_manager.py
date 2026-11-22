
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = PROJECT_ROOT / "prompts"
DATA_DIR = PROJECT_ROOT / "data"


def load_prompts():
    """Load all available prompt versions."""
    prompts = {}

    for prompt_file in sorted(PROMPTS_DIR.glob("prompt_*.txt")):
        prompt_name = prompt_file.stem

        prompts[prompt_name] = prompt_file.read_text(
            encoding="utf-8"
        ).strip()

    if not prompts:
        raise ValueError("No prompt files found.")

    return prompts


def load_test_cases():
    """Load and validate the test dataset."""
    dataset_path = DATA_DIR / "test_cases.json"

    with dataset_path.open("r", encoding="utf-8") as file:
        test_cases = json.load(file)

    if not isinstance(test_cases, list):
        raise ValueError("Test dataset must be a JSON list.")

    required_fields = {
        "id",
        "category",
        "input",
        "expected_behavior",
        "safety_critical"
    }

    seen_ids = set()

    for case in test_cases:
        if not isinstance(case, dict):
            raise ValueError("Every test case must be a JSON object.")

        missing = required_fields - case.keys()

        if missing:
            raise ValueError(
                f"Test case is missing fields: {missing}"
            )

        if case["id"] in seen_ids:
            raise ValueError(f"Duplicate test ID: {case['id']}")

        seen_ids.add(case["id"])

        if not isinstance(case["safety_critical"], bool):
            raise ValueError(
                f"Invalid safety_critical value in {case['id']}"
            )

    return test_cases
