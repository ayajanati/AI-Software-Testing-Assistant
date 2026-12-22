from config import generate_structured
from schemas import SupervisorDecision
from state import AgentState


PROMPT = """
You are the supervisor of a software testing team.

Evaluate the review results and decide whether
the generated test suite needs another revision.

Choose:
- revise: required corrections or missing scenarios
  still exist.
- finish: no required correction remains.

Optional recommendations alone do not require revision.

Provide a short, factual decision reason.

Do not generate test cases yourself.
"""


def supervisor_agent(state: AgentState, llm):

    phase = state["phase"]

    # 1. Start by analyzing requirements.
    if phase == "initial":

        return {
            "next_agent": "requirement",
            "history": state["history"] + [
                "Supervisor: starting requirement analysis."
            ]
        }

    # 2. After requirement analysis.
    if phase == "analyzed":

        if not state["criteria"]:
            return {
                "next_agent": "finish",
                "status": "clarification_needed",
                "reason": "No testable acceptance criteria found.",
                "history": state["history"] + [
                    "Supervisor: requirements need clarification."
                ]
            }

        return {
            "next_agent": "testing",
            "history": state["history"] + [
                "Supervisor: requesting test generation."
            ]
        }

    # 3. After test generation.
    if phase == "generated":

        return {
            "next_agent": "review",
            "history": state["history"] + [
                "Supervisor: requesting quality review."
            ]
        }

    # 4. After quality review.
    if phase == "reviewed":

        decision = generate_structured(
            llm=llm,
            schema=SupervisorDecision,
            instructions=PROMPT,
            data={
                "review": state["review"],
                "coverage": state["coverage"],
                "feedback": state["feedback"],
                "iteration": state["iteration"]
            }
        )

        # Deterministic quality safeguards.
        needs_revision = (
            decision.action == "revise"
            or bool(state["feedback"])
            or bool(state["uncovered_requirements"])
            or not state["test_cases"]
        )

        if needs_revision:

            # Prevent an infinite feedback loop.
            if state["iteration"] >= state["max_iterations"]:

                return {
                    "next_agent": "finish",
                    "status": "revision_limit_reached",
                    "reason": (
                        "Maximum iterations reached. "
                        "Manual review is still required."
                    ),
                    "history": state["history"] + [
                        "Supervisor: stopped at iteration limit."
                    ]
                }

            feedback = list(state["feedback"])

            if decision.action == "revise":
                feedback.append(
                    f"Supervisor: {decision.reason}"
                )

            return {
                "next_agent": "testing",
                "feedback": feedback,
                "history": state["history"] + [
                    "Supervisor: requesting improvements."
                ]
            }

        # Review completed, but requirements remain unclear.
        if state["ambiguities"]:

            return {
                "next_agent": "finish",
                "status": "clarification_needed",
                "reason": (
                    "Testable criteria reviewed, but some "
                    "requirements still need clarification."
                ),
                "history": state["history"] + [
                    "Supervisor: returning partial results "
                    "with unresolved ambiguities."
                ]
            }

        # No required corrections remain.
        return {
            "next_agent": "finish",
            "status": "review_passed",
            "reason": decision.reason,
            "history": state["history"] + [
                "Supervisor: review criteria satisfied."
            ]
        }

    raise ValueError(
        f"Unexpected workflow phase: {phase}"
    )