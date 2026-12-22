from config import generate_structured
from schemas import QualityReview
from state import AgentState


PROMPT = """
You are a senior software test reviewer.

Review the complete test suite against the
original requirements and acceptance criteria.

Check:
1. Missing functional scenarios.
2. Missing positive and negative cases.
3. Missing applicable boundary values.
4. Incorrect expected results.
5. Duplicate or contradictory test cases.
6. Incorrect requirement traceability.
7. Invented or unsupported business rules.
8. Unclear or non-executable test steps.

Return:
- A concise review summary.
- Issues that require correction.
- Missing scenarios that require new tests.
- Optional recommendations.

Do not treat unresolved ambiguities as confirmed
business rules.

Use empty issues and missing_scenarios lists when
no required corrections are found.

Do not calculate numeric coverage percentages.
"""


def calculate_coverage(criteria, test_cases):

    expected_ids = {
        criterion["id"]
        for criterion in criteria
    }

    referenced_ids = {
        requirement_id
        for test_case in test_cases
        for requirement_id in test_case["requirement_ids"]
    }

    covered_ids = expected_ids & referenced_ids
    uncovered_ids = expected_ids - covered_ids

    if not expected_ids:
        coverage = 0.0
    else:
        coverage = (
            len(covered_ids) / len(expected_ids)
        ) * 100

    return round(coverage, 2), sorted(uncovered_ids)


def review_agent(state: AgentState, llm):

    review = generate_structured(
        llm=llm,
        schema=QualityReview,
        instructions=PROMPT,
        data={
            "requirements": state["requirements"],
            "criteria": state["criteria"],
            "ambiguities": state["ambiguities"],
            "test_cases": state["test_cases"]
        }
    )

    coverage, uncovered = calculate_coverage(
        state["criteria"],
        state["test_cases"]
    )

    valid_ids = {
        criterion["id"]
        for criterion in state["criteria"]
    }

    issues = list(review.issues)

    if not state["test_cases"]:
        issues.append("The test suite is empty.")

    for test_case in state["test_cases"]:

        references = set(
            test_case["requirement_ids"]
        )

        if not references:
            issues.append(
                f"{test_case['id']} has no requirement link."
            )

        unknown = references - valid_ids

        if unknown:
            issues.append(
                f"{test_case['id']} references unknown "
                f"requirements: {', '.join(sorted(unknown))}"
            )

        if not test_case["steps"]:
            issues.append(
                f"{test_case['id']} has no test steps."
            )

        if not test_case["expected_result"].strip():
            issues.append(
                f"{test_case['id']} has no expected result."
            )

    if uncovered:
        issues.append(
            "Uncovered requirements: "
            + ", ".join(uncovered)
        )

    review_data = review.model_dump()
    review_data["issues"] = issues

    feedback = issues + review.missing_scenarios

    return {
        "review": review_data,
        "coverage": coverage,
        "uncovered_requirements": uncovered,
        "feedback": feedback,
        "phase": "reviewed",
        "history": state["history"] + [
            f"Review Agent: traceability = {coverage}%; "
            f"{len(feedback)} required improvements."
        ]
    }