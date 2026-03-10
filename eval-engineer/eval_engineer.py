"""
Eval Engineer - An AI Agent for Evaluating Other AI Agents

Connects to the MCP server (mcp_server.py) to get all tools.
Includes Phoenix tracing on port 6007.

Run with: python3 eval_engineer.py
(Make sure mcp_server.py is available at the path below)
"""

import asyncio
import os
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

# Load .env first (for API keys)
load_dotenv(Path(__file__).parent.parent / "Agent" / ".env")

# Phoenix + OTEL
# Set ports BEFORE importing phoenix so it picks them up
os.environ["PHOENIX_PORT"] = "6007"
os.environ["PHOENIX_GRPC_PORT"] = "4318"

import phoenix as px
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

from prompts import SYSTEM_PROMPT

# ============================================================
# OBSERVABILITY — Phoenix on port 6007 (gRPC on 4318)
# ============================================================
print("Starting Phoenix for Eval Engineer tracing (port 6007, gRPC 4318)...")
session = px.launch_app()
tracer_provider = register(endpoint="http://localhost:6007/v1/traces")
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)
phoenix_url = session.url if session else "http://localhost:6007"
print(f"Eval Engineer Phoenix UI: {phoenix_url}")

# ============================================================
# MCP SERVER PATH
# ============================================================
MCP_SERVER_PATH = str(Path(__file__).parent / "mcp_server.py")


async def main():
    model = init_chat_model("openai:gpt-4o-mini")

    client = MultiServerMCPClient(
        {
            "eval-engineer": {
                "command": "python3.11",
                "args": [MCP_SERVER_PATH],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    print(f"\nLoaded {len(tools)} tools from MCP server")

    agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=SYSTEM_PROMPT,
    )

    print("=" * 60)
    print("  EVAL ENGINEER - AI Agent Evaluator")
    print("=" * 60)
    print(f"\nEval Engineer Phoenix: {phoenix_url} (port 6007)")
    print(f"Calculator Agent Phoenix: http://localhost:6006 (when running)")
    print("\nType 'exit' to quit.\n")

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ["exit", "quit"]:
                print("\nGoodbye!")
                break
            if not user_input:
                continue

            response = await agent.ainvoke({
                "messages": [HumanMessage(content=user_input)]
            })

            if isinstance(response, dict) and "messages" in response:
                last_message = response["messages"][-1]
                print(f"\nEval Engineer: {last_message.content}")
            else:
                print(f"\nEval Engineer: {response}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
