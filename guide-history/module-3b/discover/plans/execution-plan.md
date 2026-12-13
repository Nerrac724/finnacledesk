# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (case-insensitive E followed by digits)
- If any found ID is not the asker's ID (case-insensitive comparison), return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for the graph state: `messages` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (all int), `tool_results` (list)
- Create a `StateGraph` with two nodes: `model_step` and `tool_step`
- **model_step:** calls `list_tools(session)`, then `call_model(state["messages"], tools)`, appends the model's Content to messages, updates token counters, records `ai_step()`, extracts the reply text if present
- **tool_step:** for each tool call in the last model reply, calls `call_tool(session, name, args, asker_id)`, records each `tool_step()`, collects results, appends `tool_reply(calls_and_results)` to messages, adds to `tool_results`
- **routing edge** from model_step: if the model requested tools AND `ai_calls < MAX_AI_CALLS`, go to `tool_step`; else END
- Always go from tool_step back to model_step
- Set the entry point to model_step
- Compile the graph and invoke it with initial state (the user's message in `messages`, everything else empty/zero)
- Return the final state as a dict with the required fields

The session and asker_id will be accessed via closure from within the node functions (not stored in state).

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — all unit tests including guard, agent loop, 4-call limit, and two messages through the chat route
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI or tool step
5. `uv run check.py` — code quality checks

## What Will NOT Be Done

- No changes to handler.py, model_tools.py, mcp_runtime.py, or tests/test_module3b.py (these are given and locked)
- No conversation memory across messages (each message starts fresh)
- No asking questions back to the user (the agent either answers or returns empty)
- No YAML allow-list of approved questions (not in this module)
- No extra test file (the locked tests are sufficient)

