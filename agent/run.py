import os
import argparse
from agent.orchestrator.orchestrator import Orchestrator

def main():
    parser = argparse.ArgumentParser(description="AI Agent Sandbox Runner")
    parser.add_argument("--goal", type=str, required=True, help="The goal for the agent to achieve")
    parser.add_argument("--sandbox-url", type=str, default="http://localhost:8080", help="URL of the running sandbox")
    parser.add_argument("--api-key", type=str, help="Gemini API Key (or set GEMINI_API_KEY env var)")

    parser.add_argument("--container-name", type=str, default="aio-sandbox", help="Name of the docker container to manage")
    args = parser.parse_args()

    api_key = args.api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: Gemini API Key is required. Pass --api-key or set GEMINI_API_KEY env var.")
        return

    orchestrator = Orchestrator(api_key=api_key, sandbox_url=args.sandbox_url, container_name=args.container_name)
    orchestrator.run(args.goal)

if __name__ == "__main__":
    main()
