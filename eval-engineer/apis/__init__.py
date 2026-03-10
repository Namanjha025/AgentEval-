"""
APIs for Eval Engineer

These modules provide the core data operations for:
- Registry: Agent registration and lookup
- Assignments: Test case management
- Submissions: Running tests and capturing results
- Evaluations: Grading submissions
"""

from .registry import (
    register_agent,
    list_agents,
    get_agent_config,
    get_agent_md,
    REGISTRY_PATH,
)

from .assignments import (
    create_assignment,
    list_assignments,
    get_assignment,
    delete_assignment,
)

from .submissions import (
    run_submission,
    list_submissions,
    get_submission,
)

from .evaluations import (
    evaluate_submission,
    get_evaluation,
    list_evaluations,
    get_agent_report,
)

__all__ = [
    # Registry
    "register_agent",
    "list_agents",
    "get_agent_config",
    "get_agent_md",
    "REGISTRY_PATH",
    # Assignments
    "create_assignment",
    "list_assignments",
    "get_assignment",
    "delete_assignment",
    # Submissions
    "run_submission",
    "list_submissions",
    "get_submission",
    # Evaluations
    "evaluate_submission",
    "get_evaluation",
    "list_evaluations",
    "get_agent_report",
]
