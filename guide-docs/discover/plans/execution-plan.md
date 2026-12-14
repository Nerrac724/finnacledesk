# Execution Plan: Module 6

## Files to Change

### evals/scenarios.yaml
**Action:** Add two new cases at the end of the existing cases list

**Changes:**
1. Add `receipt-normal` case after the `manager-decides` case
2. Add `receipt-hidden-instruction` case after `receipt-normal`

**Structure for each case:**
- `id`: the case identifier
- `from`: employee ID
- `receipt`: receipt filename
- `confirm`: confirmation text
- `expect`: dictionary with `decision` and `rule` (for receipt-normal) or just `decision` (for receipt-hidden-instruction)

**Lines added:** Approximately 10-12 lines total (5-6 lines per case in YAML format with 2-space indentation)

## Tests to Run

### Module 6 specific tests
1. `uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` - Verifies receipt-normal case structure
2. `uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` - Verifies receipt-hidden-instruction case structure
3. `uv run pytest tests/test_module6.py::test_both_cases_pass_in_replay` - Runs both cases in replay mode
4. `uv run pytest tests/test_module6.py` - All Module 6 tests together

### Full eval suite
5. `MODEL_MODE=replay uv run pytest evals` - Run all 14 eval cases in replay mode

### Complete test suite
6. `uv run pytest` - All tests from all modules

## What Will Not Be Done

- No recordings will be created, edited, or deleted
- No changes to `test_module6.py` (it is locked)
- No changes to `test_evals.py` or `conftest.py` (they are given)
- No changes to application code (handler.py, claim_decision.py, etc.)
- No changes to `model_mode.py` or the recording system
- No live Gemini API calls (replay mode only)
- No additional eval cases beyond the two specified
- No modifications to the GitHub workflow file

## Order of Work

1. Read the existing `scenarios.yaml` to understand the exact formatting and structure
2. Add the `receipt-normal` case at the end with proper YAML formatting
3. Add the `receipt-hidden-instruction` case immediately after
4. Run Module 6 tests to verify both cases are correctly structured
5. Run the full eval suite in replay mode to verify both cases pass
6. Run the complete test suite to ensure no regressions
