import unittest

from types import SimpleNamespace

from agents.review_agent import calculate_coverage
from workflow import run_workflow


class FakeLLM:

    def __init__(self, responses):
        self.responses = responses

    def with_structured_output(self, schema, **kwargs):

        return SimpleNamespace(
            invoke=lambda messages: schema.model_validate(
                self.responses[schema.__name__].pop(0)
            )
        )


def sample_test_case():

    return {
        "title": "Valid registration",
        "requirement_ids": ["R01"],
        "type": "positive",
        "priority": "high",
        "preconditions": "Registration form is open",
        "test_data": "Valid unused email and password",
        "steps": [
            "Enter valid information",
            "Submit registration"
        ],
        "expected_result": "Account created"
    }


def fake_responses():

    return {
        "RequirementAnalysis": [
            {
                "criteria": [
                    {
                        "description": (
                            "Create an account with valid information."
                        )
                    }
                ],
                "ambiguities": []
            }
        ],
        "TestSuite": [
            {
                "test_cases": [sample_test_case()]
            },
            {
                "test_cases": [sample_test_case()]
            }
        ],
        "QualityReview": [
            {
                "summary": "Test data needs improvement.",
                "issues": [
                    "Specify concrete valid test data."
                ],
                "missing_scenarios": [],
                "recommendations": []
            },
            {
                "summary": "Review completed.",
                "issues": [],
                "missing_scenarios": [],
                "recommendations": []
            }
        ],
        "SupervisorDecision": [
            {
                "action": "revise",
                "reason": "Correct the reported issue."
            },
            {
                "action": "finish",
                "reason": "Review criteria satisfied."
            }
        ]
    }


class TestCoverage(unittest.TestCase):

    def test_partial_coverage(self):

        # Arrange
        criteria = [
            {"id": "R01"},
            {"id": "R02"},
            {"id": "R03"},
            {"id": "R04"}
        ]

        test_cases = [
            {
                "requirement_ids": [
                    "R01", "R02", "R03"
                ]
            }
        ]

        # Act
        coverage, uncovered = calculate_coverage(
            criteria,
            test_cases
        )

        # Assert
        self.assertEqual(coverage, 75.0)
        self.assertEqual(uncovered, ["R04"])


    def test_unknown_requirement_not_counted(self):

        # Arrange
        criteria = [
            {"id": "R01"},
            {"id": "R02"}
        ]

        test_cases = [
            {
                "requirement_ids": [
                    "R01", "R99"
                ]
            }
        ]

        # Act
        coverage, uncovered = calculate_coverage(
            criteria,
            test_cases
        )

        # Assert
        self.assertEqual(coverage, 50.0)
        self.assertEqual(uncovered, ["R02"])


class TestWorkflow(unittest.TestCase):

    def test_feedback_loop(self):

        # Arrange
        fake_llm = FakeLLM(fake_responses())

        # Act
        result = run_workflow(
            requirements=(
                "Valid registration creates an account."
            ),
            max_iterations=2,
            llm=fake_llm
        )

        # Assert
        self.assertEqual(
            result["status"],
            "review_passed"
        )

        self.assertEqual(
            result["iteration"],
            2
        )

        self.assertIn(
            "Supervisor: requesting improvements.",
            result["history"]
        )


    def test_iteration_limit(self):

        # Arrange
        fake_llm = FakeLLM(fake_responses())

        # Act
        result = run_workflow(
            requirements=(
                "Valid registration creates an account."
            ),
            max_iterations=1,
            llm=fake_llm
        )

        # Assert
        self.assertEqual(
            result["status"],
            "revision_limit_reached"
        )

        self.assertEqual(
            result["iteration"],
            1
        )


    def test_empty_requirements(self):

        # Arrange
        requirements = "   "

        # Act and Assert
        with self.assertRaises(ValueError):

            run_workflow(requirements)


if __name__ == "__main__":
    unittest.main()