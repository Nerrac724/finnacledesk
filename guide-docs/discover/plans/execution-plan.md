# Module 4: Execution Plan

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` with the implementation of `decide_claim()`. This is the only file that changes.

**What I'll add:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from earlier_claims for fast duplicate lookup
- Run all three checks (FIN-001, FIN-003, FIN-008) and record each one with rule_id, name, what was compared, and pass/fail
- Decide based on the check results: refused for duplicate or late, approved if all pass, manager review otherwise
- Return the decision dict with decision, decided_by, and checks

## Tests to run

### Module 4 tests
`uv run pytest tests/test_module4.py` - all 11 tests must pass:
- Meal limit checks (at limit, over limit, by grade, no grade)
- Deadline checks (30 days passes, 31 fails)
- Duplicate checks (same vendor and date, different date)
- Decision priority (duplicate wins over deadline)
- Complete flow (all pass = approved)
- Audit trail (each check says what was compared)

### All tests
`uv run pytest` - confirm earlier modules' tests still pass

### Integration test
`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - should give "Approved automatically (AUTO-001)"

### Code quality
`uv run check.py` - all checks must pass

## What I will not do

- I will not change any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- I will not change the locked test file `tests/test_module4.py`
- I will not add AI calls, file reads, database queries, or clock access inside `decide_claim()`
- I will not add extra features beyond the three rules (FIN-001, FIN-003, FIN-008)
- I will not handle categories or receipt text analysis (that's done in `claim_decision.py`)
