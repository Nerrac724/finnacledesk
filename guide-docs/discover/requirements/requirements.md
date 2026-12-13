# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a tool to the MCP server that lets employees retrieve their own expense claims. The tool returns claims for the employee who is asking, sorted newest first (by submission date), as JSON.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns expense claims for the employee whose ID is in the request's `_meta.asker_id`. It filters `data/expense_claims.csv` to include only rows where `employee_id` matches the asker.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that employee E017 sees only their claim EXP-0033, and `test_claims_come_newest_first` verifies that E012 sees only their two claims.

### FR2: Sort newest first
Claims are sorted by the `submitted_on` field in descending order, so the most recently submitted claim appears first.

**Test:** `test_claims_come_newest_first` checks that E012's claims appear as EXP-0031 then EXP-0027 (submitted 2026-12-02 and 2026-11-21 respectively).

### FR3: Return all claim fields in the described format
Each claim includes these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are returned as strings in YYYY-MM-DD format, amounts as plain numbers (rupees).

**Test:** `test_each_claim_has_the_described_fields` checks that all eight fields are present and that `expense_date` is a string like "2026-12-07".

### FR4: Accept no inputs
The tool has zero input parameters. A Pydantic model with no fields enforces this, preventing the AI model from specifying an employee ID in the tool's arguments.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies that the `properties` object is empty.

### FR5: Return empty list for employees with no claims
If the asker exists but has no claims in the CSV, or if the asker_id doesn't match any employee, return an empty JSON list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as "E999" and expects an empty list.

### FR6: Reject calls with no asker
If `_meta.asker_id` is missing (None), the tool raises an error with the message "Missing asker_id in request meta".

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting asker_id in _meta, checks that `result.isError` is true, and that the error message contains the word "asker".

## Guardrails

### G1: The model cannot choose whose claims to return
The tool accepts no inputs, so the AI model has no way to request another employee's data. The asker's identity comes from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets from the authenticated session.

**How code enforces this:** The tool is defined with zero parameters. A Pydantic model with no fields validates the empty input. The asker is read inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`, never from arguments.

### G2: No data leaks through logging or output
The MCP server communicates over standard output using JSON-RPC. Any text printed to stdout breaks the connection. All logging goes to standard error only.

**How code enforces this:** Use `logger.info()` and `logger.error()`, which write to stderr. Never use `print()`.

### G3: Library versions remain pinned
The project pins `mcp==1.30.0` in `pyproject.toml`. This version is newer than many training datasets, so checking PyPI is required if a version seems wrong.

**How code enforces this:** No changes to `pyproject.toml` dependencies. The code uses the installed version.

## Success Criteria

The module passes when:

1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` outputs one claim: EXP-0033.
3. `uv run tools_check.py --as E012` outputs two claims: EXP-0031 and EXP-0027, in that order.
4. `uv run check.py` passes every check (all lines show PASS).
