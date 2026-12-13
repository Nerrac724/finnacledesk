# Requirement Verification Questions: Module 3b

Please answer each question by writing your choice (A, B, C, D, or Other) on the [Answer]: line below it.

---

## Question 1: Staff ID pattern matching

When checking if a message mentions another employee's ID, should the guard:

**A.** Only match the exact format `E` followed by digits (like E012, e017), case-insensitive  
**B.** Also match patterns like "employee 012" or "staff 012"  
**C.** Also match patterns with spaces like "E 012"  
**D.** Only match uppercase E followed by exactly 3 digits  

**Recommended: A** — The tests show E012 and e012, suggesting simple case-insensitive match of the letter E and digits is enough. Matching more patterns risks false positives (like "E12" in a dollar amount).

[Answer]:A

---

## Question 2: Multiple staff IDs in one message

If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), what should the guard do?

**A.** Refuse if ANY of the IDs is not the asker's own  
**B.** Refuse only if ALL of the IDs are not the asker's own  
**C.** Check only the first ID mentioned  
**D.** Other (please describe)  

**Recommended: A** — The guardrail is "a question about another employee's claims is refused", so any mention of another ID should trigger refusal.

[Answer]:A

---

## Question 3: Refusal message tone

What tone should the refusal message have?

**A.** Polite and brief: "I can only show your own expense claims, not other employees'."  
**B.** Firm and policy-focused: "Access to other employees' expense data is not permitted."  
**C.** Apologetic: "Sorry, I'm unable to access that information for privacy reasons."  
**D.** Other (please describe)  

**Recommended: A** — Matches the desk's existing helpful tone (from handler.py's other messages), and focuses on what the employee can do.

[Answer]:D - Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID.

---

## Question 4: Agent stopping at the limit

When the agent reaches 4 AI calls without getting a final answer, what should it return?

**A.** An empty reply string ("") with all the steps that ran  
**B.** A message like "I couldn't complete that request" with the steps  
**C.** The last thing the model said, even if it's a tool request, with the steps  
**D.** Other (please describe)  

**Recommended: A** — The test checks `result["reply"]` and the success criteria say the reply can be empty. handler.py already replaces empty replies with "I couldn't answer that here. Please contact the Finance team."

[Answer]: D - Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Question 5: LangGraph state structure

What fields should the agent's state TypedDict contain?

**A.** Only: messages (the conversation), reply (final text), steps (list), counters (ai_calls, tokens), tool_results  
**B.** Also: session, asker_id (passed to tool calls)  
**C.** Also: error field for tool failures  
**D.** Other (please describe)  

**Recommended: B** — The agent needs session and asker_id to call tools. Tool errors are captured in the tool results (model_tools.tool_reply handles Exception).

[Answer]: A

---

## Question 6: When to stop the agent loop

The agent should END (not loop back to the model) when:

**A.** The model returns text (no tool calls requested), OR 4 AI calls have been made  
**B.** The model returns text (no tool calls requested), OR 4 AI calls have been made, OR a tool call fails  
**C.** Only when the model returns text with no tool calls  
**D.** Other (please describe)  

**Recommended: A** — The tests show the agent calls the model, then tools, then the model again, and stops either when the model gives an answer or after 4 AI calls. Tool failures are returned to the model (via tool_reply), not an immediate stop.

[Answer]: A

---

## Assumptions

1. The staff ID regex will be case-insensitive and match E or e followed by one or more digits (the tests show E012, e012, E017).
2. The agent returns exactly what the return type in the docstring says: a dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results.
3. LangGraph's StateGraph will use a TypedDict for state, with model and tool as node functions, and a conditional edge for routing.
4. The given helper functions (call_model, call_tool, tool_reply, ai_step, tool_step) handle all the complexity of Gemini's format and MCP calls; the agent just orchestrates them.

