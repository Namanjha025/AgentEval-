"""
Eval Engineer MCP Server

Exposes evaluation tools via MCP protocol.
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import requests
import phoenix as px

import db

# Create MCP server
mcp = FastMCP("Eval Engineer", json_response=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def _get_trace_id_from_phoenix(project_name: str = "default") -> str:
    """Get the most recent trace_id from Phoenix."""
    client = px.Client()
    spans_df = client.get_spans_dataframe(project_name=project_name)
    if spans_df is None or len(spans_df) == 0:
        return None
    return spans_df.iloc[0]['context.trace_id']


# ============================================================
# REGISTRATION TOOLS
# ============================================================

@mcp.tool()
def register_agent(
    name: str,
    endpoint_url: str,
    description: str,
    eval_instructions: str,
) -> str:
    """
    Register a new agent for evaluation.

    Args:
        name: Unique name for the agent (e.g., "calculator-agent")
        endpoint_url: The agent's invoke endpoint (e.g., "http://localhost:8002/invoke")
        description: What the agent does (can be long/detailed)
        eval_instructions: Free-form instructions on how to evaluate this agent

    Returns:
        JSON with agent_id and registration info
    """
    try:
        result = db.register_agent(name, endpoint_url, description, eval_instructions)
        return json.dumps(result, indent=2)
    except ValueError as e:
        return json.dumps({"error": str(e)})


@mcp.tool()
def get_agent(name: str) -> str:
    """
    Get a registered agent's details.

    Args:
        name: The agent name

    Returns:
        JSON with agent details including description and eval_instructions
    """
    agent = db.get_agent(name)
    if not agent:
        return json.dumps({"error": f"Agent '{name}' not found"})
    return json.dumps(agent, indent=2)


@mcp.tool()
def list_agents() -> str:
    """
    List all registered agents.

    Returns:
        JSON array of agents (id, name, endpoint_url, created_at)
    """
    agents = db.list_agents()
    return json.dumps({"agents": agents, "total": len(agents)}, indent=2)


# ============================================================
# JOB DESCRIPTION (JD) TOOLS
# ============================================================

@mcp.tool()
def create_job(title: str, description: str) -> str:
    """
    Create a job description (from the boss). This is the "role" agents will be evaluated against.

    Args:
        title: Short title for the job (e.g., "Calculator Agent - Math Support")
        description: Full job description: what the agent should do, skills expected, success criteria

    Returns:
        JSON with job_id, title, description
    """
    result = db.create_job(title, description)
    return json.dumps(result, indent=2)


@mcp.tool()
def get_job(job_id: int) -> str:
    """Get a job description by ID. Returns JSON with title, description."""
    job = db.get_job(job_id)
    if not job:
        return json.dumps({"error": f"Job {job_id} not found"})
    return json.dumps(job, indent=2)


@mcp.tool()
def list_jobs() -> str:
    """List all job descriptions. Returns JSON array of jobs."""
    jobs = db.list_jobs()
    return json.dumps({"jobs": jobs, "total": len(jobs)}, indent=2)


# ============================================================
# TEST PLAN TOOLS
# ============================================================

@mcp.tool()
def create_test_plan(job_id: int, agent_id: int, name: str) -> str:
    """
    Create a test plan (eval plan) for evaluating an agent against a job.
    After creating, add module specs with add_plan_module, then call instantiate_plan to create real modules.

    Args:
        job_id: The job description ID (from create_job / list_jobs)
        agent_id: The agent to evaluate (from list_agents)
        name: Name for this plan (e.g., "Calculator Eval v1")

    Returns:
        JSON with test_plan_id, job_id, agent_id, name
    """
    result = db.create_test_plan(job_id, agent_id, name)
    return json.dumps(result, indent=2)


@mcp.tool()
def get_test_plan(test_plan_id: int) -> str:
    """Get a test plan by ID. Returns JSON with job_id, agent_id, name, etc."""
    plan = db.get_test_plan(test_plan_id)
    if not plan:
        return json.dumps({"error": f"Test plan {test_plan_id} not found"})
    return json.dumps(plan, indent=2)


@mcp.tool()
def list_test_plans(agent_id: int = None, job_id: int = None) -> str:
    """
    List test plans. Optionally filter by agent_id or job_id (pass one or neither).

    Returns:
        JSON array of test plans
    """
    plans = db.list_test_plans(agent_id=agent_id, job_id=job_id)
    return json.dumps({"test_plans": plans, "total": len(plans)}, indent=2)


@mcp.tool()
def add_plan_module(test_plan_id: int, title: str, description: str = "", grading_criteria: str = "") -> str:
    """
    Add a module spec to a test plan (blueprint for one module). E.g. "Basic Arithmetic", "Edge Cases".

    Args:
        test_plan_id: The test plan ID
        title: Module title
        description: What this module tests
        grading_criteria: How to grade tests in this module (the rubric). E.g. "Check that calculator tool is called with the correct expression. Fail if wrong tool or no tool used."

    Returns:
        JSON with plan_module_id, test_plan_id, title, description, grading_criteria
    """
    result = db.add_plan_module(test_plan_id, title, description, grading_criteria)
    return json.dumps(result, indent=2)


@mcp.tool()
def list_plan_modules(test_plan_id: int) -> str:
    """List all module specs in a test plan. Returns JSON array of plan_modules."""
    modules = db.list_plan_modules(test_plan_id)
    return json.dumps({"plan_modules": modules, "total": len(modules)}, indent=2)


@mcp.tool()
def instantiate_plan(test_plan_id: int) -> str:
    """
    Create real modules under the plan's agent from the plan's module specs.
    Call this after creating a test plan and adding plan modules. Then add test cases to each module.

    Args:
        test_plan_id: The test plan ID

    Returns:
        JSON with created_module_ids
    """
    result = db.instantiate_plan(test_plan_id)
    return json.dumps(result, indent=2)


# ============================================================
# MODULE TOOLS
# ============================================================

@mcp.tool()
def create_module(agent_id: int, title: str, description: str, grading_criteria: str = "") -> str:
    """
    Create a new test module for an agent.

    Args:
        agent_id: The agent's ID (from register_agent or list_agents)
        title: Module title (e.g., "Arithmetic Operations", "Edge Cases")
        description: What this module tests
        grading_criteria: How to grade tests in this module (the rubric)

    Returns:
        JSON with module_id and details
    """
    result = db.create_module(agent_id, title, description, grading_criteria)
    return json.dumps(result, indent=2)


@mcp.tool()
def list_modules(agent_id: int) -> str:
    """
    List all modules for an agent.

    Args:
        agent_id: The agent's ID

    Returns:
        JSON array of modules
    """
    modules = db.list_modules(agent_id)
    return json.dumps({"modules": modules, "total": len(modules)}, indent=2)


@mcp.tool()
def get_module(module_id: int) -> str:
    """
    Get a module's details.

    Args:
        module_id: The module ID

    Returns:
        JSON with module details
    """
    module = db.get_module(module_id)
    if not module:
        return json.dumps({"error": f"Module {module_id} not found"})
    return json.dumps(module, indent=2)


# ============================================================
# TEST CASE TOOLS
# ============================================================

@mcp.tool()
def create_test_case(module_id: int, input_text: str, expected_behavior: str) -> str:
    """
    Create a new test case in a module.

    Args:
        module_id: The module ID to add this test to
        input_text: The input/query to send to the agent
        expected_behavior: Description of what the agent should do

    Returns:
        JSON with test_id and details
    """
    result = db.create_test_case(module_id, input_text, expected_behavior)
    return json.dumps(result, indent=2)


@mcp.tool()
def list_test_cases(module_id: int) -> str:
    """
    List all test cases in a module.

    Args:
        module_id: The module ID

    Returns:
        JSON array of test cases
    """
    tests = db.list_test_cases(module_id)
    return json.dumps({"test_cases": tests, "total": len(tests)}, indent=2)


@mcp.tool()
def get_test_case(test_id: int) -> str:
    """
    Get a test case's details.

    Args:
        test_id: The test case ID

    Returns:
        JSON with test case details
    """
    test = db.get_test_case(test_id)
    if not test:
        return json.dumps({"error": f"Test case {test_id} not found"})
    return json.dumps(test, indent=2)


@mcp.tool()
def list_all_tests_for_agent(agent_id: int) -> str:
    """
    List all test cases across all modules for an agent.

    Args:
        agent_id: The agent's ID

    Returns:
        JSON array of all test cases with module info
    """
    tests = db.list_all_test_cases_for_agent(agent_id)
    return json.dumps({"test_cases": tests, "total": len(tests)}, indent=2)


# ============================================================
# SUBMISSION TOOLS
# ============================================================

@mcp.tool()
def run_test_case(test_case_id: int) -> str:
    """
    Run a test case: invoke the agent and save the submission.

    This will:
    1. Get the test case details
    2. Find the agent's endpoint
    3. Invoke the agent with the test input
    4. Capture the trace from Phoenix
    5. Save everything as a submission

    Args:
        test_case_id: The test case ID to run

    Returns:
        JSON with submission details including output and trace
    """
    # Get test case
    test_case = db.get_test_case(test_case_id)
    if not test_case:
        return json.dumps({"error": f"Test case {test_case_id} not found"})

    # Get agent for this test case
    agent = db.get_agent_for_test_case(test_case_id)
    if not agent:
        return json.dumps({"error": "Could not find agent for this test case"})

    endpoint_url = agent['endpoint_url']
    input_text = test_case['input']
    expected_behavior = test_case['expected_behavior']

    # Invoke the agent
    payload = {"messages": [{"role": "user", "content": input_text}]}

    try:
        response = requests.post(endpoint_url, json=payload, timeout=60)

        if not response.ok:
            return json.dumps({
                "error": f"Agent returned error: {response.status_code} - {response.text}"
            })

        result = response.json()
        actual_output = result.get("output", str(result))

        trace_info = result.get("trace_info", {})
        phoenix_project = trace_info.get("phoenix_project", "default")

    except requests.exceptions.ConnectionError:
        return json.dumps({
            "error": f"Could not connect to agent at {endpoint_url}. Is the agent running?"
        })
    except Exception as e:
        return json.dumps({"error": f"Error invoking agent: {str(e)}"})

    # Wait for trace to be available
    time.sleep(0.5)

    # Get trace_id
    trace_id = _get_trace_id_from_phoenix(phoenix_project)

    # Get trace details
    trace_details = {}
    if trace_id:
        try:
            client = px.Client()
            spans_df = client.get_spans_dataframe(project_name=phoenix_project)
            trace_spans = spans_df[spans_df['context.trace_id'] == trace_id]

            tool_calls = []
            for idx, row in trace_spans.iterrows():
                if row.get('span_kind') == 'TOOL':
                    input_val = row.get('attributes.input.value')
                    output_val = row.get('attributes.output.value')
                    tool_calls.append({
                        "tool_name": row.get('name', 'unknown'),
                        "arguments": input_val if input_val is not None and str(input_val) != 'nan' else None,
                        "output": str(output_val) if output_val is not None and str(output_val) != 'nan' else None
                    })

            trace_details = {
                "trace_id": trace_id,
                "phoenix_project": phoenix_project,
                "tool_calls": tool_calls
            }
        except Exception as e:
            trace_details = {"error": str(e)}

    # Save submission
    submission = db.create_submission(
        test_case_id=test_case_id,
        input_text=input_text,
        expected_behavior=expected_behavior,
        actual_output=actual_output,
        trace_id=trace_id or "",
        trace_details=json.dumps(trace_details)
    )

    # Add trace details to response
    submission["trace_details"] = trace_details

    return json.dumps(submission, indent=2)


@mcp.tool()
def get_submission(submission_id: int) -> str:
    """
    Get a submission's details.

    Args:
        submission_id: The submission ID

    Returns:
        JSON with submission details (input, expected, actual, trace)
    """
    submission = db.get_submission(submission_id)
    if not submission:
        return json.dumps({"error": f"Submission {submission_id} not found"})

    # Parse trace_details back to dict
    if submission.get('trace_details'):
        try:
            submission['trace_details'] = json.loads(submission['trace_details'])
        except:
            pass

    return json.dumps(submission, indent=2)


@mcp.tool()
def list_submissions_for_test(test_case_id: int) -> str:
    """
    List all submissions for a test case.

    Args:
        test_case_id: The test case ID

    Returns:
        JSON array of submissions
    """
    submissions = db.list_submissions_for_test(test_case_id)
    return json.dumps({"submissions": submissions, "total": len(submissions)}, indent=2)


@mcp.tool()
def list_submissions_for_agent(agent_id: int) -> str:
    """
    List all submissions for an agent (across all test cases).

    Args:
        agent_id: The agent ID

    Returns:
        JSON array of submissions with module and test info
    """
    submissions = db.list_submissions_for_agent(agent_id)
    return json.dumps({"submissions": submissions, "total": len(submissions)}, indent=2)


# ============================================================
# GRADING TOOLS
# ============================================================

@mcp.tool()
def grade_submission(submission_id: int, result: str, feedback: str) -> str:
    """
    Grade a submission (pass or fail with feedback).

    Args:
        submission_id: The submission ID to grade
        result: "pass" or "fail"
        feedback: Explanation of why it passed/failed

    Returns:
        JSON with grade details
    """
    if result not in ("pass", "fail"):
        return json.dumps({"error": "Result must be 'pass' or 'fail'"})

    grade = db.create_grade(submission_id, result, feedback)
    return json.dumps(grade, indent=2)


@mcp.tool()
def get_grade(grade_id: int) -> str:
    """
    Get a grade's details.

    Args:
        grade_id: The grade ID

    Returns:
        JSON with grade details
    """
    grade = db.get_grade(grade_id)
    if not grade:
        return json.dumps({"error": f"Grade {grade_id} not found"})
    return json.dumps(grade, indent=2)


@mcp.tool()
def get_submission_grade(submission_id: int) -> str:
    """
    Get the latest grade for a submission.

    Args:
        submission_id: The submission ID

    Returns:
        JSON with the most recent grade
    """
    grade = db.get_latest_grade_for_submission(submission_id)
    if not grade:
        return json.dumps({"error": f"No grade found for submission {submission_id}"})
    return json.dumps(grade, indent=2)


@mcp.tool()
def list_grades_for_agent(agent_id: int) -> str:
    """
    List all grades for an agent with test and submission info.

    Args:
        agent_id: The agent ID

    Returns:
        JSON array of grades with context
    """
    grades = db.list_grades_for_agent(agent_id)
    return json.dumps({"grades": grades, "total": len(grades)}, indent=2)


@mcp.tool()
def get_agent_summary(agent_id: int) -> str:
    """
    Get pass/fail summary for an agent.

    Args:
        agent_id: The agent ID

    Returns:
        JSON with pass count, fail count, total, and pass rate
    """
    summary = db.get_agent_grade_summary(agent_id)
    return json.dumps(summary, indent=2)


# ============================================================
# REPORT TOOLS
# ============================================================

@mcp.tool()
def generate_module_report(module_id: int) -> str:
    """
    Generate a detailed report for a module.

    Includes all test cases, their submissions, grades, and pass/fail stats.

    Args:
        module_id: The module ID

    Returns:
        JSON with module info, summary stats, and all test results
    """
    report = db.get_module_report(module_id)
    return json.dumps(report, indent=2)


@mcp.tool()
def generate_agent_report(agent_id: int) -> str:
    """
    Generate a comprehensive evaluation report for an agent.

    Includes:
    - Overall pass/fail summary
    - Per-module breakdown
    - List of failed tests with feedback
    - List of passed tests

    Use this to get the final evaluation dashboard.

    Args:
        agent_id: The agent ID

    Returns:
        JSON with full evaluation report
    """
    report = db.get_agent_report(agent_id)
    if not report:
        return json.dumps({"error": f"Agent {agent_id} not found"})
    return json.dumps(report, indent=2)


# ============================================================
# INVOCATION TOOLS
# ============================================================

@mcp.tool()
def invoke_endpoint(url: str, query: str) -> str:
    """
    Invoke an agent endpoint with a query.

    Args:
        url: The agent's invoke endpoint URL (e.g., "http://localhost:8002/invoke")
        query: The query/message to send to the agent

    Returns:
        JSON with: output (agent response), trace_id, phoenix_project
    """
    payload = {
        "messages": [{"role": "user", "content": query}]
    }

    try:
        response = requests.post(url, json=payload, timeout=60)

        if not response.ok:
            return json.dumps({
                "error": f"Agent returned error: {response.status_code} - {response.text}"
            })

        result = response.json()
        agent_output = result.get("output", str(result))

        trace_info = result.get("trace_info", {})
        phoenix_project = trace_info.get("phoenix_project", "default")

    except requests.exceptions.ConnectionError:
        return json.dumps({
            "error": f"Could not connect to agent at {url}. Is the agent running?"
        })
    except Exception as e:
        return json.dumps({"error": f"Error invoking agent: {str(e)}"})

    time.sleep(0.5)
    trace_id = _get_trace_id_from_phoenix(phoenix_project)

    return json.dumps({
        "url": url,
        "query": query,
        "output": agent_output,
        "trace_id": trace_id,
        "phoenix_project": phoenix_project
    }, indent=2)


# ============================================================
# PHOENIX / TRACE TOOLS
# ============================================================

@mcp.tool()
def get_trace_details(trace_id: str, phoenix_project: str = "default") -> str:
    """
    Get detailed trace output for a specific invocation.

    Use this after invoke_endpoint to see what tools were called,
    what arguments were passed, and what outputs were returned.

    Args:
        trace_id: The trace_id from invoke_endpoint response
        phoenix_project: The Phoenix project name

    Returns:
        JSON with all spans: tool calls, arguments, outputs
    """
    try:
        client = px.Client()
        spans_df = client.get_spans_dataframe(project_name=phoenix_project)

        if spans_df is None or len(spans_df) == 0:
            return json.dumps({"error": "No traces found in Phoenix."})

        trace_spans = spans_df[spans_df['context.trace_id'] == trace_id]

        if len(trace_spans) == 0:
            return json.dumps({"error": f"No spans found for trace_id: {trace_id}"})

        result = {
            "trace_id": trace_id,
            "phoenix_project": phoenix_project,
            "total_spans": len(trace_spans),
            "spans": [],
            "tool_calls": []
        }

        for idx, row in trace_spans.iterrows():
            span_info = {
                "name": row.get('name', 'unknown'),
                "kind": row.get('span_kind', 'unknown'),
            }

            input_val = row.get('attributes.input.value')
            if input_val is not None and str(input_val) != 'nan':
                span_info["input"] = input_val

            output_val = row.get('attributes.output.value')
            if output_val is not None and str(output_val) != 'nan':
                span_info["output"] = output_val

            result["spans"].append(span_info)

            if row.get('span_kind') == 'TOOL':
                tool_call = {
                    "tool_name": row.get('name', 'unknown'),
                    "arguments": input_val if input_val is not None and str(input_val) != 'nan' else None,
                    "output": None
                }

                if output_val is not None and str(output_val) != 'nan':
                    if isinstance(output_val, dict):
                        tool_call["output"] = output_val.get('content', str(output_val))
                    elif isinstance(output_val, str):
                        try:
                            parsed = json.loads(output_val)
                            tool_call["output"] = parsed.get('content', output_val)
                        except:
                            tool_call["output"] = output_val
                    else:
                        tool_call["output"] = str(output_val)

                result["tool_calls"].append(tool_call)

        return json.dumps(result, indent=2, default=str)

    except Exception as e:
        return json.dumps({"error": f"Error getting trace details: {str(e)}"})


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  EVAL ENGINEER MCP SERVER")
    print("=" * 60)
    print("\nTools available (31 total):")
    print("\n  REGISTRATION:")
    print("    - register_agent(name, endpoint_url, description, eval_instructions)")
    print("    - get_agent(name)")
    print("    - list_agents()")
    print("\n  JOB DESCRIPTION (JD):")
    print("    - create_job(title, description)")
    print("    - get_job(job_id)")
    print("    - list_jobs()")
    print("\n  TEST PLAN:")
    print("    - create_test_plan(job_id, agent_id, name)")
    print("    - get_test_plan(test_plan_id)")
    print("    - list_test_plans(agent_id?, job_id?)")
    print("    - add_plan_module(test_plan_id, title, description)")
    print("    - list_plan_modules(test_plan_id)")
    print("    - instantiate_plan(test_plan_id)")
    print("\n  MODULES:")
    print("    - create_module(agent_id, title, description)")
    print("    - list_modules(agent_id)")
    print("    - get_module(module_id)")
    print("\n  TEST CASES:")
    print("    - create_test_case(module_id, input_text, expected_behavior)")
    print("    - list_test_cases(module_id)")
    print("    - get_test_case(test_id)")
    print("    - list_all_tests_for_agent(agent_id)")
    print("\n  SUBMISSIONS:")
    print("    - run_test_case(test_case_id)")
    print("    - get_submission(submission_id)")
    print("    - list_submissions_for_test(test_case_id)")
    print("    - list_submissions_for_agent(agent_id)")
    print("\n  GRADING:")
    print("    - grade_submission(submission_id, result, feedback)")
    print("    - get_grade(grade_id)")
    print("    - get_submission_grade(submission_id)")
    print("    - list_grades_for_agent(agent_id)")
    print("    - get_agent_summary(agent_id)")
    print("\n  REPORTS:")
    print("    - generate_module_report(module_id)")
    print("    - generate_agent_report(agent_id)")
    print("\n  INVOCATION:")
    print("    - invoke_endpoint(url, query)")
    print("\n  PHOENIX/TRACES:")
    print("    - get_trace_details(trace_id, phoenix_project)")
    print("\nStarting server...")
    print("=" * 60)
    mcp.run()
