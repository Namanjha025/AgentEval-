from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain.messages import SystemMessage, HumanMessage

# Phoenix + OTEL for observability
import phoenix as px
from phoenix.otel import register
from openinference.instrumentation.langchain import LangChainInstrumentor

load_dotenv()

# --- OBSERVABILITY SETUP ---
session = px.launch_app()  # Starts Phoenix at http://localhost:6006
tracer_provider = register()  # Connects to Phoenix
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)  # Auto-captures LangChain ops
print(f"Phoenix UI: {session.url}")


@tool
def calculator(expression: str) -> str:
    """Evaluate a mathematical expression. Use this for any math calculations.

    Args:
        expression: A mathematical expression to evaluate (e.g., "2 + 2", "10 * 5", "100 / 4")
    """
    try:
        # Using eval with restricted scope for safety
        allowed_names = {"__builtins__": {}}
        result = eval(expression, allowed_names, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


# Define tools
tools = [calculator]



# Create the agent
agent = create_agent("openai:gpt-5", tools=tools, system_prompt="You are a helpful assistant. Use the calculator tool for any math operations.")


# Run test queries
queries = [
    "What is 25 * 4 + 10?",
    "Calculate 100 divided by 5",
    "What is 15 squared?",
]

for query in queries:
    print(f"\n--- Query: {query} ---")
    response = agent.invoke({"messages": [HumanMessage(content=query)]})
    print(f"Answer: {response}")

print(f"\n\nView traces at: {session.url}")
input("Press Enter to exit...")


