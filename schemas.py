from typing import Literal

from pydantic import BaseModel


class AcceptanceCriterion(BaseModel):
    description: str


class RequirementAnalysis(BaseModel):
    criteria: list[AcceptanceCriterion]
    ambiguities: list[str]


class TestCase(BaseModel):
    title: str

    requirement_ids: list[str]

    type: Literal[
        "positive",
        "negative",
        "boundary"
    ]

    priority: Literal[
        "high",
        "medium",
        "low"
    ]

    preconditions: str
    test_data: str
    steps: list[str]
    expected_result: str


class TestSuite(BaseModel):
    test_cases: list[TestCase]


class QualityReview(BaseModel):
    summary: str
    issues: list[str]
    missing_scenarios: list[str]
    recommendations: list[str]


class SupervisorDecision(BaseModel):
    action: Literal["finish", "revise"]
    reason: str