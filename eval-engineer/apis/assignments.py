import os
import yaml
from pathlib import Path
from datetime import datetime
from typing import Optional

ASSIGNMENTS_PATH = Path(__file__).parent.parent / "data" / "assignments"


def create_assignment(
    agent_name: str,
    input_text: str,
    expected_tool: Optional[str] = None,
    expected_tool_args_contain: Optional[str] = None,
    expected_output_contains: Optional[str] = None,
    tags: Optional[list[str]] = None,
) -> dict:
    """
    Create a new test assignment for an agent.

    Args:
        agent_name: The agent to create the test for
        input_text: The test input/question
        expected_tool: Tool that should be called (optional)
        expected_tool_args_contain: String that should be in tool args (optional)
        expected_output_contains: String that should be in final output (optional)
        tags: List of tags for categorization (optional)

    Returns:
        The created assignment dict
    """
    # Create agent's assignments folder
    agent_folder = ASSIGNMENTS_PATH / agent_name
    agent_folder.mkdir(parents=True, exist_ok=True)

    # Generate assignment ID
    existing = list(agent_folder.glob("test_*.yaml"))
    next_num = len(existing) + 1
    assignment_id = f"test_{next_num:03d}"

    # Build assignment
    assignment = {
        "id": assignment_id,
        "agent": agent_name,
        "created_at": datetime.now().isoformat(),
        "input": input_text,
        "expected": {},
        "tags": tags or [],
    }

    if expected_tool:
        assignment["expected"]["tool_called"] = expected_tool
    if expected_tool_args_contain:
        assignment["expected"]["tool_args_contain"] = expected_tool_args_contain
    if expected_output_contains:
        assignment["expected"]["output_contains"] = expected_output_contains

    # Write to file
    assignment_path = agent_folder / f"{assignment_id}.yaml"
    with open(assignment_path, "w") as f:
        yaml.dump(assignment, f, default_flow_style=False, sort_keys=False)

    return assignment


def list_assignments(agent_name: str) -> list[dict]:
    """
    List all assignments for an agent.

    Args:
        agent_name: The agent to list assignments for

    Returns:
        List of assignment dicts
    """
    agent_folder = ASSIGNMENTS_PATH / agent_name
    if not agent_folder.exists():
        return []

    assignments = []
    for f in sorted(agent_folder.glob("test_*.yaml")):
        with open(f, "r") as file:
            assignments.append(yaml.safe_load(file))

    return assignments


def get_assignment(agent_name: str, assignment_id: str) -> Optional[dict]:
    """
    Get a specific assignment.

    Args:
        agent_name: The agent name
        assignment_id: The assignment ID (e.g., "test_001")

    Returns:
        Assignment dict or None if not found
    """
    assignment_path = ASSIGNMENTS_PATH / agent_name / f"{assignment_id}.yaml"
    if not assignment_path.exists():
        return None

    with open(assignment_path, "r") as f:
        return yaml.safe_load(f)


def delete_assignment(agent_name: str, assignment_id: str) -> bool:
    """
    Delete an assignment.

    Args:
        agent_name: The agent name
        assignment_id: The assignment ID

    Returns:
        True if deleted, False if not found
    """
    assignment_path = ASSIGNMENTS_PATH / agent_name / f"{assignment_id}.yaml"
    if not assignment_path.exists():
        return False

    os.remove(assignment_path)
    return True


if __name__ == "__main__":
    # Test
    assignment = create_assignment(
        agent_name="test-agent",
        input_text="What is 2 + 2?",
        expected_tool="calculator",
        expected_tool_args_contain="2 + 2",
        expected_output_contains="4",
        tags=["arithmetic", "addition"],
    )
    print("Created:", assignment)
    print("All assignments:", list_assignments("test-agent"))
