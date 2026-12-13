# Code Generation Plan - Module 3a

## Step 1: Add required imports to server.py
- [x] Import `csv` from Python standard library (for reading CSV files)
- [x] Import `Path` from `pathlib` (for constructing the file path to data/expense_claims.csv)

**Why:** The tool needs to read the CSV file. Python's built-in `csv` module handles CSV parsing correctly, and `Path` makes file path construction work on Windows and Unix alike.

## Step 2: Define the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Leave the class body with only `pass` (no fields)
- [x] Add a docstring: "No inputs: the tool takes no arguments."

**Why:** The Pydantic model enforces that the tool accepts zero inputs. This prevents the AI model from requesting another employee's data. FastMCP validates tool inputs against this schema.

## Step 3: Implement the tool function signature and decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Decorate with `@mcp.tool()`
- [x] Add comprehensive docstring for the AI model describing:
  - What the tool returns (expense claims for the authenticated employee)
  - That it takes no input
  - Each field in the returned JSON and its format
  - Date format: YYYY-MM-DD
  - Amount format: rupees as plain numbers

**Why:** The docstring is what the AI model sees when deciding whether to call this tool. It must be clear and complete. The function signature shows it takes only `ctx` (context), no other parameters.

## Step 4: Extract and validate the asker_id
- [x] Read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("Missing asker_id in request meta")`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker comes from the system (the desk puts it in _meta), never from the model. If there's no asker, the call must fail with a clear error message. Logging to stderr helps with debugging without breaking the MCP protocol on stdout.

## Step 5: Read and parse the CSV file
- [x] Construct file path: `claims_file = Path("data/expense_claims.csv")`
- [x] Open the file with `open(claims_file, "r", encoding="utf-8")`
- [x] Create a `csv.DictReader` to read rows as dictionaries
- [x] Read all rows into a list

**Why:** DictReader automatically uses the first row as field names, giving us dictionaries with keys like "claim_id", "employee_id", etc. Reading relative to the project root works because mcp_runtime.py sets cwd to PROJECT_FOLDER.

## Step 6: Filter claims for the asker
- [x] Filter the list to include only rows where `row["employee_id"] == asker_id`
- [x] Store filtered results in a list

**Why:** This enforces the security requirement: an employee sees only their own claims. The filter happens in the tool, not in the model's arguments.

## Step 7: Sort claims newest first
- [x] Sort the filtered list by `row["submitted_on"]` in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** "Newest first" means most recent submission date first. The CSV has dates as ISO strings (YYYY-MM-DD), which sort correctly as strings in descending order.

## Step 8: Convert numeric fields
- [x] For each claim, convert `row["amount"]` from string to integer: `int(row["amount"])`
- [x] Keep all other fields as strings from the CSV

**Why:** The CSV stores amounts as strings like "4200". The tool should return them as numbers so the AI can reason about them (e.g., sum them, compare to limits). Dates stay as strings in YYYY-MM-DD format.

## Step 9: Return the result as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] Return the JSON string

**Why:** MCP tools return strings. Using `ensure_ascii=False` preserves Unicode characters in vendor names. This matches the pattern in `search_handbook`.

## Step 10: Verify the implementation against the checklist
- [x] Confirm asker read with `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Confirm empty Pydantic model enforces no inputs
- [x] Confirm docstring describes return format, fields, and that it takes no input
- [x] Confirm all logging goes to stderr via `logger.info()`, no `print()` statements
- [x] Confirm `mcp` version stays at 1.30.0 (no changes to pyproject.toml)

**Why:** These are the checklist requirements from module-3a.md. Each must be verified before testing.
