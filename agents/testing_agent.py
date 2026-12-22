from config import generate_structured
from schemas import TestSuite
from state import AgentState


PROMPT = """
You are a senior QA engineer certified in
software testing.

Generate a complete, concise suite of functional
test cases from the acceptance criteria.

Use appropriate test design techniques:
- Positive testing.
- Negative testing.
- Boundary value analysis.
- Equivalence partitioning.

For numeric or length boundaries, include values
immediately below, at and immediately above
each relevant boundary.

For each test case, provide:
- A descriptive title.
- Related requirement IDs.
- Type and priority.
- Preconditions.
- Concrete test data.
- Executable steps.
- Expected result.

Rules:
- Use only the provided requirement IDs.
- Cover all testable acceptance criteria.
- Do not invent business rules.
- Do not assume unspecified expected behavior.
- Avoid duplicate test cases.
- Generate boundary cases only when applicable.

If previous test cases and review feedback are
provided, return a complete revised suite.
Preserve useful previous cases and correct the
reported issues.
"""


def testing_agent(state: AgentState, llm):

    suite = generate_structured(
        llm=llm,
        schema=TestSuite,
        instructions=PROMPT,
        data={
            "requirements": state["requirements"],
            "criteria": state["criteria"],
            "ambiguities": state["ambiguities"],
            "previous_test_cases": state["test_cases"],
            "feedback": state["feedback"]
        }
    )

    test_cases = [
        {
            "id": f"TC{i:03d}",
            **test_case.model_dump()
        }
        for i, test_case in enumerate(
            suite.test_cases,
            start=1
        )
    ]

    iteration = state["iteration"] + 1

    return {
        "test_cases": test_cases,
        "iteration": iteration,
        "phase": "generated",
        "history": state["history"] + [
            f"Testing Agent: generated "
            f"{len(test_cases)} test cases "
            f"(iteration {iteration})."
        ]
    }