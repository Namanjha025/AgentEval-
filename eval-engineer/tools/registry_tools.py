"""
Registry Tools - Tools for managing agent registration
"""

import json
from langchain_core.tools import tool

from apis import (
    register_agent,
    list_agents,
    get_agent_config,
    REGISTRY_PATH,
)


@tool
def register_new_agent(
    name: str,
    description: str,
    version: str,
    invocation_type: str,
    invocation_module: str,
    invocation_function: str,
    working_dir: str,
    phoenix_project_name: str,
    tools_json: str,
    evaluation_keywords_csv: str,
    max_steps: int,
    agent_md_content: str,
) -> str:
    """
    Register a new agent for evaluation.

    Args:
        name: Unique identifier (e.g., "calculator-agent")
        description: Short description of what the agent does
        version: Version string (e.g., "1.0")
        invocation_type: "python_function" or "http"
        invocation_module: Python module name (e.g., "agent")
        invocation_function: Function to call (e.g., "agent.invoke")
        working_dir: Absolute path to agent code
        phoenix_project_name: Phoenix project for traces
        tools_json: JSON array of tools, e.g., '[{"name": "calc", "description": "...", "expected_for": "..."}]'
        evaluation_keywords_csv: Comma-separated keywords (e.g., "math,calculate")
        max_steps: Maximum agent steps allowed
        agent_md_content: Full markdown describing the agent
    """
    tools = json.loads(tools_json)
    keywords = [k.strip() for k in evaluation_keywords_csv.split(",")]

    result = register_agent(
        name=name,
        description=description,
        version=version,
        invocation_type=invocation_type,
        invocation_module=invocation_module,
        invocation_function=invocation_function,
        working_dir=working_dir,
        phoenix_project_name=phoenix_project_name,
        tools=tools,
        evaluation_keywords=keywords,
        max_steps=max_steps,
        agent_md_content=agent_md_content,
    )
    return f"Agent '{name}' registered successfully at: {result}"


@tool
def list_registered_agents() -> str:
    """List all agents registered for evaluation."""
    agents = list_agents()
    if not agents:
        return "No agents registered yet."
    return f"Registered agents: {', '.join(agents)}\n\nUse read_file to read their agent.md files at: {REGISTRY_PATH}/[agent-name]/agent.md"


@tool
def get_agent_details(name: str) -> str:
    """
    Get configuration details about a registered agent.
    For full agent.md content, use the read_file tool instead.

    Args:
        name: The agent name to look up
    """
    try:
        config = get_agent_config(name)
        return f"## Configuration\n```json\n{json.dumps(config, indent=2)}\n```\n\nTo read the full agent.md, use: read_file('{REGISTRY_PATH}/{name}/agent.md')"
    except FileNotFoundError:
        return f"Agent '{name}' not found in registry."


# Export all tools
__all__ = [
    "register_new_agent",
    "list_registered_agents",
    "get_agent_details",
]
