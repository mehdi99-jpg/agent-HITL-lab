# Agent HITL (Human-In-The-Loop) - Lab Project
**Author:** HYNDI ELMEHDI

## Overview
This project demonstrates the implementation of a **Human-In-The-Loop (HITL)** agent using LangChain and LangGraph. The agent is designed to handle email tasks but requires explicit human approval, rejection, or modification before performing sensitive actions like sending an email.

## Workflow Description
The system uses a **Middleware** approach to intercept tool calls. The workflow follows these steps:

1.  **Instruction**: The agent receives a request (e.g., "Read my email and send a response").
2.  **Tool Execution (No Interrupt)**: The `read_email` tool is executed automatically as it is considered safe.
3.  **Interrupt Point**: Before executing `send_email`, the `HumanInTheLoopMiddleware` triggers an interrupt.
4.  **Human Intervention**: The process pauses, providing the human with the proposed tool arguments.
5.  **Decisions**:
    *   **Approve**: The tool executes with the original arguments.
    *   **Reject**: The tool execution is cancelled, and a feedback message is sent back to the agent.
    *   **Edit**: The human modifies the arguments (e.g., changing the email body), and the tool executes with the updated content.

## Requirements
- Python 3.10+
- LangChain / LangGraph libraries
- Ollama (running locally with `llama3.2:3b`)

## How to Run
1.  **Install Dependencies**:
    ```bash
    pip install langchain langgraph langchain_ollama
    ```
2.  **Start Ollama**:
    Ensure the Ollama service is running and the model is available:
    ```bash
    ollama pull llama3.2:3b
    ```
3.  **Execute the Agent**:
    Run the main script:
    ```bash
    python agent_hitl.py
    ```

## Demo Screenshot

![Demo](./demo.png)


### Sample Output Analysis
- **Interrupt**: Verified by the `__interrupt__` metadata in the response.
- **Modification**: Verified by the `DEBUG` log showing the edited email body: *"Je suis désolée mais je dois annuler notre rendez-vous..."*.


