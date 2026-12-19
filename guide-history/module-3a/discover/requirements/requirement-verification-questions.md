# Requirement Verification Questions - Module 3a

## Question 1: Handling claims when employee ID is not in the CSV
When an employee exists (like E999 in the test) but has no claims in `expense_claims.csv`, what should the tool return?

A. An empty list `[]` (recommended)  
B. An error message saying "No claims found"  
C. A JSON object with a message field  
D. Other (please describe)

**Why I recommend A:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list, which is clean and consistent. It treats "employee with no claims" and "unknown employee" the same way, which is simpler for the AI model to understand.

[Answer]:A

## Question 2: Error handling when CSV file is missing or corrupted
If `data/expense_claims.csv` is missing or cannot be read, should the tool:

A. Raise an exception that stops the tool call  
B. Return an empty list (recommended)  
C. Return an error in the JSON response  
D. Other (please describe)

**Why I recommend A:** The CSV is essential data. If it's missing, something is wrong with the deployment, and failing loudly is better than silently returning empty results that look like "no claims."

[Answer]:A

## Question 3: Date field formats in the tool's description
The expense_date in the CSV is already in YYYY-MM-DD format. Should the tool's description to the AI model mention:

A. That dates are in YYYY-MM-DD format (recommended)  
B. That dates are ISO format  
C. Just say "date" without specifying format  
D. Other (please describe)

**Why I recommend A:** YYYY-MM-DD is explicit and matches the success criteria requirement. The AI model benefits from knowing the exact format it will receive.

[Answer]:A

## Question 4: Order of claims when multiple claims have the same submitted_on date
When sorting "newest first" by submitted_on, if two claims have the same date, should we:

A. Use any stable sort (keep CSV order as secondary sort)  
B. Also sort by claim_id descending as a tiebreaker (recommended)  
C. Also sort by expense_date descending as a tiebreaker  
D. Other (please describe)

**Why I recommend B:** claim_id appears to be sequential (EXP-0027, EXP-0029, etc.), so higher numbers are likely newer. This gives a predictable, consistent order.

[Answer]:B

## Question 5: Should the tool validate that employee_id in meta is in employees.csv?
Before filtering claims, should the tool check if the asker exists in `employees.csv`?

A. No, just filter claims by employee_id (recommended)  
B. Yes, and return an error if the employee doesn't exist  
C. Yes, but return an empty list if the employee doesn't exist  
D. Other (please describe)

**Why I recommend A:** The test expects E999 (not in employees.csv) to return an empty list, not an error. The tool's job is to return claims, and "no claims for this employee" is a valid answer, whether the employee exists or not.

[Answer]:A

## Question 6: Fields to include in the returned JSON
The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should the tool return:

A. All fields from the CSV (recommended)  
B. Only the fields mentioned in the test: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on  
C. All fields except decided_by  
D. Other (please describe)

**Why I recommend A:** More data is usually better for the AI model to work with. The test checks for specific fields but doesn't forbid others. Including all fields gives the model complete information about each claim.

[Answer]:

A

## Assumptions

1. **CSV structure is stable:** The CSV files (`expense_claims.csv` and `employees.csv`) have the headers and structure shown in the sample data, and this won't change during testing.

2. **Amounts are in rupees:** The task says "amounts in rupees" and the sample data shows values like 650, 900, etc., which I'll treat as rupee amounts (not formatted with currency symbols).

3. **No concurrent updates:** While the tool is running, the CSV file won't be modified. This is a reasonable assumption for a local laptop tool that reads the file fresh each time.

4. **submitted_on is the sort field:** When the task says "newest first," it means sorted by the `submitted_on` date, not the `expense_date`, since submitted_on represents when the claim entered the system.

5. **Tool is read-only:** The tool only reads and returns claims; it doesn't modify, approve, or delete them. This matches the locked tests which only test reading.
