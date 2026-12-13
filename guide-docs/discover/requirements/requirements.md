# Requirements: Module 3b - Guard and Agent

## Goal

Add two new pieces to FinnacleDesk: a **guard** that refuses questions about other employees' expense claims before any AI call, and an **agent** that loops between the AI model and tools until it has an answer or reaches a safety limit.

## Functional Requirements

### FR1: Guard refuses questions about other employees

The guard function `guard.refusal_for(text, asker_id)` checks the message text for staff IDs (like E012 or e012):

- If the message contains any staff ID that is not the asker's own ID, return a refusal dict with `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`.
- If the message contains no staff ID, or only the asker's own ID, return `None` (the message may proceed).
- Staff IDs match the pattern: letter E (case-insensitive) followed by one or more digits.
- When multiple IDs appear, refuse if ANY of them is not the asker's.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent loops between model and tools

The agent function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:

- A **model step** that calls the AI model with the conversation so far, appends the model's reply to the conversation, records the step, and updates token counters.
- A **tool step** that runs every tool the model requested, appends the tool results to the conversation as the next message, and records each tool call as a step.
- A **routing edge** after the model step: if the model requested tools and fewer than 4 AI calls have been made, go to the tool step; otherwise END.
- After the tool step, always go back to the model step.

The conversation starts with one user message: the employee's question. The agent returns a dict with: `reply` (the model's final text, or "" if it stopped at the limit), `steps` (in the order they happened), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (a list of `{"name": tool_name, "data": result}`).

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` returns a dict with reply mentioning EXP-0033, steps in order ["ai", "tool", "ai"], and 2 AI calls.

### FR3: Agent stops after 4 AI calls

The routing edge checks the AI call counter. If the agent has made 4 AI calls (the maximum), it ends the loop even if the model just requested more tools. The reply will be empty (""), and handler.py converts that to "I couldn't answer that here. Please contact the Finance team."

**Test:** With a fake model that never stops asking for tools, `agent.answer()` makes at most 4 AI calls and returns `reply == ""`.

## Guardrails

**G1: Privacy is enforced in code, not prompts.** The guard runs before the agent, so a question about another employee never reaches the AI model or the tools. This is not negotiable through prompt engineering. The refusal step appears in the response's steps list; there is no AI step and no tool step.

**Code enforcement:** `handler.handle()` calls `guard.refusal_for()` first. If it returns a refusal dict, `handler.handle()` returns immediately with a refusal response (no AI call, no MCP connection).

**Test:** `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a response where `steps[0]["kind"] == "refusal"` and there is no step with `kind == "ai"` or `kind == "tool"`.

**G2: The agent cannot loop forever.** A confused model that keeps requesting the same tool, or alternates between tools without answering, is stopped after 4 AI calls. This prevents runaway API costs.

**Code enforcement:** The agent's routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (where MAX_AI_CALLS is 4) before routing to the tool step. If true, it routes to END instead.

**Test:** With a fake model, the agent makes at most 4 AI calls and stops.

## What is NOT included

- **Conversation memory:** The agent starts each message with a fresh conversation (just the user's question). Multi-turn memory is in the full build, not this module.
- **Asking the user for clarification:** If the tools don't answer the question, the model says "Please contact the Finance team" (via handler.py's empty reply handling). The agent does not send a question back to the user.
- **Allow-list of approved questions:** The full build has a YAML file of question patterns that bypass the AI call. This module has no allow-list; every non-refused message goes to the agent.

## Testing

- **Unit tests:** `tests/test_module3b.py` tests the guard, the agent loop, the 4-call limit, and two messages in a row through the chat route.
- **Integration via ask.py:** 
  - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works).
  - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (expense tool works).
  - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool step.
- **Code quality:** `uv run check.py` passes every line (no syntax errors, imports resolve, type hints pass).

