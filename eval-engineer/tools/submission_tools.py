"""
Submission Tools - Tools for running tests and capturing submissions
"""

import json
from langchain_core.tools import tool

from apis import (
    run_submission,
    list_submissions,
    get_submission,
)


@tool
def run_test_submission(agent_name: str, assignment_id: str) -> str:
    """
    Run an agent on a test assignment and capture the submission with traces.

    Args:
        agent_name: The agent to run
        assignment_id: The test to run (e.g., "test_001")
    """
    try:
        submission = run_submission(agent_name, assignment_id)
        return f"Submission captured:\n```json\n{json.dumps(submission, indent=2)}\n```"
    except Exception as e:
        return f"Error running test: {str(e)}"


@tool
def list_test_submissions(agent_name: str, assignment_id: str = None) -> str:
    """
    List submissions for an agent's tests.

    Args:
        agent_name: The agent name
        assignment_id: Optional - filter by specific test
    """
    submissions = list_submissions(agent_name, assignment_id)
    if not submissions:
        return f"No submissions found."

    summary = f"Found {len(submissions)} submissions:\n\n"
    for s in submissions:
        summary += f"- **{s['id']}** (test: {s['assignment_id']}): {str(s.get('output', 'N/A'))[:50]}...\n"
    return summary


@tool
def get_test_submission(agent_name: str, assignment_id: str, submission_id: str) -> str:
    """
    Get details of a specific submission.

    Args:
        agent_name: The agent name
        assignment_id: The test ID
        submission_id: The submission ID
    """
    submission = get_submission(agent_name, assignment_id, submission_id)
    if not submission:
        return f"Submission not found."
    return f"```json\n{json.dumps(submission, indent=2)}\n```"


# Export all tools
__all__ = [
    "run_test_submission",
    "list_test_submissions",
    "get_test_submission",
]
