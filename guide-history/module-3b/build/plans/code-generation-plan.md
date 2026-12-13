# Code Generation Plan: Module 3b

## guard.py

- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `re.compile(r'\b[eE]\d+\b')` to match E or e followed by digits with word boundaries
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in the text using `pattern.findall(text)`
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check each found ID: if any (uppercased) is not equal to asker_id, return the refusal dict
  - [x] Return `None` if no other employee's ID was found

## agent.py

- [x] Import `re` for regex pattern matching
- [x] Import required types: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import `model_tools` functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from google.genai for Content and Part types
- [x] Define `AgentState` TypedDict with fields:
  - [x] `messages`: list[types.Content]
  - [x] `reply`: str
  - [x] `steps`: list[dict]
  - [x] `ai_calls`: int
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: int
  - [x] `tool_results`: list[dict]

- [x] In `answer(session, text, asker_id)`:
  - [x] Define `call_model_node(state: AgentState) -> AgentState`:
    - [x] Await `list_tools(session)` to get available tools
    - [x] Await `call_model(state["messages"], tools)` to get the model's response
    - [x] Increment `ai_calls` by 1
    - [x] Add input/output/total tokens to the running totals
    - [x] Append the model's Content to `messages`
    - [x] Append `ai_step(state["ai_calls"], result)` to `steps`
    - [x] If the model returned text (not just tool calls), set `reply` to that text
    - [x] Return the updated state
  
  - [x] Define `call_tools_node(state: AgentState) -> AgentState`:
    - [x] Get the tool calls from the last message (the model's Content)
    - [x] For each tool call, await `call_tool(session, call.name, call.args, asker_id)` and time it
    - [x] Collect results as `(call, result_or_exception)` tuples
    - [x] For each call, append `tool_step(call.name, result, seconds)` to `steps`
    - [x] For each call, append `{"name": call.name, "data": result}` to `tool_results`
    - [x] Create the tool reply message using `tool_reply(calls_and_results)`
    - [x] Append that message to `messages`
    - [x] Return the updated state
  
  - [x] Define `should_continue(state: AgentState) -> str`:
    - [x] Get the last message (the model's Content)
    - [x] Extract tool calls from its parts
    - [x] If there are tool calls AND `state["ai_calls"] < MAX_AI_CALLS`, return "tools"
    - [x] Otherwise return "end"
  
  - [x] Create the graph:
    - [x] `graph = StateGraph(AgentState)`
    - [x] Add node "model" with `call_model_node`
    - [x] Add node "tools" with `call_tools_node`
    - [x] Set entry point to "model"
    - [x] Add conditional edge from "model" using `should_continue`: maps "tools" to "tools" node, "end" to END
    - [x] Add edge from "tools" back to "model"
    - [x] Compile: `app = graph.compile()`
  
  - [x] Create initial state with user's message and all counters at zero
  - [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
  - [x] Return dict with required fields from final_state

