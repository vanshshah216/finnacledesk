# Code Generation Plan for Module 4

## Step 1: Parse the expense date
- [x] Import `date` from `datetime` at the top (already imported in the given file)
- [x] Parse `claim["expense_date"]` using `date.fromisoformat()` to get a date object
- [x] Store it in a variable like `expense_date_obj` for use in the deadline check

## Step 2: Build the duplicate detection set
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that:
  - Converts the vendor to uppercase with `.upper()`
  - Collapses whitespace by splitting and joining: `" ".join(vendor.split())`
- [x] Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims`:
  - For each claim in `earlier_claims`, extract `vendor` and `expense_date`
  - Normalize the vendor with the helper function
  - Add the tuple `(normalized_vendor, expense_date)` to the set
- [x] Store this set in a variable like `earlier_set`

## Step 3: Check FIN-001 meal limit by grade
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the meal limit: `rules["meal_limit"].get(grade)`
- [x] Compare `claim["amount"]` against the limit:
  - If no limit found (None), the check fails (grade not in the dict)
  - If amount <= limit, the check passes
  - If amount > limit, the check fails
- [x] Create the check dict:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit by grade"
  - `checked`: String describing the comparison, e.g., "₹2,600 against limit ₹2,500 for Grade 3" or "Grade '' has no known limit"
  - `passed`: boolean result
- [x] Store in a variable like `fin001_check`

## Step 4: Check FIN-003 deadline
- [x] Calculate the age in days: `(today - expense_date_obj).days`
- [x] Get the max age from rules: `rules["max_age_days"]`
- [x] Compare: if age <= max_age_days, the check passes; otherwise it fails
- [x] Create the check dict:
  - `rule_id`: "FIN-003"
  - `name`: "Expense age within deadline"
  - `checked`: String describing the comparison, e.g., "31 days old (from 2026-11-08), limit is 30 days"
  - `passed`: boolean result
- [x] Store in a variable like `fin003_check`

## Step 5: Check FIN-008 duplicate detection
- [x] Normalize the claim's vendor with the helper function
- [x] Create a tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if this tuple is in `earlier_set`: if yes, it's a duplicate (fails); if no, it passes
- [x] Create the check dict:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate claim"
  - `checked`: String describing the check, e.g., "Same vendor and date as an earlier claim" or "No matching earlier claim"
  - `passed`: boolean result (True if not a duplicate)
- [x] Store in a variable like `fin008_check`

## Step 6: Build the checks list
- [x] Create a list `checks = [fin001_check, fin003_check, fin008_check]` in that order

## Step 7: Decide the outcome
- [x] Check if FIN-008 (duplicate) failed: if `not fin008_check["passed"]`, return refused/FIN-008
- [x] Else check if FIN-003 (deadline) failed: if `not fin003_check["passed"]`, return refused/FIN-003
- [x] Else check if all three passed: if `all(c["passed"] for c in checks)`, return approved/AUTO-001
- [x] Else (meal limit failed or unknown): return manager_review/""

## Step 8: Return the result
- [x] Build and return the result dict:
  - `decision`: "approved", "refused", or "manager_review"
  - `decided_by`: "AUTO-001", "FIN-008", "FIN-003", or ""
  - `checks`: the list of three check dicts

## Step 9: Verify the implementation
- [x] Check that the function has no external dependencies (no AI, files, database, clock)
- [x] Check that all date comparisons use date objects, not strings
- [x] Check that the duplicate set uses normalized vendors
- [x] Check that the decision logic follows the priority: FIN-008 > FIN-003 > all pass > manager_review
