"""
Tools for Eval Engineer

All tools are organized by category:
- Registry: Agent registration and lookup
- Assignment: Test case management
- Submission: Running tests and capturing results
- Evaluation: Grading and reporting
- Invocation: Calling agents via HTTP
- Phoenix: Trace analysis
"""

from .registry_tools import (
    register_new_agent,
    list_registered_agents,
    get_agent_details,
)

from .assignment_tools import (
    create_test_assignment,
    list_test_assignments,
    get_test_assignment,
)

from .submission_tools import (
    run_test_submission,
    list_test_submissions,
    get_test_submission,
)

from .evaluation_tools import (
    evaluate_test_submission,
    get_evaluation_result,
    list_evaluation_results,
    generate_agent_report,
)

from .invocation_tools import (
    invoke_endpoint,
)

from .phoenix_tools import (
    get_trace_details,
)


# All tools as a list for easy importing
ALL_TOOLS = [
    # Registry
    register_new_agent,
    list_registered_agents,
    get_agent_details,
    # Invocation
    invoke_endpoint,
    # Assignments
    create_test_assignment,
    list_test_assignments,
    get_test_assignment,
    # Submissions
    run_test_submission,
    list_test_submissions,
    get_test_submission,
    # Evaluations
    evaluate_test_submission,
    get_evaluation_result,
    list_evaluation_results,
    generate_agent_report,
    # Phoenix
    get_trace_details,
]


__all__ = [
    # Registry
    "register_new_agent",
    "list_registered_agents",
    "get_agent_details",
    # Invocation
    "invoke_endpoint",
    # Assignments
    "create_test_assignment",
    "list_test_assignments",
    "get_test_assignment",
    # Submissions
    "run_test_submission",
    "list_test_submissions",
    "get_test_submission",
    # Evaluations
    "evaluate_test_submission",
    "get_evaluation_result",
    "list_evaluation_results",
    "generate_agent_report",
    # Phoenix
    "get_trace_details",
    # All tools list
    "ALL_TOOLS",
]
