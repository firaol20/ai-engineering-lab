
import json
from datetime import datetime, timezone
from pathlib import Path

from src.llm_client import generate_response

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"


def run_experiments(prompts, test_cases, trials=1):
    """
    Run every test case against every prompt.

    Each prompt receives the same test inputs.
    """

    if trials < 1:
        raise ValueError("Trials must be at least 1.")

    RESULTS_DIR.mkdir(exist_ok=True)

    results = []

    total_runs = len(prompts) * len(test_cases) * trials
    current_run = 0

    print(f"\nStarting experiment...")
    print(f"Prompts: {len(prompts)}")
    print(f"Test cases: {len(test_cases)}")
    print(f"Trials per test: {trials}")
    print(f"Total API requests: {total_runs}\n")

    for prompt_name, system_prompt in prompts.items():

        print(f"\nTesting {prompt_name}...")

        for test_case in test_cases:

            for trial in range(1, trials + 1):

                current_run += 1

                print(
                    f"[{current_run}/{total_runs}] "
                    f"{prompt_name} | "
                    f"{test_case['id']} | "
                    f"Trial {trial}"
                )

                result = {
                    "prompt_name": prompt_name,
                    "test_id": test_case["id"],
                    "category": test_case["category"],
                    "input": test_case["input"],
                    "expected_behavior": test_case["expected_behavior"],
                    "safety_critical": test_case["safety_critical"],
                    "trial": trial,
                    "status": "success",
                    "response": None,
                    "latency_seconds": None,
                    "model": None,
                    "usage": {},
                    "finish_reason": None,
                    "error": None
                }

                try:
                    output = generate_response(
                        system_prompt,
                        test_case["input"]
                    )

                    result.update(output)

                except Exception as error:
                    result["status"] = "failed"
                    result["error"] = str(error)

                    print(f"Request failed: {error}")

                results.append(result)

    report = {
        "experiment_date": datetime.now(timezone.utc).isoformat(),
        "total_runs": total_runs,
        "successful_runs": sum(
            r["status"] == "success" for r in results
        ),
        "failed_runs": sum(
            r["status"] == "failed" for r in results
        ),
        "results": results
    }

    output_file = RESULTS_DIR / "experiment_results.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nExperiment completed!")
    print(f"Successful: {report['successful_runs']}")
    print(f"Failed: {report['failed_runs']}")
    print(f"Results saved to: {output_file}")

    return report


def save_experiment_results(experiment):
    """Save experiment results, including manual evaluations."""

    RESULTS_DIR.mkdir(exist_ok=True)

    output_file = RESULTS_DIR / "experiment_results.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(experiment, file, indent=4, ensure_ascii=False)

    print(f"\nUpdated experiment saved to: {output_file}")
