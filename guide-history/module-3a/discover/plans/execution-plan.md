# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Action:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import Python's `csv` module and `Path` from `pathlib` (for reading the CSV file)
- Define an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Implement the `get_my_expense_claims` function decorated with `@mcp.tool()`
  - Docstring describes what the tool returns, field formats, and that it takes no input
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raise an error if `asker_id` is None with message "Missing asker_id in request meta"
  - Read `data/expense_claims.csv` relative to project root
  - Filter claims where `employee_id` matches `asker_id`
  - Sort by `submitted_on` descending (newest first)
  - Convert each row to a dictionary with all 9 fields
  - Return as JSON using `json.dumps()`
  - Log the call with `logger.info()` to stderr only

**Why:** This is the only file that needs to change. The MCP server is where tools live, and `server.py` already has the pattern to follow with `search_handbook`.

## Files That Will Not Change

- `mcp_runtime.py` - Already passes `asker_id` in `_meta` correctly
- `tests/test_module3a.py` - Locked test file, cannot be modified
- `data/expense_claims.csv` - Given data file
- `data/employees.csv` - Given data file (not needed for this module)
- `pyproject.toml` - No new dependencies needed
- All other application files

## Tests to Run

### Existing Tests (Must Pass)
1. `uv run pytest tests/test_module3a.py` - All 7 tests in the locked test file must pass:
   - `test_the_tool_exists` - Tool is registered with MCP
   - `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
   - `test_claims_come_newest_first` - E012's claims are ordered EXP-0031, EXP-0027
   - `test_each_claim_has_the_described_fields` - All 8 fields present, date format correct
   - `test_the_tool_takes_no_inputs` - Input schema has no properties
   - `test_a_call_with_no_asker_is_refused` - Error when asker_id is missing
   - `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

### Manual Verification Tests
2. `uv run tools_check.py --as E017` - Should list exactly one claim: EXP-0033
3. `uv run tools_check.py --as E012` - Should list exactly two claims: EXP-0031 and EXP-0027
4. `uv run check.py` - All existing checks must still pass

### No New Test Files
The locked test file covers all the requirements. No additional test files are needed for this module.

## What This Module Will Not Do

- **Will not modify the chat interface** - Part 3b (later) adds the agent that decides when to call this tool
- **Will not validate employee IDs against employees.csv** - Unknown employees simply get an empty list
- **Will not cache CSV data** - Each call reads the file fresh (simple and correct for this small dataset)
- **Will not add pagination** - The dataset is small; returning all claims is fine
- **Will not add filtering or search** - The tool returns all claims for one employee
- **Will not format currency or dates differently** - Returns data as-is from CSV

## Order of Work

1. Add imports to `server.py` (`csv`, `Path`)
2. Define `GetMyExpenseClaimsInput` Pydantic model (empty)
3. Implement `get_my_expense_claims` function with proper docstring
4. Test with `pytest tests/test_module3a.py`
5. Test with `tools_check.py` for E017 and E012
6. Run `check.py` to verify nothing broke
