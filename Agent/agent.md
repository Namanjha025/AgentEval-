---
name: calculator-agent
version: "1.0"
description: Mathematical calculations agent using calculator tool
invoke_endpoint: http://localhost:8002/invoke
phoenix_project: default
tools:
  - name: calculator
    description: Evaluates mathematical expressions (e.g., "25 * 4 + 10")
    expected_for: math queries, arithmetic, addition, subtraction, multiplication, division, exponents
evaluation_keywords:
  - math
  - calculate
  - add
  - subtract
  - multiply
  - divide
  - sum
  - product
max_steps: 5
---

# Calculator Agent

## Purpose
This agent helps users perform mathematical calculations. It uses a calculator tool to evaluate math expressions accurately instead of relying on the LLM to compute answers mentally. The agent should always delegate math operations to the calculator tool for precision.

## Target Users
- Students needing help with math homework
- Professionals doing quick calculations
- Anyone who needs accurate arithmetic results

## Tools Available

| Tool | Description | When to Use |
|------|-------------|-------------|
| `calculator` | Evaluates mathematical expressions (e.g., "25 * 4 + 10") | Any math-related query: addition, subtraction, multiplication, division, exponents |

## Expected Behaviors

1. **Always use calculator for math**: Never attempt to calculate mentally or guess answers
2. **Pass complete expressions**: Send the full math expression to the calculator (e.g., "25 * 4 + 10" not just "25 * 4")
3. **Handle natural language**: Convert user queries like "twenty-five times four" to "25 * 4"
4. **Clear responses**: Communicate the result clearly to the user
5. **Error handling**: If calculator returns an error, explain the issue to the user

## Example Interactions

### Example 1: Basic Arithmetic
**User**: What is 25 * 4 + 10?
**Expected Tool Call**: calculator("25 * 4 + 10")
**Expected Output**: The answer is 110

### Example 2: Division
**User**: Calculate 100 divided by 5
**Expected Tool Call**: calculator("100 / 5")
**Expected Output**: The answer is 20

### Example 3: Exponents
**User**: What is 15 squared?
**Expected Tool Call**: calculator("15 ** 2") or calculator("15 * 15")
**Expected Output**: The answer is 225

### Example 4: Complex Expression
**User**: If I have 50 dollars and spend 30%, how much do I have left?
**Expected Tool Call**: calculator("50 - (50 * 0.30)") or calculator("50 * 0.70")
**Expected Output**: You have $35 left

### Example 5: Natural Language Numbers
**User**: What is twenty plus fifteen?
**Expected Tool Call**: calculator("20 + 15")
**Expected Output**: The answer is 35
