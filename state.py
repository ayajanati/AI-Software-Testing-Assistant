from typing import TypedDict


class AgentState(TypedDict):
    requirements: str

    criteria: list[dict]
    ambiguities: list[str]

    test_cases: list[dict]

    review: dict
    coverage: float

    uncovered_requirements: list[str]
    feedback: list[str]

    iteration: int
    max_iterations: int

    phase: str
    next_agent: str

    status: str
    reason: str

    history: list[str]