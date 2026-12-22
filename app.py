import json
import logging

import streamlit as st

from workflow import run_workflow


st.set_page_config(
    page_title="TestPilot AI",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 TestPilot AI")

st.caption(
    "Multi-Agent Intelligent Software Testing Assistant"
)

st.sidebar.header("Configuration")

max_iterations = st.sidebar.slider(
    "Maximum generation attempts",
    min_value=1,
    max_value=3,
    value=2
)

st.sidebar.info(
    "Requirement Agent → Testing Agent → Review Agent"
    "\n\n"
    "The Supervisor coordinates all agents."
)

sample = """
A registration password must contain between
8 and 20 characters, inclusive.

Passwords outside this range must be rejected.

Registration must be rejected when the email
address already exists.

Valid registration information creates an account.
""".strip()


with st.form("requirements_form"):

    requirements = st.text_area(
        "Functional requirements",
        value=sample,
        height=230,
        placeholder="Enter the software requirements..."
    )

    submitted = st.form_submit_button(
        "Generate test cases",
        type="primary"
    )


if submitted:

    # Clear results from the previous execution.
    st.session_state.pop("result", None)

    if not requirements.strip():

        st.warning(
            "Please enter functional requirements."
        )

    else:

        try:

            with st.spinner(
                "AI agents are analyzing and reviewing..."
            ):

                result = run_workflow(
                    requirements=requirements,
                    max_iterations=max_iterations
                )

            st.session_state["result"] = result

        except Exception:

            logging.exception(
                "Workflow execution failed."
            )

            st.error(
                "The workflow could not be completed. "
                "Check your Gemini configuration, network, "
                "quota and terminal error logs."
            )


if "result" in st.session_state:

    result = st.session_state["result"]

    st.divider()

    # Display the workflow status.
    if result["status"] == "review_passed":

        st.success(
            "The automated quality review is complete."
        )

    elif result["status"] == "clarification_needed":

        st.warning(
            "Some requirements need clarification."
        )

    else:

        st.warning(
            "Maximum iterations reached. "
            "Manual review is required."
        )

    st.write(result["reason"])

    # Dashboard metrics.
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Acceptance criteria",
        len(result["criteria"])
    )

    col2.metric(
        "Test cases",
        len(result["test_cases"])
    )

    coverage_label = (
        f"{result['coverage']}%"
        if result["criteria"]
        else "N/A"
    )

    col3.metric(
        "Traceability coverage",
        coverage_label
    )

    col4.metric(
        "Generation attempts",
        result["iteration"]
    )

    # Organize results into tabs.
    tabs = st.tabs([
        "Requirements",
        "Test Cases",
        "Quality Report",
        "Agent History"
    ])

    # Tab 1: Requirements
    with tabs[0]:

        st.subheader("Acceptance criteria")

        if result["criteria"]:

            st.dataframe(
                result["criteria"],
                hide_index=True,
                use_container_width=True
            )

        else:

            st.info("No testable criteria found.")

        st.subheader("Ambiguities")

        if result["ambiguities"]:

            for ambiguity in result["ambiguities"]:
                st.warning(ambiguity)

        else:

            st.info("No ambiguities reported by the agent.")

    # Tab 2: Test Cases
    with tabs[1]:

        st.subheader("Generated test cases")

        if result["test_cases"]:

            selected_type = st.selectbox(
                "Filter by test type",
                ["all", "positive", "negative", "boundary"]
            )

            visible_cases = [

                case for case in result["test_cases"]

                if selected_type == "all"
                or case["type"] == selected_type
            ]

            table_rows = [
                {
                    "ID": case["id"],
                    "Title": case["title"],
                    "Type": case["type"],
                    "Priority": case["priority"],
                    "Requirements": ", ".join(
                        case["requirement_ids"]
                    ),
                    "Expected result": case["expected_result"]
                }

                for case in visible_cases
            ]

            if table_rows:

                st.dataframe(
                    table_rows,
                    hide_index=True,
                    use_container_width=True
                )

            else:

                st.info("No test cases match this filter.")

            for case in visible_cases:

                with st.expander(
                    f"{case['id']} — {case['title']}"
                ):

                    st.write(
                        "**Type:**", case["type"]
                    )

                    st.write(
                        "**Priority:**", case["priority"]
                    )

                    st.write(
                        "**Requirements:**",
                        ", ".join(case["requirement_ids"])
                    )

                    st.write(
                        "**Preconditions:**",
                        case["preconditions"]
                    )

                    st.write(
                        "**Test data:**",
                        case["test_data"]
                    )

                    st.markdown("**Test steps:**")

                    for i, step in enumerate(
                        case["steps"],
                        start=1
                    ):
                        st.write(f"{i}. {step}")

                    st.write(
                        "**Expected result:**",
                        case["expected_result"]
                    )

        else:

            st.info("No test cases generated.")

    # Tab 3: Quality Report
    with tabs[2]:

        review = result["review"]

        if review:

            st.subheader("Review summary")

            st.write(review["summary"])

            st.subheader("Issues detected")

            if review["issues"]:

                for issue in review["issues"]:
                    st.warning(issue)

            else:

                st.info("No required corrections reported.")

            st.subheader("Missing scenarios")

            if review["missing_scenarios"]:

                for scenario in review["missing_scenarios"]:
                    st.warning(scenario)

            else:

                st.info("No missing scenarios reported.")

            st.subheader("Recommendations")

            for recommendation in review["recommendations"]:
                st.write("•", recommendation)

            st.subheader("Uncovered requirements")

            st.write(
                result["uncovered_requirements"]
                or "None"
            )

        else:

            st.info("Quality review was not performed.")

        st.caption(
            "Traceability measures requirement links. "
            "It does not guarantee test correctness "
            "or successful software execution."
        )

    # Tab 4: Agent History
    with tabs[3]:

        st.subheader("Agent execution history")

        for i, event in enumerate(
            result["history"],
            start=1
        ):
            st.write(f"{i}. {event}")

    # Export everything as a structured report.
    st.download_button(
        label="Download quality report (JSON)",
        data=json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        ),
        file_name="testpilot_report.json",
        mime="application/json"
    )