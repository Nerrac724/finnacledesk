# Requirements Verification Questions - Module 3a

Please answer each question by selecting one option (A, B, C, D, or Other) and writing it on the [Answer]: line below the question.

## Question 1: Error message for missing asker
When the tool is called without an asker_id in the request's _meta, what should the error message say?

A. "Missing asker_id in request meta"
B. "No asker information provided"
C. "Unauthorized: asker_id required"
D. "Error: cannot determine who is asking"

**Recommended:** D - It's clear and matches the pattern in the existing code that uses plain language.

**Why:** The error needs to explain what went wrong in a way that helps debug the issue, without exposing internal field names unnecessarily.

[Answer]: A

---

## Question 2: Return format when employee has no claims
When an employee exists but has no expense claims, should the tool return:

A. An empty list `[]`
B. A message like `{"message": "No claims found"}`
C. An error
D. `null`

**Recommended:** A - An empty list keeps the return type consistent.

**Why:** The tests expect a list (they check `len(claims)` and iterate), so an empty list is the natural "no results" answer. It also matches how search tools typically work.

[Answer]: A

---

## Question 3: Reading the CSV file
Where should the tool read `expense_claims.csv` from?

A. From `data/expense_claims.csv` relative to the server.py file
B. From `data/expense_claims.csv` relative to the project root
C. From an absolute path set in an environment variable
D. Other (please describe)

**Recommended:** B - Relative to the project root where mcp_runtime.py sets `cwd`.

**Why:** Looking at mcp_runtime.py, the MCP server starts with `cwd=str(PROJECT_FOLDER)`, which is the project root. The data files are in `data/` at the project root.

[Answer]: B

---

## Question 4: Date and amount formats in the CSV
The CSV has dates like "2026-12-07" and amounts like "4200". Should the tool:

A. Return them exactly as they appear (strings "2026-12-07" and numbers 4200)
B. Parse dates into datetime objects and format amounts with currency symbols
C. Validate date and amount formats and reject invalid data
D. Other (please describe)

**Recommended:** A - Return the data as-is from the CSV.

**Why:** The test expects `claim["expense_date"] == "2026-12-07"` as a string, and amounts are plain numbers in the CSV. Keep it simple: read and return.

[Answer]: A

---

## Question 5: Handling non-existent employee IDs
When the asker_id is not in employees.csv (like "E999"), should the tool:

A. Return an empty list (no claims for this unknown employee)
B. Raise an error "Employee not found"
C. Check employees.csv first and validate the employee exists
D. Other (please describe)

**Recommended:** A - Return an empty list.

**Why:** The test `test_an_unknown_employee_gets_no_claims()` expects `claims_for("E999") == []`. An unknown employee ID simply has no claims; that's not an error condition.

[Answer]: A

---

## Question 6: CSV parsing library
Which library should the tool use to read the CSV file?

A. Python's built-in `csv` module
B. `pandas` (would need to be added to dependencies)
C. Manual string parsing
D. Other (please describe)

**Recommended:** A - Python's built-in `csv` module.

**Why:** It's already available, handles the CSV format correctly, and doesn't add dependencies. The data is simple tabular data with headers.

[Answer]: A

---

## Assumptions

Based on the existing code and tests, I'm making these assumptions unless you say otherwise:

1. **No validation of employee data needed:** The tool trusts that if an asker_id is provided, it's valid. Only missing asker_id is an error.

2. **All CSV fields are returned:** The tool returns every field from expense_claims.csv (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

3. **Logging uses the existing logger:** The tool will log using `logger.info()` like search_handbook does, logging who called the tool.

4. **Sort key is submitted_on:** To return "newest first", the tool sorts by the `submitted_on` field in descending order (most recent submission first).

5. **No caching:** Each call reads the CSV fresh. For a small dataset and a learning project, this is simpler than caching.

Please confirm these assumptions or let me know if any should be different.
