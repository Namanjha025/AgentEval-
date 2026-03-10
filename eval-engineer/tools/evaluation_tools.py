"""
Evaluation Tools - Tools for grading submissions and generating reports
"""

import json
from langchain_core.tools import tool

from apis import (
    evaluate_submission,
    get_evaluation,
    list_evaluations,
    get_agent_report,
)


@tool
def evaluate_test_submission(agent_name: str, assignment_id: str, submission_id: str) -> str:
    """
    Evaluate a submission against its test criteria.

    Args:
        agent_name: The agent name
        assignment_id: The test ID
        submission_id: The submission ID to evaluate
    """
    try:
        evaluation = evaluate_submission(agent_name, assignment_id, submission_id)
        return f"Evaluation complete:\n```json\n{json.dumps(evaluation, indent=2)}\n```"
    except Exception as e:
        return f"Error evaluating: {str(e)}"


@tool
def get_evaluation_result(agent_name: str, assignment_id: str, submission_id: str) -> str:
    """
    Get the evaluation result for a submission.

    Args:
        agent_name: The agent name
        assignment_id: The test ID
        submission_id: The submission ID
    """
    evaluation = get_evaluation(agent_name, assignment_id, submission_id)
    if not evaluation:
        return f"Evaluation not found. Run evaluate_test_submission first."
    return f"```json\n{json.dumps(evaluation, indent=2)}\n```"


@tool
def list_evaluation_results(agent_name: str) -> str:
    """
    List all evaluation results for an agent.

    Args:
        agent_name: The agent name
    """
    evaluations = list_evaluations(agent_name)
    if not evaluations:
        return f"No evaluations found for '{agent_name}'."

    passed = sum(1 for e in evaluations if e.get('pass', False))
    summary = f"Found {len(evaluations)} evaluations ({passed} passed, {len(evaluations) - passed} failed):\n\n"
    for e in evaluations:
        status = "PASS" if e.get('pass') else "FAIL"
        summary += f"- [{status}] **{e['submission_id']}**: Score {e.get('score', 0)}%\n"
    return summary


@tool
def generate_agent_report(agent_name: str) -> str:
    """
    Generate a comprehensive evaluation report for an agent.

    Args:
        agent_name: The agent name
    """
    report = get_agent_report(agent_name)

    summary = report.get('summary', {})
    output = f"""
# Evaluation Report: {agent_name}

## Summary
| Metric | Value |
|--------|-------|
| Total Tests | {summary.get('total_assignments', 0)} |
| Evaluations Run | {summary.get('total_evaluations', 0)} |
| Passed | {summary.get('passed', 0)} |
| Failed | {summary.get('failed', 0)} |
| Pass Rate | {summary.get('pass_rate', 0):.1f}% |
| Average Score | {summary.get('average_score', 0):.1f}% |

## Detailed Results
"""

    for eval in report.get('evaluations', []):
        status = "PASS" if eval.get('pass') else "FAIL"
        output += f"\n### {eval['submission_id']} - {status}\n"
        output += f"- **Score**: {eval.get('score', 0)}%\n"
        output += f"- **Feedback**: {eval.get('feedback', 'N/A')}\n"

        # Show individual results
        results = eval.get('results', {})
        if results:
            output += "- **Details**:\n"
            for check, result in results.items():
                check_status = "PASS" if result.get('pass') else "FAIL"
                output += f"  - {check}: {check_status}\n"

    return output


# Export all tools
__all__ = [
    "evaluate_test_submission",
    "get_evaluation_result",
    "list_evaluation_results",
    "generate_agent_report",
]
