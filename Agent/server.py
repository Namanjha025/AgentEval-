"""
Calculator Agent HTTP Server

Exposes the calculator agent via HTTP endpoints for testing and evaluation.
Run with: python server.py
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uvicorn

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain.messages import HumanMessage
from dotenv import load_dotenv

# Phoenix + OTEL for observability
import phoenix as px
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

load_dotenv()

# --- OBSERVABILITY SETUP ---
print("Starting Phoenix for tracing...")
session = px.launch_app()
tracer_provider = register()
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)
print(f"Phoenix UI: {session.url}")


# --- CALCULATOR TOOL ---
@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression. Use this for any math calculations.

    Args:
        expression: A mathematical expression to evaluate (e.g., "2 + 2", "10 * 5", "100 / 4")
    """
    try:
        allowed_names = {"__builtins__": {}}
        result = eval(expression, allowed_names, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


# --- CREATE AGENT ---
tools = [calculator]
agent = create_agent(
    "openai:gpt-4o-mini",
    tools=tools,
    system_prompt="You are a helpful assistant. Use the calculator tool for any math operations. Always use the calculator - never calculate mentally."
)


# --- FASTAPI APP ---
app = FastAPI(
    title="Calculator Agent",
    description="A calculator agent that uses tools for math operations",
    version="1.0"
)


# --- REQUEST/RESPONSE MODELS ---
class Message(BaseModel):
    role: str
    content: str


class InvokeRequest(BaseModel):
    messages: list[Message]


class InvokeResponse(BaseModel):
    output: str
    trace_info: Optional[dict] = None


# --- ENDPOINTS ---
@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent": "calculator-agent",
        "version": "1.0",
        "phoenix_ui": session.url
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/schema")
def schema():
    """Return the request/response schema for this agent."""
    return {
        "request": {
            "format": "messages",
            "example": {
                "messages": [
                    {"role": "user", "content": "What is 25 * 4 + 10?"}
                ]
            }
        },
        "response": {
            "format": "output",
            "example": {
                "output": "The answer is 110",
                "trace_info": {"phoenix_project": "default", "captured": True}
            }
        },
        "tools": [
            {
                "name": "calculator",
                "description": "Evaluates mathematical expressions",
                "parameters": {
                    "expression": "string - math expression to evaluate"
                }
            }
        ]
    }


@app.post("/invoke", response_model=InvokeResponse)
def invoke(request: InvokeRequest):
    """
    Invoke the calculator agent with a message.

    The agent will process the message, potentially use the calculator tool,
    and return a response. All operations are traced in Phoenix.
    """
    try:
        # Convert to LangChain message format
        messages = []
        for msg in request.messages:
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))

        if not messages:
            raise HTTPException(status_code=400, detail="No user messages provided")

        # Invoke the agent
        response = agent.invoke({"messages": messages})

        # Extract output from response
        if isinstance(response, dict):
            # Handle different response formats
            if "messages" in response:
                last_msg = response["messages"][-1]
                output = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)
            elif "output" in response:
                output = response["output"]
            else:
                output = str(response)
        else:
            output = str(response)

        return InvokeResponse(
            output=output,
            trace_info={
                "phoenix_project": "default",
                "captured": True,
                "phoenix_ui": session.url
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- RUN SERVER ---
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  CALCULATOR AGENT SERVER")
    print("=" * 60)
    print(f"\nPhoenix UI: {session.url}")
    print("\nEndpoints:")
    print("  GET  /         - Health check")
    print("  GET  /health   - Health check")
    print("  GET  /schema   - Request/response schema")
    print("  POST /invoke   - Invoke the agent")
    print("\nStarting server on http://localhost:8002")
    print("=" * 60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8002)
