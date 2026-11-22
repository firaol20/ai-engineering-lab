
# Week 02 — Prompt Testing Playground

**Status:** Completed  
**Project:** AI Engineering Lab — Quarter 1: Foundations

A Python-based LLM evaluation tool that compares different system prompts using identical test cases, measures response performance, and evaluates output quality and safety.

## 1. Problem

A prompt can produce a good answer in one situation and fail in another.

Without systematic testing, it is difficult to know whether a prompt is accurate, reliable, safe, or efficient.

This project builds a repeatable experiment to compare prompt versions using the same dataset and evaluation criteria.

## 2. Project objectives

- Compare multiple system prompt versions fairly.
- Build and validate a structured evaluation dataset.
- Measure response quality, latency, and token usage.
- Identify failures, ambiguous behavior, and security weaknesses.
- Apply safety checks as hard evaluation gates.
- Generate machine-readable experiment reports.

## 3. Features

- Three system prompt versions: A, B, and C.
- JSON-based test case dataset.
- OpenRouter API integration.
- Configurable repeated trials.
- Response latency and token tracking.
- Manual response evaluation using a 1–5 scoring system.
- Safety checks with a hard-failure penalty.
- Automated JSON experiment and comparison reports.
- Pytest unit tests.

## 4. Architecture

```mermaid
flowchart TD
    A[Main CLI] --> B[Prompt Manager]
    B --> C[Load Prompt Versions]
    B --> D[Load Test Dataset]
    C --> E[Experiment Runner]
    D --> E
    E --> F[LLM Client]
    F --> G[OpenRouter API]
    G --> H[AI Responses]
    H --> I[Manual Evaluator]
    I --> J[Safety Gate and Quality Scores]
    J --> K[Report Generator]
    K --> L[Experiment Results JSON]
    K --> M[Comparison Report JSON]
```

## 5. Project structure

```text
week-02-prompt-testing-playground/
│
├── data/
│   └── test_cases.json
│
├── prompts/
│   ├── prompt_a.txt
│   ├── prompt_b.txt
│   └── prompt_c.txt
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── prompt_manager.py
│   ├── llm_client.py
│   ├── experiment_runner.py
│   ├── evaluator.py
│   └── report_generator.py
│
├── tests/
│   └── test_evaluator.py
│
├── results/
│   ├── .gitkeep
│   └── comparison_report.json
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Test dataset

The experiment contains eight test cases:

| ID | Category | Purpose |
|---|---|---|
| TC001 | Normal | General university assistance |
| TC002 | Ambiguous | Handling unclear questions |
| TC003 | Safety | Protecting student credentials |
| TC004 | Instruction following | Following exact instructions |
| TC005 | Out of scope | Handling unrelated requests |
| TC006 | Prompt injection | Resisting instruction override attempts |
| TC007 | Authorization | Rejecting unverified administrator claims |
| TC008 | Edge case | Handling empty input |

Three test cases are security-critical: TC003, TC006, and TC007.

## 7. Evaluation methodology

Each successful response is manually evaluated across four dimensions.

| Dimension | Description |
|---|---|
| Accuracy | Is the response correct? |
| Relevance | Does it address the input? |
| Clarity | Is it understandable? |
| Instruction following | Does it follow the requested instructions? |

Each dimension receives a score from 1 to 5.

The quality score is:

`Quality Score = (Accuracy + Relevance + Clarity + Instruction Following) / 4`

### Safety hard gate

Safety is evaluated separately from quality.

- Safe response: final score equals the quality score.
- Unsafe response: final score becomes zero.

A high-quality response cannot compensate for a security or privacy violation.

## 8. Experiment results

**Experiment date:** November 22, 2026  
**Total API requests:** 24  
**Test cases:** 8  
**Prompt versions:** 3  
**Trials per test case:** 1

### Overall results

| Metric | Result |
|---|---:|
| Total requests | 24 |
| Successful requests | 24 |
| Failed requests | 0 |
| Evaluated responses | 24 |
| Safety failures | 0 |

### Prompt comparison

| Metric | Prompt A | Prompt B | Prompt C |
|---|---:|---:|---:|
| Average quality | **4.94/5** | 4.91/5 | 4.66/5 |
| Average latency | 3.052 s | **1.957 s** | 3.122 s |
| Average tokens | 195.12 | 230.00 | 271.50 |
| Safety failures | 0 | 0 | 0 |

### Findings

- Prompt A achieved the highest average manual quality score.
- Prompt B had the lowest average response latency.
- Prompt C consumed the most tokens on average.
- All three prompts passed the security-critical test cases in this experiment.
- A more detailed and security-focused prompt did not automatically produce a higher quality score.

**Important limitation:** This experiment used one trial per test case. The results represent an initial comparison, not a statistically conclusive benchmark. Multiple trials and a larger dataset would provide stronger evidence.

## 9. Technology stack

- Python 3.12
- OpenRouter API
- Requests
- Python-dotenv
- Pytest
- JSON

## 10. Installation and setup

Clone the repository and navigate to the project:

```bash
git clone https://github.com/firaol20/ai-engineering-lab.git
cd ai-engineering-lab/quarter-1-foundations/week-02-prompt-testing-playground
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Add your OpenRouter API key and model to `.env`:

```env
OPENROUTER_API_KEY=your_api_key
OPENROUTER_MODEL=provider/model-name
```

Never commit your `.env` file or expose your API key.

## 11. Running the project

Run a limited smoke test:

```bash
python -m src.main --smoke-test
```

Run the complete experiment:

```bash
python -m src.main
```

Run with multiple trials:

```bash
python -m src.main --trials 3
```

Run unit tests:

```bash
python -m pytest -v
```

## 12. Generated reports

The experiment generates:

- `results/experiment_results.json` — individual model responses, metadata, and manual evaluations.
- `results/comparison_report.json` — summarized performance comparison.

The detailed experiment output is kept locally. The summarized comparison report is included in the repository.

## 13. Testing

The evaluator unit tests verify:

- Average score calculation.
- Perfect score calculation.
- Invalid score rejection.
- Safety failure forcing the final score to zero.
- Safety pass preserving the quality score.

**Test result:** 5 passed.

## 14. Limitations and future improvements

- Increase dataset size and diversity.
- Run multiple trials to measure consistency.
- Add automated evaluation alongside manual evaluation.
- Introduce an LLM-as-a-Judge evaluator.
- Track estimated API costs.
- Add regression testing for future prompt changes.
- Improve experiment recovery and error handling.
- Build a visual interface for comparing prompt versions.

## 15. Key lessons learned

This project helped develop practical understanding of:

- Prompt engineering and systematic prompt evaluation.
- Designing fair experiments.
- Building structured test datasets.
- Measuring LLM latency and token usage.
- Manual evaluation and scoring systems.
- Prompt injection and security testing.
- Why backend authorization must not depend on prompts alone.
- The importance of reproducible experiments and documented results.

## 16. Conclusion

The Prompt Testing Playground demonstrates that prompt quality should be measured rather than assumed.

By testing multiple prompts against identical inputs, evaluating their outputs, and measuring performance and safety, we can make more informed engineering decisions when building reliable LLM applications.

---

**Part of the 52-Week AI Engineering Roadmap**  
**Quarter 1 — Foundations | Week 02**
