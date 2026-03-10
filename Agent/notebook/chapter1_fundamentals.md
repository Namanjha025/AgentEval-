# Chapter 1: Fundamentals of Agent Evaluation

## What You'll Learn
- The difference between LLM evaluation and Agent evaluation
- What components make up an AI agent
- What exactly we need to evaluate in an agent
- Introduction to observability (traces and spans)

---

## 1.1 LLM vs Agent: What's the Difference?

### Simple LLM Call
```
Input: "What is 2+2?"
   ↓
 [LLM]
   ↓
Output: "4"
```

This is a **single step**. One input, one output. Evaluation is straightforward:
- Was the output correct? Yes/No.

### Agent Workflow
```
Input: "What is 25 * 4 + 10?"
   ↓
[REASONING] Agent thinks: "I need to calculate this"
   ↓
[ACTION] Agent calls: calculator("25 * 4 + 10")
   ↓
[OBSERVATION] Tool returns: "Result: 110"
   ↓
[REASONING] Agent thinks: "I have the answer"
   ↓
Output: "The answer is 110"
```

This is a **multi-step process**. The agent:
1. **Reasons** about what to do
2. **Selects** a tool to use
3. **Executes** the tool with arguments
4. **Observes** the result
5. **Decides** if it needs more steps or can respond

**Key Insight**: An agent is an LLM that can take ACTIONS in the world, not just generate text.

---

## 1.2 The Agent Loop (ReAct Pattern)

Most agents follow the **ReAct** pattern (Reasoning + Acting):

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│    ┌──────────┐                                        │
│    │  INPUT   │                                        │
│    └────┬─────┘                                        │
│         ↓                                              │
│    ┌──────────┐      ┌──────────┐      ┌──────────┐   │
│    │  THINK   │ ───→ │   ACT    │ ───→ │ OBSERVE  │   │
│    │(Reasoning)│     │(Tool Call)│     │ (Result) │   │
│    └──────────┘      └──────────┘      └────┬─────┘   │
│         ↑                                    │         │
│         │                                    │         │
│         └────────────────────────────────────┘         │
│                    (Loop until done)                   │
│                          │                             │
│                          ↓                             │
│                   ┌──────────┐                         │
│                   │  OUTPUT  │                         │
│                   └──────────┘                         │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

The agent keeps looping (Think → Act → Observe) until it decides it has enough information to give a final answer.

---

## 1.3 Components of an Agent

Your calculator agent has these components:

| Component | What It Is | In Your Code |
|-----------|------------|--------------|
| **LLM** | The "brain" that makes decisions | `ChatOpenAI(model="gpt-4o-mini")` |
| **Tools** | Actions the agent can take | `calculator()` function |
| **Prompt** | Instructions guiding behavior | System message |
| **Executor** | The loop that runs Think→Act→Observe | `AgentExecutor` |

---

## 1.4 What Can Go Wrong? (Why We Need Evaluation)

At each step in the agent loop, things can fail:

### Step 1: Reasoning Failures
```
User: "What is 25 * 4 + 10?"
Agent thinks: "This is a simple question, I know math"
Agent responds: "The answer is 110"  ← WRONG PATH (didn't use tool)
```
**Problem**: Agent skipped the tool and guessed (might get lucky, might not)

### Step 2: Tool Selection Failures
```
User: "What is 25 * 4 + 10?"
Agent thinks: "I need to search for this"
Agent calls: web_search("25 * 4 + 10")  ← WRONG TOOL
```
**Problem**: Agent picked the wrong tool for the task

### Step 3: Argument Failures
```
User: "What is 25 * 4 + 10?"
Agent thinks: "I'll use the calculator"
Agent calls: calculator("25 * 4")  ← INCOMPLETE ARGUMENT
Tool returns: "Result: 100"
Agent responds: "The answer is 100"  ← WRONG ANSWER
```
**Problem**: Agent passed incomplete/incorrect arguments to the tool

### Step 4: Interpretation Failures
```
User: "What is 25 * 4 + 10?"
Agent calls: calculator("25 * 4 + 10")
Tool returns: "Result: 110"
Agent responds: "The calculation shows 100"  ← MISREAD OUTPUT
```
**Problem**: Agent misinterpreted the tool's output

---

## 1.5 The Evaluation Matrix

Here's what we need to evaluate at each level:

```
┌─────────────────────────────────────────────────────────────────┐
│                    AGENT EVALUATION LAYERS                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 1: TOOL SELECTION                                        │
│  ─────────────────────                                          │
│  Question: Did the agent pick the right tool?                   │
│  Method: Check if tool name matches expected tool               │
│  Example: For math question → should use "calculator"           │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 2: TOOL ARGUMENTS                                        │
│  ───────────────────────                                        │
│  Question: Were the arguments correct?                          │
│  Method: Compare passed args vs expected args                   │
│  Example: "25 * 4 + 10" vs actual passed expression             │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 3: TOOL OUTPUT                                           │
│  ────────────────────                                           │
│  Question: Did the tool work correctly?                         │
│  Method: Validate output format and correctness                 │
│  Example: "Result: 110" should be a valid number                │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 4: TRAJECTORY                                            │
│  ───────────────────                                            │
│  Question: Was the overall path efficient?                      │
│  Method: Count steps, check for unnecessary actions             │
│  Example: Should solve in 1 tool call, not 5                    │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Layer 5: FINAL ANSWER                                          │
│  ─────────────────────                                          │
│  Question: Is the final response correct?                       │
│  Method: Compare against ground truth or use LLM-as-judge       │
│  Example: Response should contain "110"                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1.6 Evaluation Methods

There are three main ways to evaluate:

### Method 1: Code-Based Evaluation
```python
# Exact match - does the output contain the right answer?
def evaluate_answer(output, expected):
    return expected in output

evaluate_answer("The answer is 110", "110")  # True
```
**Best for**: Deterministic checks, format validation, exact matches

### Method 2: LLM-as-Judge
```python
# Ask another LLM to evaluate
judge_prompt = """
Question: {question}
Agent's Answer: {agent_answer}
Correct Answer: {correct_answer}

Is the agent's answer correct? Reply CORRECT or INCORRECT.
"""
```
**Best for**: Semantic correctness, open-ended responses, reasoning quality

### Method 3: Ground Truth Comparison
```python
# Compare against known correct answers
test_cases = [
    {"input": "25 * 4 + 10", "expected_tool": "calculator", "expected_answer": "110"},
    {"input": "100 / 5", "expected_tool": "calculator", "expected_answer": "20"},
]
```
**Best for**: Regression testing, benchmarking, automated CI/CD

---

## 1.7 Introduction to Observability

To evaluate an agent, we first need to **see** what it's doing. This is called **observability**.

### The Problem
Without observability, your agent is a black box:
```
Input ──→ [????] ──→ Output
```
You only see input and output. If something goes wrong, you have no idea where.

### The Solution: Tracing
With tracing, you see everything:
```
Input ──→ [LLM Call] ──→ [Tool Call] ──→ [LLM Call] ──→ Output
              │              │               │
              ↓              ↓               ↓
          Span #1        Span #2         Span #3
              └──────────────┴───────────────┘
                            │
                         TRACE
```

### Key Terms

| Term | Definition | Analogy |
|------|------------|---------|
| **Span** | A single operation (one LLM call, one tool call) | One step in a recipe |
| **Trace** | The full journey from input to output | The complete recipe |
| **Instrumentation** | Code that creates spans automatically | A camera recording each step |

---

## 1.8 The Observability Stack We'll Use

```
┌─────────────────────────────────────────────────────────────┐
│                      YOUR AGENT                              │
│                    (LangChain code)                          │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Instrumentation captures spans
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                   OPENINFERENCE                              │
│            (Auto-captures LangChain operations)              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Sends spans via OTEL protocol
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                   OPENTELEMETRY (OTEL)                       │
│              (Universal observability protocol)              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Delivers to backend
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                      PHOENIX                                 │
│            (Storage, UI, Evaluation Engine)                  │
│                                                              │
│   Features:                                                  │
│   • Visual trace explorer                                    │
│   • Span analysis                                            │
│   • Evaluation framework                                     │
│   • Export to DataFrames                                     │
└─────────────────────────────────────────────────────────────┘
```

### Why This Stack?

| Tool | Why We Use It |
|------|---------------|
| **OpenInference** | Automatically captures LangChain operations without changing your code |
| **OpenTelemetry** | Industry standard - works with any backend (Phoenix, Jaeger, Datadog, etc.) |
| **Phoenix** | Open source, free, built specifically for LLM/Agent evaluation |

---

## 1.9 What a Trace Looks Like

When you run a query through your agent, Phoenix captures something like this:

```
TRACE: "What is 25 * 4 + 10?"
│
├── SPAN: AgentExecutor (total time: 2.3s)
│   │
│   ├── SPAN: LLM Call #1 (0.8s)
│   │   ├── Input: "What is 25 * 4 + 10?"
│   │   ├── Output: "I'll use the calculator tool"
│   │   ├── Tool Calls: [{"name": "calculator", "args": {"expression": "25 * 4 + 10"}}]
│   │   └── Tokens: 45 input, 23 output
│   │
│   ├── SPAN: Tool Call - calculator (0.1s)
│   │   ├── Input: "25 * 4 + 10"
│   │   └── Output: "Result: 110"
│   │
│   └── SPAN: LLM Call #2 (0.7s)
│       ├── Input: [conversation + tool result]
│       ├── Output: "The answer is 110"
│       └── Tokens: 67 input, 12 output
│
└── Final Output: "The answer is 110"
```

This is the data we'll use for evaluation!

---

## 1.10 Summary: The Evaluation Pipeline

Here's the complete flow we'll implement:

```
┌─────────┐     ┌─────────────┐     ┌─────────────┐     ┌────────────┐
│  RUN    │ ──→ │   CAPTURE   │ ──→ │   EXPORT    │ ──→ │  EVALUATE  │
│  AGENT  │     │   TRACES    │     │   AS DATA   │     │   LAYERS   │
└─────────┘     └─────────────┘     └─────────────┘     └────────────┘
                                                               │
                     ┌─────────────────────────────────────────┘
                     ↓
        ┌────────────────────────────────────────┐
        │         EVALUATION RESULTS              │
        │                                         │
        │  • Tool Selection: 95% correct          │
        │  • Tool Arguments: 90% correct          │
        │  • Final Answer: 92% correct            │
        │  • Avg Trajectory Length: 1.2 steps     │
        └────────────────────────────────────────┘
```

---

## Next Chapter Preview

In **Chapter 2**, we'll:
1. Install the required packages (Phoenix, OpenInference)
2. Add tracing to your agent
3. Run queries and see traces in the Phoenix UI
4. Understand the trace data structure

---

## Key Takeaways

1. **Agent ≠ LLM**: Agents have multiple steps (reasoning, tool use, observation)
2. **Multiple failure points**: Things can go wrong at any step
3. **Layered evaluation**: We evaluate tool selection, arguments, output, trajectory, and final answer
4. **Observability first**: Before evaluating, we need to capture what the agent does (traces)
5. **Spans and Traces**: Spans are individual operations, traces are the complete journey
