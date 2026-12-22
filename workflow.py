from langgraph.graph import StateGraph, START, END

from config import get_llm
from state import AgentState

from agents.requirement_agent import requirement_agent
from agents.testing_agent import testing_agent
from agents.review_agent import review_agent
from agents.supervisor_agent import supervisor_agent


def route_next_agent(state: AgentState):
    return state["next_agent"]


def build_graph(llm=None):

    if llm is None:
        llm = get_llm()

    # 1. Create a graph using the shared state.
    graph = StateGraph(AgentState)

    # 2. Register the four agents as nodes.
    graph.add_node(
        "supervisor",
        lambda state: supervisor_agent(state, llm)
    )

    graph.add_node(
        "requirement",
        lambda state: requirement_agent(state, llm)
    )

    graph.add_node(
        "testing",
        lambda state: testing_agent(state, llm)
    )

    graph.add_node(
        "review",
        lambda state: review_agent(state, llm)
    )

    # 3. Start with the supervisor.
    graph.add_edge(
        START,
        "supervisor"
    )

    # 4. Let the supervisor choose the next node.
    graph.add_conditional_edges(
        "supervisor",
        route_next_agent,
        {
            "requirement": "requirement",
            "testing": "testing",
            "review": "review",
            "finish": END
        }
    )

    # 5. Every agent returns control to the supervisor.
    graph.add_edge(
        "requirement",
        "supervisor"
    )

    graph.add_edge(
        "testing",
        "supervisor"
    )

    graph.add_edge(
        "review",
        "supervisor"
    )

    # 6. Compile the graph.
    return graph.compile()


def run_workflow(
    requirements: str,
    max_iterations: int = 2,
    llm=None
):

    if not requirements.strip():
        raise ValueError(
            "Functional requirements cannot be empty."
        )

    if not 1 <= max_iterations <= 3:
        raise ValueError(
            "Maximum iterations must be between 1 and 3."
        )

    graph = build_graph(llm)

    initial_state: AgentState = {
        "requirements": requirements.strip(),

        "criteria": [],
        "ambiguities": [],

        "test_cases": [],

        "review": {},
        "coverage": 0.0,

        "uncovered_requirements": [],
        "feedback": [],

        "iteration": 0,
        "max_iterations": max_iterations,

        "phase": "initial",
        "next_agent": "",

        "status": "in_progress",
        "reason": "",

        "history": []
    }

    return graph.invoke(
        initial_state,
        config={
            "recursion_limit": 40
        }
    )