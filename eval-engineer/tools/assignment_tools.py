"""
Assignment Tools - Tools for creating and managing test assignments
"""

import json
from langchain_core.tools import tool

from apis import (
    create_assignment,
    list_assignments,
    get_assignment,
)


@tool
def create_test_assignment(
    agent_name: str,
    input_text: str,
    test_purpose: str,
    metric: str,
    expected_tool: str = None,
    expected_tool_args_contain: str = None,
    expected_output_contains: str = None,
    complexity: str = "simple",
) -> str:
    """
    Create a test assignment for an agent.

    Args:
        agent_name: The agent to test
        input_text: The test input/query to send to the agent
        test_purpose: WHY this test exists (e.g., "Verify calculator is used for addition")
        metric: Which metric this tests: "tool_selection" | "argument_correctness" | "step_efficiency" | "task_completion"
        expected_tool: Tool that should be called (optional)
        expected_tool_args_contain: String that should appear in tool arguments (optional)
        expected_output_contains: String that should appear in final output (optional)
        complexity: Test complexity: "simple" | "medium" | "complex" | "edge_case"
    """
    tags = [f"metric:{metric}", f"complexity:{complexity}", f"purpose:{test_purpose}"]

    assignment = create_assignment(
        agent_name=agent_name,
        input_text=input_text,
        expected_tool=expected_tool,
        expected_tool_args_contain=expected_tool_args_contain,
        expected_output_contains=expected_output_contains,
        tags=tags,
    )
    return f"Test created:\n```json\n{json.dumps(assignment, indent=2)}\n```"


@tool
def list_test_assignments(agent_name: str) -> str:
    """
    List all test assignments for an agent.

    Args:
        agent_name: The agent name
    """
    assignments = list_assignments(agent_name)
    if not assignments:
        return f"No tests found for '{agent_name}'."

    summary = f"Found {len(assignments)} tests for '{agent_name}':\n\n"
    for a in assignments:
        tags = a.get('tags', [])
        metric = next((t.split(':')[1] for t in tags if t.startswith('metric:')), 'unknown')
        summary += f"- **{a['id']}** [{metric}]: {a['input'][:50]}...\n"
    return summary


@tool
def get_test_assignment(agent_name: str, assignment_id: str) -> str:
    """
    Get details of a specific test assignment.

    Args:
        agent_name: The agent name
        assignment_id: The test ID (e.g., "test_001")
    """
    assignment = get_assignment(agent_name, assignment_id)
    if not assignment:
        return f"Test '{assignment_id}' not found."
    return f"```json\n{json.dumps(assignment, indent=2)}\n```"


# Export all tools
__all__ = [
    "create_test_assignment",
    "list_test_assignments",
    "get_test_assignment",
]
