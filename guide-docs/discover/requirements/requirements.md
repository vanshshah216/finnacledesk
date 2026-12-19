# Module 4 Requirements: Deciding a Claim in Code

## Goal
Implement `decide_claim()` as a pure function that applies three Finance rules to decide whether a confirmed expense claim should be approved automatically, refused, or sent to a manager for review. The function must be trustworthy with money: it decides based on facts in code, never asking an AI model which could be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The function checks whether the claim amount is at or under the meal limit for the employee's grade. The limits are in the `rules` dict: Grade 1 allows ₹1,500, Grade 2 allows ₹2,000, Grade 3 allows ₹2,500 per meal. A claim exactly at the limit passes (₹2,500 for Grade 3 is approved). One rupee over the limit fails (₹2,501 for Grade 3 goes to manager review).

If the employee's grade is not in the meal_limit dict (empty string, unknown value, or missing key), there is no known limit, so the claim goes to manager_review.

**Test:** A Grade 3 employee claiming ₹2,500 passes. ₹2,501 goes to manager_review. A Grade 1 employee claiming ₹1,800 goes to manager_review (over their ₹1,500 limit). An employee with grade "" goes to manager_review (no known limit).

### FR2: Check FIN-003 deadline (30 days)
The function checks whether the expense date is at most 30 calendar days old. Parse the expense_date string to a `datetime.date` object and compare it with `today` using date arithmetic. An expense exactly 30 days old passes (Nov 9 on a Dec 9 today). An expense 31 days old is refused with decided_by "FIN-003".

**Test:** On Dec 9, 2026, an expense dated Nov 9 (30 days old) passes. Nov 8 (31 days old) is refused with FIN-003.

### FR3: Check FIN-008 duplicate detection
The function checks whether an earlier claim has the same vendor and expense date. Build a set of (normalized_vendor, expense_date) pairs from earlier_claims once, so each check is a single set lookup. Vendors match ignoring capitals and extra spaces: convert to uppercase and collapse whitespace (strip leading/trailing, reduce multiple spaces to one). "Cafe  Aroma " becomes "CAFE AROMA".

A claim with a matching (vendor, date) pair in the set is refused with decided_by "FIN-008". Same vendor on a different date is not a duplicate and passes.

**Test:** An earlier claim for "CAFE AROMA" on 2026-12-07 makes a new claim for "Cafe  Aroma " on the same date a duplicate (refused with FIN-008). Same vendor on 2026-12-02 is not a duplicate (approved if other rules pass).

### FR4: Check all three rules and return complete results
The function checks all three rules every time, even if one fails, and returns a "checks" list with all three results. Each check is a dict with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable name like "Meal limit by grade"
- `checked`: what was compared, as a string (e.g., "₹2,600 against limit ₹2,500 for Grade 3")
- `passed`: boolean

**Test:** A claim over the meal limit returns three checks, with the first showing passed=False and a "checked" string describing the comparison.

### FR5: Decide based on rule results
The function returns a dict with `decision`, `decided_by`, and `checks`:

- **Approved:** Only if all three rules pass. Set decision="approved" and decided_by="AUTO-001".
- **Refused:** If the duplicate check (FIN-008) fails, decision="refused" and decided_by="FIN-008". Else if the deadline check (FIN-003) fails, decision="refused" and decided_by="FIN-003".
- **Manager review:** Anything not clearly approved or refused goes to "manager_review" with decided_by="". This includes: over the meal limit, no known limit for the grade, or any other condition that isn't a clear pass or a clear refusal.

**Test:** A claim passing all rules returns approved/AUTO-001. A duplicate returns refused/FIN-008. A claim 31 days old returns refused/FIN-003. A claim over the limit returns manager_review/"". A duplicate that's also past the deadline returns refused/FIN-008 (duplicate wins).

## Guardrails

### GR1: The decision is made in code, not by AI
The `decide_claim()` function is pure: no AI call, no file I/O, no database query, no system clock. It receives everything it needs as arguments (claim data, rules, earlier claims, today's date). This design makes the function:
- **Testable:** Tests can pass any date as "today" and any set of earlier claims, without mocking files or databases.
- **Trustworthy:** Code that checks numeric and date conditions cannot be manipulated by prompt injection or adversarial text on a receipt.
- **Auditable:** The logic is in one place, in plain Python, readable by anyone reviewing the system.

**Enforcement:** The function signature requires all inputs as parameters. The module imports only `datetime.date` from the standard library, nothing else. Tests run without a Gemini API key, without files, and without a database.

**Test:** All tests in `test_module4.py` run with no external dependencies. The locked tests confirm the function works with synthetic data passed as arguments.

### GR2: Anything not clearly fine goes to manager review, never to approval
If there's any doubt—no known limit, over the limit, or any unexpected condition—the function sets decision="manager_review" rather than "approved". Only a claim that passes all three rules clearly and completely is approved automatically. This conservative approach protects the organization from edge cases the rules don't explicitly cover.

**Enforcement:** The decision logic has three paths: approved (all three rules pass), refused (FIN-008 or FIN-003 explicitly fails), and manager_review (everything else). There is no path from "unclear" to "approved".

**Test:** A claim with grade="" (no known limit) goes to manager_review. A claim exactly one rupee over the limit goes to manager_review, not to refused or approved.

## How Requirements Will Be Tested

1. **Meal limit tests:** `test_exactly_at_the_meal_limit_passes` confirms ₹2,500 for Grade 3 is approved. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` confirms ₹2,501 goes to manager_review. `test_the_limit_depends_on_the_grade` checks Grade 1 and Grade 2 limits. `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms empty grade goes to manager_review.

2. **Deadline tests:** `test_thirty_days_old_passes` confirms Nov 9 on Dec 9 is approved. `test_thirty_one_days_old_is_refused_by_fin_003` confirms Nov 8 is refused with FIN-003.

3. **Duplicate tests:** `test_a_duplicate_is_refused_by_fin_008` confirms matching vendor and date is refused. `test_same_vendor_on_another_day_is_not_a_duplicate` confirms different dates pass. `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes priority over FIN-003.

4. **All rules pass:** `test_a_claim_that_passes_all_three_rules_is_approved` confirms approved/AUTO-001 when all checks pass, with all three check results present.

5. **Check structure:** `test_each_check_says_what_was_compared` confirms every check has a "checked" string and a boolean "passed".

6. **End-to-end:** File RC-14.png with `ask.py --receipt`, confirm with "Yes, file it", and verify the response says "Approved automatically (AUTO-001)".

7. **Integration:** Run all earlier modules' tests with `uv run pytest` to confirm nothing broke.
