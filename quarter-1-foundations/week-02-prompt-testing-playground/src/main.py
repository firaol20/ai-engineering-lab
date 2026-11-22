
import argparse

from src.prompt_manager import load_prompts, load_test_cases
from src.experiment_runner import run_experiments, save_experiment_results
from src.evaluator import collect_manual_evaluations
from src.report_generator import generate_report


def main():
    parser = argparse.ArgumentParser(
        description="Prompt Testing Playground"
    )

    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run one test case against Prompt A only."
    )

    parser.add_argument(
        "--trials",
        type=int,
        default=1,
        help="Number of trials per test case."
    )

    args = parser.parse_args()

    if args.trials < 1:
        parser.error("--trials must be at least 1.")

    print("=" * 45)
    print("       PROMPT TESTING PLAYGROUND")
    print("=" * 45)

    prompts = load_prompts()
    test_cases = load_test_cases()

    print(f"\nLoaded prompts: {len(prompts)}")
    print(f"Loaded test cases: {len(test_cases)}")

    if args.smoke_test:
        print("\nRunning a limited smoke test...")

        prompts = {
            "prompt_a": prompts["prompt_a"]
        }

        test_cases = test_cases[:1]

    experiment = run_experiments(
        prompts=prompts,
        test_cases=test_cases,
        trials=args.trials
    )

    if experiment["successful_runs"] == 0:
        print("\nNo successful responses to evaluate.")
        return

    experiment["results"] = collect_manual_evaluations(
        experiment["results"]
    )

    save_experiment_results(experiment)

    generate_report(experiment)


if __name__ == "__main__":
    main()
