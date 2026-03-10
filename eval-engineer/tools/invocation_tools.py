"""
Invocation Tools - Tools for invoking agents via HTTP
"""

import json
import time
import requests
import phoenix as px
from langchain_core.tools import tool


def _get_trace_id_from_phoenix(project_name: str = "default") -> str:
    """
    Helper to get the most recent trace_id from Phoenix.
    Called immediately after invoking an agent.
    """
    client = px.Client()
    spans_df = client.get_spans_dataframe(project_name=project_name)

    if spans_df is None or len(spans_df) == 0:
        return None

    return spans_df.iloc[0]['context.trace_id']


@tool
def invoke_endpoint(url: str, query: str) -> str:
    """
    Invoke an agent endpoint with a query.

    Args:
        url: The agent's invoke endpoint URL (e.g., "http://localhost:8002/invoke")
        query: The query/message to send to the agent

    Returns:
        JSON with: output (agent response), trace_id, phoenix_project
    """
    # 1. Build request payload
    payload = {
        "messages": [{"role": "user", "content": query}]
    }

    # 2. Send request to agent
    try:
        response = requests.post(url, json=payload, timeout=60)

        if not response.ok:
            return json.dumps({
                "error": f"Agent returned error: {response.status_code} - {response.text}"
            })

        result = response.json()
        agent_output = result.get("output", str(result))

        # Get phoenix_project from response if available
        trace_info = result.get("trace_info", {})
        phoenix_project = trace_info.get("phoenix_project", "default")

    except requests.exceptions.ConnectionError:
        return json.dumps({
            "error": f"Could not connect to agent at {url}. Is the agent running?"
        })
    except Exception as e:
        return json.dumps({"error": f"Error invoking agent: {str(e)}"})

    # 3. Get trace_id from Phoenix
    time.sleep(0.5)
    trace_id = _get_trace_id_from_phoenix(phoenix_project)

    # 4. Return response + trace_id
    return json.dumps({
        "url": url,
        "query": query,
        "output": agent_output,
        "trace_id": trace_id,
        "phoenix_project": phoenix_project
    }, indent=2)


# Export all tools
__all__ = [
    "invoke_endpoint",
]
