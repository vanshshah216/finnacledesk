# Execution Plan for Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function.

**Why:** This is the only file that changes in this module. The function implements the three Finance rules as pure Python logic.

**How:** 
1. Parse the expense_date string to a `datetime.date` object
2. Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: look up the meal limit for the employee's grade and compare the amount
4. Check FIN-003: calculate the age in days and compare against 30
5. Check FIN-008: normalize the vendor and check if (vendor, date) is in the set
6. Build the checks list with all three results
7. Decide the outcome based on which checks passed/failed
8. Return the result dict

## Tests to Write

No new test files. The locked test file `tests/test_module4.py` already has:
- Meal limit tests (at limit, over limit, by grade, unknown grade)
- Deadline tests (30 days passes, 31 days fails)
- Duplicate tests (same vendor+date refused, different date passes, duplicate wins over deadline)
- All rules pass test
- Check structure test

## What We Will Not Do

**Logging or telemetry:** The function is pure and returns its results as data. Any logging happens outside the function in `claim_decision.py` or the handler.

**Database queries:** The function receives earlier_claims as an argument. It doesn't query the database itself.

**Receipt text analysis:** The function doesn't look at printed_text or instructions_found. Those checks happen in `claim_decision.py` after this function returns.

**Fuzzy vendor matching:** Vendors match by exact string after normalization (uppercase, whitespace collapsed). We don't use edit distance or fuzzy matching.

**Category check:** Whether the receipt is for a meal (not office supplies or travel) is checked in `claim_decision.py`, not in this function.

**Currency conversion:** All amounts are in rupees. No foreign currency conversion.

## Order of Work

1. Parse the expense_date to a date object
2. Build the duplicate detection set from earlier_claims
3. Implement the FIN-001 meal limit check and create its check dict
4. Implement the FIN-003 deadline check and create its check dict
5. Implement the FIN-008 duplicate check and create its check dict
6. Implement the decision logic based on which checks passed
7. Return the complete result dict
8. Run the tests: `uv run pytest tests/test_module4.py`
9. Run all tests: `uv run pytest`
10. Run the end-to-end check with RC-14.png
11. Run `uv run check.py`

This is one unit of work: a single pure function that applies three Finance rules to decide a claim.
