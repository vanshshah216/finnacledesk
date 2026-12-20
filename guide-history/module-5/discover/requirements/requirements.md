# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that ensure manager approval links cannot be forged or reused. The manager decides whether to approve or reject a claim by clicking a link, and that decision is recorded exactly once, even if the manager clicks multiple times or if multiple people click different links for the same claim simultaneously. These guarantees are enforced in code, not by trusting the AI or the user interface.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures for tokens
The `sign(payload, key)` function computes an HMAC-SHA256 signature over the payload using the secret key and returns it as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 bytes before hashing. HMAC ensures the signature can only be created by someone who knows the key, and SHA-256 ensures the signature cannot be forged by trying variations.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns a specific 64-character hex string. Signing "a" and "b" with the same key produces different signatures. Signing "a" with two different keys produces different signatures. All characters in the signature are hex digits (0-9, a-f).

### FR2: Create signed tokens with claim ID, decision, and expiry
The `make_token(claim_id, decision, expires_at, key)` function creates a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots. The token allows the system to verify that the link was created by the desk (not forged) and hasn't been tampered with.

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with "EXP-0035.approve." and containing exactly 3 dots. `check_token()` accepts this token as valid.

### FR3: Validate tokens against forgery, tampering, and expiry
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Validation steps:**
1. **Form validation:** The token must have exactly 4 parts (claim_id, decision, expires_at, signature). The claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is 1-12 digits, and signature is exactly 64 lowercase hex characters. If the form is wrong, return `("invalid", "", "")`.

2. **Signature validation:** Recompute the signature over the first three parts and compare it with the provided signature using `hmac.compare_digest()` (constant-time comparison to prevent timing attacks). If they don't match, return `("invalid", "", "")`.

3. **Expiry validation:** If `now >= expires_at`, return `("expired", claim_id, decision)`.

4. If all checks pass, return `("ok", claim_id, decision)`.

**Test:** A token with any character changed (in claim_id, decision, expiry, or signature) is invalid. A token signed with a different key is invalid. A badly formed token (empty, missing parts, wrong decision word, etc.) is invalid. A token where `now >= expires_at` is expired (note: at the expiry time, not after). A well-formed, correctly signed, not-yet-expired token returns "ok".

### FR4: Record decisions atomically with "first click wins"
The `record_decision(conn, claim_id, new_status)` function records the manager's decision (approved or rejected) only if the claim is still waiting for review. It uses one SQL UPDATE statement with a WHERE clause that checks both the claim_id and that status is still "manager_review". The UPDATE sets `status` to the new_status and `decided_by` to "manager". The function returns `True` if the UPDATE changed a row (this click was first) or `False` if it changed nothing (already decided).

**Atomicity:** This is a guarded UPDATE: the WHERE clause acts as a lock condition. If two clicks arrive simultaneously, only one will find `status = 'manager_review'` and change it; the other will find the status already changed and do nothing. The row count (`cursor.rowcount`) tells us which happened.

**Transaction management:** The function does NOT commit. The caller (`approvals.py`) manages the transaction: it starts the transaction, calls `record_decision()`, checks the return value, updates other tables if needed, then commits or rolls back. This keeps transaction control in one place.

**Test:** The first call to `record_decision()` for a claim with status "manager_review" returns `True` and updates the status and decided_by. A second call with a different new_status returns `False` and changes nothing. A call for a claim not in "manager_review" status returns `False` and changes nothing.

## Guardrails

### GR1: Links cannot be forged or tampered with
Every token carries an HMAC-SHA256 signature computed with a secret key (`data/approval.key`) that only the desk knows. The signature covers the claim_id, decision, and expiry, so changing any part of the token breaks the signature. An attacker cannot create a valid token without the key, and cannot modify an existing token without detection.

**Enforcement:** The `check_token()` function recomputes the signature and compares it with `hmac.compare_digest()`, a constant-time comparison that prevents timing attacks (an attacker cannot measure how long the comparison takes to learn how many characters matched). Any mismatch returns "invalid", and the decision is not recorded.

**Test:** Changing a single character anywhere in the token (claim ID, decision, expiry, or signature) makes it invalid. A token signed with a different key is invalid.

### GR2: Only the first decision is recorded; subsequent clicks change nothing
The `record_decision()` function uses one SQL UPDATE with a WHERE clause: `... WHERE claim_id = ? AND status = 'manager_review'`. This WHERE clause acts as a gate: only one UPDATE can pass through, because once it succeeds, the status is no longer "manager_review". The row count tells us whether we were first (rowcount=1) or second (rowcount=0).

**Why this matters:** If the manager accidentally clicks Approve twice, or clicks Approve and then Reject, or if two managers open the same link and click at the same moment, only the first decision sticks. The database ensures this atomically; the code doesn't need explicit locking or timing checks.

**Enforcement:** The UPDATE is atomic (a single SQL statement), and the WHERE clause checks the status as part of the update. There is no separate read-then-write, which could have a race condition where two clicks both read "manager_review" and both try to write.

**Test:** Two calls to `record_decision()` for the same claim, with different new_status values, result in only the first decision being recorded. The second call returns `False` and the status remains what the first call set it to.

## How Requirements Will Be Tested

1. **Signature generation:** `test_the_signature_is_hmac_sha256_in_hex` confirms the signature function produces the expected 64-character hex string for a known input, and that different inputs or keys produce different signatures.

2. **Token creation:** `test_a_good_link_works` confirms `make_token()` produces a 4-part token that `check_token()` accepts as valid.

3. **Forgery protection:** `test_a_changed_letter_is_refused` confirms that changing any part of the token makes it invalid. `test_a_link_signed_with_another_key_is_refused` confirms tokens from other keys are rejected.

4. **Form validation:** `test_a_badly_formed_token_is_refused` confirms empty strings, incomplete tokens, wrong decision words, and nonsense are all invalid.

5. **Expiry:** `test_an_expired_link_is_refused` confirms that tokens at or after their expiry time return "expired".

6. **First click wins:** `test_the_first_click_records_the_decision` confirms the first call updates the database. `test_a_second_click_changes_nothing` confirms the second call returns `False` and leaves the status alone.

7. **Status gate:** `test_a_claim_that_is_not_waiting_is_never_changed` confirms that claims not in "manager_review" status are never updated, even if the token is valid.

8. **End-to-end:** Use `approvals.py list` to see a waiting claim with its links, then `approvals.py decide` to click the Approve link twice, confirming the first prints "Decision recorded" and the second prints "Decision already recorded".

9. **Integration:** Run all earlier modules' tests to confirm nothing broke.
