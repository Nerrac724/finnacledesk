# Module 4 Audit Trail

## Start, 2026-12-13T09:12:27Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code and created guide-state.md and audit.md
**Decision:** Starting Module 4 workflow

## Requirements, 2026-12-13T09:13:20Z
**Student said:** "Please do so."
**Done:** Created requirement-verification-questions.md with 5 questions about date boundaries, vendor normalization, grade handling, check execution, and audit detail
**Decision:** Waiting for student's answers

## Requirements, 2026-12-13T09:26:31Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read answers (all A confirmed) and wrote requirements.md covering the goal, four functional requirements (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates, decision priority), three guardrails (pure function, unclear goes to manager, dates as dates), and how each is tested
**Decision:** Waiting for approval

## Execution Plan, 2026-12-13T09:32:44Z
**Student said:** "Approved. Move to the execution plan."
**Done:** Requirements approved
**Decision:** Writing execution plan

## Execution Plan, 2026-12-13T09:32:44Z (continued)
**Done:** Wrote execution-plan.md: change only claim_rules.py, run four test suites, and what I will not do
**Decision:** Waiting for approval

## Code Generation Plan, 2026-12-13T09:35:30Z
**Student said:** "Approved. Prepare the code execution plan."
**Done:** Execution plan approved
**Decision:** Writing code generation plan

## Code Generation Plan, 2026-12-13T09:35:30Z (continued)
**Done:** Wrote code-generation-plan.md with 11 steps: parse date, build duplicate set, three checks with details, decision logic, return result, and four test stages
**Decision:** Waiting for approval

## Code and Test Run, 2026-12-13T09:43:13Z
**Student said:** "Approved. Move to implementation"
**Done:** Code generation plan approved
**Decision:** Implementing decide_claim()

## Code and Test Run, 2026-12-13T09:49:41Z (continued)
**Done:** Implemented decide_claim() in claim_rules.py with all three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), ticked all 11 steps in code generation plan, and ran all four test stages successfully
**Decision:** Waiting for student to run done checks and approve

## Finish, 2026-12-13T09:56:14Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Student completed done checks
**Decision:** Updating guide-state.md and preparing commit
