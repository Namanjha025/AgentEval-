import os
import yaml
from pathlib import Path

REGISTRY_PATH = Path(__file__).parent.parent / "data" / "registry"


def register_agent(
    name: str,
    description: str,
    version: str,
    invocation_type: str,
    invocation_module: str,
    invocation_function: str,
    working_dir: str,
    phoenix_project_name: str,
    tools: list[dict],
    evaluation_keywords: list[str],
    max_steps: int,
    agent_md_content: str,
) -> str:
    """
    Register an agent with the Eval Engineer.

    Creates a folder in the registry with agent.md and config.yaml.

    Args:
        name: Unique agent identifier (e.g., "calculator-agent")
        description: Short description of the agent
        version: Version string (e.g., "1.0")
        invocation_type: How to call the agent ("python_function" | "http" | "cli")
        invocation_module: Python module path
        invocation_function: Function to invoke
        working_dir: Path to agent code directory
        phoenix_project_name: Phoenix project name for traces
        tools: List of tool dicts with name, description, expected_for
        evaluation_keywords: Keywords that should trigger tool use
        max_steps: Maximum allowed agent steps
        agent_md_content: Full markdown content for agent.md

    Returns:
        Path to the registered agent folder
    """
    # Create agent folder
    agent_folder = REGISTRY_PATH / name
    agent_folder.mkdir(parents=True, exist_ok=True)

    # Build config.yaml content
    config = {
        "name": name,
        "description": description,
        "version": version,
        "invocation": {
            "type": invocation_type,
            "module": invocation_module,
            "function": invocation_function,
            "working_dir": working_dir,
        },
        "phoenix": {
            "project_name": phoenix_project_name,
        },
        "tools": tools,
        "evaluation": {
            "must_use_tool_for": evaluation_keywords,
            "max_steps": max_steps,
        },
    }

    # Write config.yaml
    config_path = agent_folder / "config.yaml"
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    # Write agent.md
    agent_md_path = agent_folder / "agent.md"
    with open(agent_md_path, "w") as f:
        f.write(agent_md_content)

    print(f"Agent '{name}' registered at: {agent_folder}")
    return str(agent_folder)


def list_agents() -> list[str]:
    """List all registered agents."""
    if not REGISTRY_PATH.exists():
        return []
    return [f.name for f in REGISTRY_PATH.iterdir() if f.is_dir()]


def get_agent_config(name: str) -> dict:
    """Load an agent's config.yaml."""
    config_path = REGISTRY_PATH / name / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def get_agent_md(name: str) -> str:
    """Load an agent's agent.md content."""
    agent_md_path = REGISTRY_PATH / name / "agent.md"
    with open(agent_md_path, "r") as f:
        return f.read()


if __name__ == "__main__":
    # Example usage
    print("Registered agents:", list_agents())
