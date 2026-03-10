import yaml
import sys
import importlib.util
from pathlib import Path
from datetime import datetime
from typing import Optional

SUBMISSIONS_PATH = Path(__file__).parent.parent / "data" / "submissions"
REGISTRY_PATH = Path(__file__).parent.parent / "data" / "registry"


def run_submission(
    agent_name: str,
    assignment_id: str,
    trace_id: Optional[str] = None,
) -> dict:
    """
    Run an agent on an assignment and capture the submission.

    Args:
        agent_name: The agent to run
        assignment_id: The assignment to run (e.g., "test_001")
        trace_id: Optional Phoenix trace ID (if already captured)

    Returns:
        The submission dict with trace info
    """
    from .assignments import get_assignment
    from .registry import get_agent_config

    # Load assignment
    assignment = get_assignment(agent_name, assignment_id)
    if not assignment:
        raise ValueError(f"Assignment {assignment_id} not found for {agent_name}")

    # Load agent config
    config = get_agent_config(agent_name)
    if not config:
        raise ValueError(f"Agent {agent_name} not found in registry")

    # Create submission folder
    submission_folder = SUBMISSIONS_PATH / agent_name / assignment_id
    submission_folder.mkdir(parents=True, exist_ok=True)

    # Generate submission ID
    existing = list(submission_folder.glob("submission_*.yaml"))
    next_num = len(existing) + 1
    submission_id = f"submission_{next_num:03d}"

    # Run the agent
    input_text = assignment["input"]
    output, trace_info = _invoke_agent(config, input_text)

    # Build submission
    submission = {
        "id": submission_id,
        "assignment_id": assignment_id,
        "agent": agent_name,
        "timestamp": datetime.now().isoformat(),
        "input": input_text,
        "output": output,
        "trace": trace_info,
    }

    # Write to file
    submission_path = submission_folder / f"{submission_id}.yaml"
    with open(submission_path, "w") as f:
        yaml.dump(submission, f, default_flow_style=False, sort_keys=False)

    return submission


def _invoke_agent(config: dict, input_text: str) -> tuple[str, dict]:
    """
    Invoke an agent based on its config.

    Returns:
        Tuple of (output_text, trace_info)
    """
    invocation = config["invocation"]
    inv_type = invocation["type"]

    if inv_type == "python_function":
        return _invoke_python_agent(invocation, input_text)
    elif inv_type == "http":
        return _invoke_http_agent(invocation, input_text)
    else:
        raise ValueError(f"Unknown invocation type: {inv_type}")


def _invoke_python_agent(invocation: dict, input_text: str) -> tuple[str, dict]:
    """Invoke a Python-based agent."""
    working_dir = invocation["working_dir"]
    module_name = invocation["module"]
    function_name = invocation["function"]

    # Add working dir to path
    if working_dir not in sys.path:
        sys.path.insert(0, working_dir)

    # Import the module
    module_path = Path(working_dir) / f"{module_name}.py"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Get the agent and invoke
    agent = getattr(module, module_name)
    invoke_func = getattr(agent, "invoke")

    # Import HumanMessage for LangChain agents
    from langchain.messages import HumanMessage

    response = invoke_func({"messages": [HumanMessage(content=input_text)]})

    # Extract output (handle different response formats)
    if isinstance(response, dict):
        output = response.get("output", str(response))
    else:
        output = str(response)

    # Trace info (would be populated from Phoenix in real implementation)
    trace_info = {
        "phoenix_project": "default",
        "captured": True,
        "note": "Query Phoenix for full trace details",
    }

    return output, trace_info


def _invoke_http_agent(invocation: dict, input_text: str) -> tuple[str, dict]:
    """Invoke an HTTP-based agent."""
    import requests

    endpoint = invocation.get("endpoint")
    response = requests.post(endpoint, json={"input": input_text})
    data = response.json()

    return data.get("output", ""), data.get("trace", {})


def list_submissions(agent_name: str, assignment_id: Optional[str] = None) -> list[dict]:
    """
    List submissions for an agent, optionally filtered by assignment.

    Args:
        agent_name: The agent name
        assignment_id: Optional assignment to filter by

    Returns:
        List of submission dicts
    """
    agent_folder = SUBMISSIONS_PATH / agent_name
    if not agent_folder.exists():
        return []

    submissions = []

    if assignment_id:
        # List submissions for specific assignment
        assignment_folder = agent_folder / assignment_id
        if assignment_folder.exists():
            for f in sorted(assignment_folder.glob("submission_*.yaml")):
                with open(f, "r") as file:
                    submissions.append(yaml.safe_load(file))
    else:
        # List all submissions for agent
        for assignment_folder in agent_folder.iterdir():
            if assignment_folder.is_dir():
                for f in sorted(assignment_folder.glob("submission_*.yaml")):
                    with open(f, "r") as file:
                        submissions.append(yaml.safe_load(file))

    return submissions


def get_submission(agent_name: str, assignment_id: str, submission_id: str) -> Optional[dict]:
    """
    Get a specific submission.

    Args:
        agent_name: The agent name
        assignment_id: The assignment ID
        submission_id: The submission ID

    Returns:
        Submission dict or None if not found
    """
    submission_path = SUBMISSIONS_PATH / agent_name / assignment_id / f"{submission_id}.yaml"
    if not submission_path.exists():
        return None

    with open(submission_path, "r") as f:
        return yaml.safe_load(f)


if __name__ == "__main__":
    print("Submissions API ready")
    print("Existing submissions:", list_submissions("test-agent"))
