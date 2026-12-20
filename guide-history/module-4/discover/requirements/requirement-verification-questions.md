# Requirement Verification Questions for Module 4

Please answer each question below. Mark your chosen option (A-D or Other) and fill in the `[Answer]:` line.

---

## Question 1: Date comparison for the deadline check
The FIN-003 deadline check needs to compare the expense date against "today". Should we convert the expense_date string to a date object first, or can we compare strings directly?

**Options:**
- A. Parse expense_date to datetime.date and compare as dates using timedelta. **(Recommended)** — This is what the rules require ("Compare dates as dates"), and it correctly handles month/year boundaries.
- B. Compare as strings since they're in YYYY-MM-DD format, which sorts correctly.
- C. Convert both to timestamps and compare numerically.
- D. Other (please describe)

**Why I recommend A:** The rules explicitly say "Compare dates as dates (datetime.date), never as text." Date arithmetic with timedelta gives us the exact number of days between dates, handling month boundaries correctly (e.g., 30 days before Dec 9 is Nov 9, not a string calculation).

[Answer]:

A

## Question 2: Vendor normalization for duplicate detection
Vendors match "ignoring capitals and extra spaces". Should we strip leading/trailing spaces, collapse multiple spaces to one, or both?

**Options:**
- A. Convert to uppercase and collapse all whitespace (multiple spaces become one, leading/trailing removed). **(Recommended)** — Handles "Cafe  Aroma ", " CAFE AROMA", and "cafe aroma" all as the same vendor.
- B. Only convert to uppercase, don't touch whitespace.
- C. Use casefold() instead of upper() for international text.
- D. Other (please describe)

**Why I recommend A:** The docstring says vendors match "ignoring capitals and extra spaces", and the test shows "Cafe  Aroma " (with trailing space and double space) matching "CAFE AROMA". This requires both case normalization and whitespace collapsing.

[Answer]:

A

## Question 3: Order of rule checks
The docstring says "The three rules, in this order" and lists them. Should we stop at the first failure, or check all three and report all results?

**Options:**
- A. Check all three rules every time and return all check results, even if one fails. **(Recommended)** — This gives complete diagnostic information and matches the test expectation that all three checks appear in the result.
- B. Stop at the first failure to avoid unnecessary work.
- C. Check deadline and duplicate first (they're fast), then meal limit only if those pass.
- D. Other (please describe)

**Why I recommend A:** The return value includes a "checks" list with all three rules. The tests expect all three check results to be present, and knowing why a claim failed on multiple fronts helps the employee and manager understand the full picture.

[Answer]:

A

## Question 4: When a claim fails multiple rules
If a claim is both over the meal limit AND a duplicate, which decided_by should we return?

**Options:**
- A. Follow the priority in the docstring: FIN-008 (duplicate) wins over FIN-003 (deadline), and both win over meal limit issues. **(Recommended)** — The docstring says "refused if a duplicate... else refused if past the deadline", implying duplicate takes priority.
- B. Return the first rule that failed in check order.
- C. Return all failed rule IDs as a list.
- D. Other (please describe)

**Why I recommend A:** The docstring explicitly says a duplicate is "refused... with decided_by FIN-008" and the deadline is refused "else... with decided_by FIN-003", which creates a clear priority. The test "a duplicate wins over the deadline" confirms this.

[Answer]:

A

## Assumptions

I am assuming:

1. **Date format:** The expense_date string is always in YYYY-MM-DD format (ISO 8601), which can be parsed with `date.fromisoformat()`.

2. **Age calculation:** "30 days old" means the difference between today and expense_date is at most 30 days. If expense_date is 2026-11-09 and today is 2026-12-09, that's exactly 30 days and passes.

3. **Meal limit lookup:** If the grade is not in the meal_limit dict (empty string, unknown value, or missing key), there's no known limit, so the claim goes to manager_review.

4. **Empty earlier_claims:** If earlier_claims is an empty list, the duplicate check automatically passes (no duplicates exist).

5. **Check structure:** Each check dict has four keys: "rule_id" (like "FIN-001"), "name" (human-readable like "Meal limit"), "checked" (what was compared, as a string), and "passed" (boolean).

6. **Approval conditions:** A claim is approved only if all three rules pass. Otherwise:
   - If duplicate (FIN-008 fails): refused with decided_by "FIN-008"
   - Else if deadline (FIN-003 fails): refused with decided_by "FIN-003"
   - Else (meal limit fails or unknown): manager_review with decided_by ""

Please review these assumptions and let me know if any need adjustment.
