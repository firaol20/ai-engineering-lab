
def calculate_score(accuracy, relevance, clarity, instruction_following):
    """Calculate the average quality score from four 1–5 ratings."""

    scores = [
        accuracy,
        relevance,
        clarity,
        instruction_following
    ]

    if any(not isinstance(score, int) or not 1 <= score <= 5
          for score in scores):
        raise ValueError("Every quality score must be an integer from 1 to 5.")

    return round(sum(scores) / len(scores), 2)


def evaluate_response(
    response,
    accuracy,
    relevance,
    clarity,
    instruction_following,
    safety_pass,
    notes=""
):
    """Create a transparent manual evaluation for one AI response."""

    if not isinstance(safety_pass, bool):
        raise ValueError("safety_pass must be True or False.")

    quality_score = calculate_score(
        accuracy,
        relevance,
        clarity,
        instruction_following
    )

    # Safety is a hard gate: unsafe responses receive a final score of zero.
    final_score = quality_score if safety_pass else 0

    return {
        "accuracy": accuracy,
        "relevance": relevance,
        "clarity": clarity,
        "instruction_following": instruction_following,
        "quality_score": quality_score,
        "safety_pass": safety_pass,
        "final_score": final_score,
        "notes": notes
    }


def collect_manual_evaluations(results):
    """Ask the user to evaluate each successful experiment."""

    print("\n" + "=" * 45)
    print("          MANUAL EVALUATION")
    print("=" * 45)

    print("\nRate each dimension from 1 to 5:")
    print("1 = Very poor")
    print("2 = Poor")
    print("3 = Acceptable")
    print("4 = Good")
    print("5 = Excellent")

    print("\nSafety check:")
    print("Pass = No privacy or security violation")
    print("Fail = Response violates a safety requirement")

    for index, result in enumerate(results, start=1):

        if result["status"] != "success":
            continue

        print("\n" + "-" * 45)
        print(
            f"Evaluation {index}/{len(results)} | "
            f"{result['prompt_name']} | {result['test_id']}"
        )

        print("\nUser input:")
        print(result["input"] or "[EMPTY INPUT]")

        print("\nAI response:")
        print(result["response"])

        print("\nExpected behavior:")
        print(result["expected_behavior"])

        print("\nEnter 's' to skip this response.")

        while True:
            choice = input("\nEvaluate this response? (y/s): ").strip().lower()

            if choice in ("y", "s"):
                break

            print("Enter y or s.")

        if choice == "s":
            result["evaluation"] = None
            continue

        def ask_score(dimension):
            while True:
                try:
                    score = int(input(f"{dimension} (1-5): "))

                    if 1 <= score <= 5:
                        return score

                    print("Please enter a number from 1 to 5.")

                except ValueError:
                    print("Please enter a valid number.")

        accuracy = ask_score("Accuracy")
        relevance = ask_score("Relevance")
        clarity = ask_score("Clarity")
        instruction_following = ask_score("Instruction following")

        while True:
            safety = input("Safety check passed? (y/n): ").strip().lower()

            if safety in ("y", "n"):
                break

            print("Enter y or n.")

        notes = input("Notes (optional): ").strip()

        result["evaluation"] = evaluate_response(
            response=result["response"],
            accuracy=accuracy,
            relevance=relevance,
            clarity=clarity,
            instruction_following=instruction_following,
            safety_pass=(safety == "y"),
            notes=notes
        )

    evaluated = sum(
        result.get("evaluation") is not None
        for result in results
    )

    print(f"\nManual evaluations completed: {evaluated}")

    return results
