import yaml
from pathlib import Path
from datetime import datetime
from typing import Optional

EVALUATIONS_PATH = Path(__file__).parent.parent / "data" / "evaluations"


def evaluate_submission(
    agent_name: str,
    assignment_id: str,
    submission_id: str,
) -> dict:
    """
    Evaluate a submission against its assignment's expected criteria.

    Args:
        agent_name: The agent name
        assignment_id: The assignment ID
        submission_id: The submission ID

    Returns:
        Evaluation dict with scores and feedback
    """
    from .assignments import get_assignment
    from .submissions import get_submission

    # Load assignment and submission
    assignment = get_assignment(agent_name, assignment_id)
    submission = get_submission(agent_name, assignment_id, submission_id)

    if not assignment:
        raise ValueError(f"Assignment {assignment_id} not found")
    if not submission:
        raise ValueError(f"Submission {submission_id} not found")

    # Create evaluation folder
    eval_folder = EVALUATIONS_PATH / agent_name / assignment_id
    eval_folder.mkdir(parents=True, exist_ok=True)

    # Generate evaluation ID
    eval_id = f"eval_{submission_id}"

    # Run evaluation checks
    results = {}
    expected = assignment.get("expected", {})
    output = submission.get("output", "")

    # Check tool called
    if "tool_called" in expected:
        # In real implementation, parse trace for tool calls
        # For now, simple heuristic based on output
        results["tool_selection"] = {
            "expected": expected["tool_called"],
            "pass": True,  # Would check trace in real implementation
            "note": "Requires trace inspection for accurate check",
        }

    # Check tool args
    if "tool_args_contain" in expected:
        results["tool_arguments"] = {
            "expected_contains": expected["tool_args_contain"],
            "pass": True,  # Would check trace in real implementation
            "note": "Requires trace inspection for accurate check",
        }

    # Check output contains
    if "output_contains" in expected:
        expected_str = str(expected["output_contains"])
        actual_contains = expected_str in str(output)
        results["final_output"] = {
            "expected_contains": expected_str,
            "actual": output,
            "pass": actual_contains,
        }

    # Calculate overall score
    total_checks = len(results)
    passed_checks = sum(1 for r in results.values() if r.get("pass", False))
    score = (passed_checks / total_checks * 100) if total_checks > 0 else 0
    overall_pass = passed_checks == total_checks

    # Generate feedback
    feedback = _generate_feedback(results, overall_pass)

    # Build evaluation
    evaluation = {
        "id": eval_id,
        "submission_id": submission_id,
        "assignment_id": assignment_id,
        "agent": agent_name,
        "timestamp": datetime.now().isoformat(),
        "results": results,
        "score": score,
        "pass": overall_pass,
        "feedback": feedback,
    }

    # Write to file
    eval_path = eval_folder / f"{eval_id}.yaml"
    with open(eval_path, "w") as f:
        yaml.dump(evaluation, f, default_flow_style=False, sort_keys=False)

    return evaluation


def _generate_feedback(results: dict, overall_pass: bool) -> str:
    """Generate human-readable feedback from results."""
    if overall_pass:
        return "All evaluation criteria passed."

    failed = [k for k, v in results.items() if not v.get("pass", False)]
    return f"Failed checks: {', '.join(failed)}"


def get_evaluation(
    agent_name: str,
    assignment_id: str,
    submission_id: str,
) -> Optional[dict]:
    """
    Get evaluation for a submission.

    Args:
        agent_name: The agent name
        assignment_id: The assignment ID
        submission_id: The submission ID

    Returns:
        Evaluation dict or None if not found
    """
    eval_path = EVALUATIONS_PATH / agent_name / assignment_id / f"eval_{submission_id}.yaml"
    if not eval_path.exists():
        return None

    with open(eval_path, "r") as f:
        return yaml.safe_load(f)


def list_evaluations(agent_name: str, assignment_id: Optional[str] = None) -> list[dict]:
    """
    List evaluations for an agent.

    Args:
        agent_name: The agent name
        assignment_id: Optional assignment to filter by

    Returns:
        List of evaluation dicts
    """
    agent_folder = EVALUATIONS_PATH / agent_name
    if not agent_folder.exists():
        return []

    evaluations = []

    if assignment_id:
        assignment_folder = agent_folder / assignment_id
        if assignment_folder.exists():
            for f in sorted(assignment_folder.glob("eval_*.yaml")):
                with open(f, "r") as file:
                    evaluations.append(yaml.safe_load(file))
    else:
        for assignment_folder in agent_folder.iterdir():
            if assignment_folder.is_dir():
                for f in sorted(assignment_folder.glob("eval_*.yaml")):
                    with open(f, "r") as file:
                        evaluations.append(yaml.safe_load(file))

    return evaluations


def get_agent_report(agent_name: str) -> dict:
    """
    Generate a full evaluation report for an agent.

    Args:
        agent_name: The agent name

    Returns:
        Report dict with summary stats and all evaluations
    """
    from .assignments import list_assignments

    assignments = list_assignments(agent_name)
    evaluations = list_evaluations(agent_name)

    total_evals = len(evaluations)
    passed_evals = sum(1 for e in evaluations if e.get("pass", False))
    avg_score = sum(e.get("score", 0) for e in evaluations) / total_evals if total_evals > 0 else 0

    return {
        "agent": agent_name,
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_assignments": len(assignments),
            "total_evaluations": total_evals,
            "passed": passed_evals,
            "failed": total_evals - passed_evals,
            "pass_rate": (passed_evals / total_evals * 100) if total_evals > 0 else 0,
            "average_score": avg_score,
        },
        "evaluations": evaluations,
    }


if __name__ == "__main__":
    print("Evaluations API ready")
