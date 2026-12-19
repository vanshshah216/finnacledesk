# Module 4 Audit Trail

## Start, 2026-12-19T15:38:07Z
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
**Done:** Read the existing code and created the guide-docs structure.
**Decision:** Starting Module 4 from the beginning.

## Requirements, 2026-12-19T15:41:03Z
**Student said:** "continue"
**Done:** Prepared questions file with 4 design questions about date comparison, vendor normalization, rule check order, and failure priority.
**Decision:** Proceeding with recommended answers (all option A) to write requirements.

## Requirements approved, 2026-12-19T15:44:08Z
**Student said:** "continue"
**Done:** Wrote requirements.md covering the three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), decision logic with priorities, and both guardrails (code decides, not AI; unclear cases go to manager review).
**Decision:** Requirements approved. Moving to execution plan.

## Execution plan, 2026-12-19T15:47:21Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md identifying claim_rules.py as the only file to change, and listing what will not be built (logging, database queries, fuzzy matching, etc.).
**Decision:** Execution plan approved. Moving to code generation plan.

## Code generation plan, 2026-12-19T15:48:13Z
**Student said:** "continue"
**Done:** Wrote code-generation-plan.md with 9 steps: parse date, build duplicate set with normalized vendors, check FIN-001/003/008, build checks list, decide outcome, return result, and verification.
**Decision:** Code generation plan approved. Starting code implementation.

## Code and test run, 2026-12-19T15:52:07Z
**Student said:** "continue"
**Done:** Implemented decide_claim() with normalize_vendor() helper, three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), and decision logic with priority (duplicate > deadline > all pass > manager_review). All tests pass.
**Decision:** Code and test run complete. Ready for student's manual checks.

## Finish, 2026-12-19T15:53:15Z
**Student said:** "next"
**Done:** Updated guide-state.md to Finish stage. Ready to stage files, check for keys, and commit.
**Decision:** Finishing Module 4.
