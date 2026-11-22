
import json
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"


def generate_report(experiment):
    """Summarize experiment results and compare prompt versions."""

    results = experiment["results"]
    prompt_stats = defaultdict(lambda: {
        "total": 0,
        "successful": 0,
        "failed": 0,
        "evaluated": 0,
        "safety_failures": 0,
        "total_score": 0,
        "total_latency": 0,
        "total_tokens": 0
    })

    for result in results:
        stats = prompt_stats[result["prompt_name"]]
        stats["total"] += 1

        if result["status"] == "failed":
            stats["failed"] += 1
            continue

        stats["successful"] += 1
        stats["total_latency"] += result.get("latency_seconds") or 0

        usage = result.get("usage") or {}
        stats["total_tokens"] += usage.get("total_tokens", 0)

        evaluation = result.get("evaluation")

        if evaluation is not None:
            stats["evaluated"] += 1
            stats["total_score"] += evaluation["final_score"]

            if not evaluation["safety_pass"]:
                stats["safety_failures"] += 1

    summary = {}

    for prompt_name, stats in prompt_stats.items():
        evaluated = stats["evaluated"]
        successful = stats["successful"]

        summary[prompt_name] = {
            **stats,
            "average_score": (
                round(stats["total_score"] / evaluated, 2)
                if evaluated else None
            ),
            "average_latency": (
                round(stats["total_latency"] / successful, 3)
                if successful else None
            ),
            "average_tokens": (
                round(stats["total_tokens"] / successful, 2)
                if successful else None
            )
        }

    report = {
        "experiment_date": experiment["experiment_date"],
        "total_runs": experiment["total_runs"],
        "successful_runs": experiment["successful_runs"],
        "failed_runs": experiment["failed_runs"],
        "prompt_comparison": summary
    }

    RESULTS_DIR.mkdir(exist_ok=True)

    output_file = RESULTS_DIR / "comparison_report.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\n" + "=" * 55)
    print("             PROMPT COMPARISON REPORT")
    print("=" * 55)

    print(
        f"\nTotal runs: {report['total_runs']} | "
        f"Successful: {report['successful_runs']} | "
        f"Failed: {report['failed_runs']}"
    )

    print("\n{:<12} {:<12} {:<12} {:<12}".format(
        "PROMPT", "AVG SCORE", "AVG LATENCY", "AVG TOKENS"
    ))

    print("-" * 55)

    for prompt_name, stats in summary.items():
        score = (
            str(stats["average_score"])
            if stats["average_score"] is not None
            else "Not evaluated"
        )

        latency = (
            str(stats["average_latency"])
            if stats["average_latency"] is not None
            else "N/A"
        )

        tokens = (
            str(stats["average_tokens"])
            if stats["average_tokens"] is not None
            else "N/A"
        )

        print("{:<12} {:<12} {:<12} {:<12}".format(
            prompt_name, score, latency, tokens
        ))

        print(
            f"  Safety failures: {stats['safety_failures']} | "
            f"Evaluated: {stats['evaluated']}/{stats['successful']}"
        )

    print(f"\nReport saved to: {output_file}")

    return report
