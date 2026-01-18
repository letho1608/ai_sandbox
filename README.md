# AI Agent Sandbox - Python Research Assistant

An AI Agent system that automatically executes Python code in a safe sandbox environment, with self-learning capabilities from failures and strategy improvement.

## Description

This project allows you to assign tasks to AI (Gemini), and it will:
- Think and plan autonomously
- Write and execute Python code in Docker container
- Evaluate results automatically
- Learn from errors and avoid repeating mistakes
- Adjust strategies until task completion

## Features

- Full automation
- Absolute safety (runs in Docker sandbox)
- Self-learning capabilities
- Mission history

## Installation

### Requirements
- Python 3.10+
- Docker Desktop
- Gemini API Key

### Steps

1. Clone repository
2. Run: `python main.py`
3. Enter API Key when prompted

## Project Structure

```
sandbox-main/
├── agent/                    # Core AI Agent
│   ├── gemini_client/       # Gemini API wrapper
│   ├── memory/              # Memory and learning
│   ├── orchestrator/        # Main coordinator
│   ├── sandbox_bridge/      # Docker communication
│   └── utils/               # Utilities
├── sdk/                     # Sandbox SDK
├── docker-compose.yaml      # Docker configuration
├── start.py                 # Entry point
└── .env                     # API Key
```

## Data

Data is stored in `data/` directory:
- `agent_data.json`: AI memory
- `mission_report.json`: Detailed reports

Note: Data in Docker container will be lost when container restarts.
