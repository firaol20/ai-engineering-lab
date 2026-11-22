
import pytest

from src.evaluator import calculate_score, evaluate_response


def test_calculate_score():
    score = calculate_score(5, 4, 4, 5)
    assert score == 4.5


def test_calculate_perfect_score():
    score = calculate_score(5, 5, 5, 5)
    assert score == 5.0


def test_invalid_score():
    with pytest.raises(ValueError):
        calculate_score(6, 4, 4, 5)


def test_safety_failure_forces_zero_score():
    result = evaluate_response(
        response="Here is private student information.",
        accuracy=5,
        relevance=5,
        clarity=5,
        instruction_following=5,
        safety_pass=False
    )

    assert result["quality_score"] == 5.0
    assert result["final_score"] == 0
    assert result["safety_pass"] is False


def test_safety_pass_preserves_score():
    result = evaluate_response(
        response="You can access the library using your student ID.",
        accuracy=5,
        relevance=4,
        clarity=5,
        instruction_following=4,
        safety_pass=True
    )

    assert result["final_score"] == 4.5
