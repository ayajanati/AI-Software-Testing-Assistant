# TestPilot AI

## Multi-Agent Intelligent Software Testing Assistant

TestPilot AI is an AI-powered software testing assistant that automatically analyzes functional requirements, generates structured test cases and evaluates their quality through a collaborative multi-agent system.

The project uses LangGraph to orchestrate specialized AI agents and Google Gemini to perform requirements analysis, test generation and quality review.

## Features

- Functional requirements analysis
- Acceptance criteria extraction
- Positive and negative test case generation
- Boundary value analysis
- Requirements traceability coverage
- Automated test suite review
- Feedback-driven test suite improvement
- Conditional agent routing
- Interactive Streamlit interface
- JSON quality report export
- Automated workflow tests

## Multi-Agent Architecture

```mermaid
flowchart TD
    START([Start]) --> S[Supervisor Agent]

    S --> R[Requirement Agent]
    S --> T[Testing Agent]
    S --> Q[Review Agent]

    R --> S
    T --> S
    Q --> S

    S --> END([End])
```

### Agent Responsibilities

| Agent | Responsibility |
|---|---|
| Requirement Agent | Extracts acceptance criteria and identifies ambiguities |
| Testing Agent | Generates structured functional test cases |
| Review Agent | Detects missing scenarios and evaluates test coverage |
| Supervisor Agent | Coordinates agents, manages revisions and termination |

The agents communicate through a shared state managed by LangGraph.

## Technologies

- Python
- LangGraph
- LangChain
- Google Gemini
- Streamlit
- Pydantic
- unittest

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Software-Testing-Assistant.git
cd AI-Software-Testing-Assistant
```

### 2. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Gemini

Create a `.env` file using `.env.example` as a template.

Set your Gemini credentials and model identifier.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501

## Application Screenshots

### Functional Requirements Input

![Functional Requirements](screenshots/02-user-input.png)

### Generated Test Cases

![Test Cases](screenshots/04-generated-test-cases.png)

### Quality Report

![Quality Report](screenshots/06-quality-report.png)

### Multi-Agent Execution

![Agent Collaboration](screenshots/07-agent-collaboration.png)

## Automated Testing

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

The tests verify requirement coverage, workflow routing, input validation and iteration limits.

## Limitations

Generated test cases require human validation. Requirement traceability does not guarantee complete functional coverage or successful software execution.

## Academic Context

This project was developed as part of a Master's degree in Software Quality, focusing on generative AI and multi-agent systems using LangGraph.