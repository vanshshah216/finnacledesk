"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: uppercase and collapse whitespace."""
    return " ".join(vendor.upper().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date
    expense_date_obj = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Step 3: Check FIN-001 meal limit by grade
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limit = rules["meal_limit"].get(grade)
    
    if meal_limit is None:
        fin001_passed = False
        fin001_checked = f"Grade '{grade}' has no known meal limit"
    else:
        fin001_passed = amount <= meal_limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{meal_limit:,.2f} for Grade {grade}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 deadline
    age_days = (today - expense_date_obj).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense age within deadline",
        "checked": f"{age_days} days old (from {claim['expense_date']}), limit is {max_age_days} days",
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 duplicate detection
    normalized_vendor = normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    is_duplicate = claim_key in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"Same vendor '{normalized_vendor}' and date {claim['expense_date']} as an earlier claim"
    else:
        fin008_checked = f"No matching earlier claim for '{normalized_vendor}' on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 6: Build the checks list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 7: Decide the outcome
    if not fin008_check["passed"]:
        # Duplicate wins over all other failures
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_check["passed"]:
        # Deadline failure (if not a duplicate)
        decision = "refused"
        decided_by = "FIN-003"
    elif all(c["passed"] for c in checks):
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # Anything else (meal limit failed or unknown) goes to manager review
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
