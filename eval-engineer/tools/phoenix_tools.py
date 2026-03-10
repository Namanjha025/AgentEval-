"""
Phoenix Tools - Tools for retrieving trace details from Phoenix
"""

import json
import phoenix as px
from langchain_core.tools import tool


@tool
def get_trace_details(trace_id: str, phoenix_project: str = "default") -> str:
    """
    Get detailed trace output for a specific invocation.

    Use this after invoke_endpoint to see what tools were called,
    what arguments were passed, and what outputs were returned.

    Args:
        trace_id: The trace_id from invoke_endpoint response
        phoenix_project: The Phoenix project name (from invoke_endpoint response)

    Returns:
        JSON with all spans: tool calls, arguments, outputs
    """
    try:
        client = px.Client()
        spans_df = client.get_spans_dataframe(project_name=phoenix_project)

        if spans_df is None or len(spans_df) == 0:
            return json.dumps({"error": "No traces found in Phoenix."})

        # Filter by trace_id
        trace_spans = spans_df[spans_df['context.trace_id'] == trace_id]

        if len(trace_spans) == 0:
            return json.dumps({"error": f"No spans found for trace_id: {trace_id}"})

        # Build result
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

            # Get input if available
            input_val = row.get('attributes.input.value')
            if input_val is not None and str(input_val) != 'nan':
                span_info["input"] = input_val

            # Get output if available
            output_val = row.get('attributes.output.value')
            if output_val is not None and str(output_val) != 'nan':
                span_info["output"] = output_val

            result["spans"].append(span_info)

            # If it's a TOOL span, add to tool_calls for easy access
            if row.get('span_kind') == 'TOOL':
                tool_call = {
                    "tool_name": row.get('name', 'unknown'),
                    "arguments": input_val if input_val is not None and str(input_val) != 'nan' else None,
                    "output": None
                }

                # Parse output to get clean content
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


# Export all tools
__all__ = [
    "get_trace_details",
]
