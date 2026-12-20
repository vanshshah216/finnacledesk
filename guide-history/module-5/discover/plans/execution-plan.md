# Execution Plan for Module 5

## Files to Change

### 1. `links.py`
**What:** Fill in four functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

**Why:** These functions implement the cryptographic security (HMAC-SHA256 signatures) and database atomicity (guarded UPDATE) that ensure manager approval links cannot be forged, tampered with, or used twice.

**How:**
1. `sign()`: Use Python's `hmac` module with `hashlib.sha256` to compute the HMAC, then convert to hex
2. `make_token()`: Join the claim_id, decision, and expires_at with dots, sign that string, and append the signature
3. `check_token()`: Split the token, validate its form with regex, recompute and compare the signature (using `hmac.compare_digest`), check expiry, and return the outcome
4. `record_decision()`: Execute one UPDATE with a WHERE clause checking both claim_id and status='manager_review', and return whether a row was changed

## Tests to Write

No new test files. The locked test file `tests/test_module5.py` already has:
- Signature tests (correct HMAC-SHA256 hex output, different inputs produce different signatures)
- Token creation and validation tests (good token works, changed characters refused, wrong key refused, bad form refused)
- Expiry tests (expired links refused, exactly-at-expiry is expired)
- "First click wins" tests (first click records, second click changes nothing, non-waiting claims never changed)

## What We Will Not Do

**Link generation UI:** The manager's web pages (`approval_pages.py`) already exist and call these functions. We don't build any new pages.

**Email notifications:** The system doesn't email links to the manager. That's in the full build, not this module.

**Link revocation:** Once a link is issued, it stays valid until it expires or is used. No "cancel all links for this claim" function.

**Audit logging:** The approval_requests table stores when each link was issued and decided, but we don't add extra audit fields like IP address or user agent.

**Multiple approvers:** One manager decides each claim. No "two signatures required" workflow.

**Key rotation:** The secret key in `data/approval.key` is created once and used forever. No key rotation or versioning.

## Order of Work

1. Implement `sign()` using `hmac.new()` with SHA256 and return `.hexdigest()`
2. Implement `make_token()` by joining the parts, calling `sign()`, and returning the full token
3. Implement `check_token()`:
   - Parse and validate the token format with regex
   - Recompute the signature and compare with `hmac.compare_digest()`
   - Check expiry
   - Return the appropriate outcome tuple
4. Implement `record_decision()`:
   - Execute the guarded UPDATE with status='manager_review' in the WHERE clause
   - Return True if rowcount is 1, False otherwise
5. Run the tests: `uv run pytest tests/test_module5.py`
6. Run all tests: `uv run pytest`
7. Run the end-to-end checks with `approvals.py list` and `decide`
8. Run `uv run check.py`

This is one unit of work: four functions that ensure approval links are secure and decisions are atomic.
