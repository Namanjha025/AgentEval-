"""
Graph module for LangGraph Studio.

Exports `graph` — the compiled Eval Engineer agent
that loads all tools from the MCP server.
"""

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env BEFORE anything else
load_dotenv(Path(__file__).parent.parent / "Agent" / ".env")

# Phoenix on port 6007 (gRPC on 4318)
os.environ.setdefault("PHOENIX_PORT", "6007")
os.environ.setdefault("PHOENIX_GRPC_PORT", "4318")

import phoenix as px
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

print("Starting Phoenix on port 6007...")
_session = px.launch_app()
_tracer = register(endpoint="http://localhost:6007/v1/traces")
LangChainInstrumentor().instrument(tracer_provider=_tracer)
_phoenix_url = _session.url if _session else "http://localhost:6007"
print(f"Phoenix UI: {_phoenix_url}")

from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

from prompts import SYSTEM_PROMPT

MCP_SERVER_PATH = str(Path(__file__).parent / "mcp_server.py")


async def _build_graph():
    """Load MCP tools and create the agent graph."""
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
    print(f"Loaded {len(tools)} tools from MCP server")

    agent = create_react_agent(
        model=init_chat_model("openai:gpt-4o-mini"),
        tools=tools,
        prompt=SYSTEM_PROMPT,
    )
    return agent


# Load the graph at module level (Studio imports this)
graph = asyncio.run(_build_graph())
