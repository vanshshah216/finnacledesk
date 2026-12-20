# Requirement Verification Questions for Module 5

Please answer each question below. Mark your chosen option (A-D or Other) and fill in the `[Answer]:` line.

---

## Question 1: HMAC signature encoding
The signature should be "64 lower-case hexadecimal characters". Should we encode the HMAC digest as hex before or after computing it?

**Options:**
- A. Compute HMAC-SHA256 (produces 32 bytes), then encode those bytes as 64 hex characters using `.hex()`. **(Recommended)** — This matches the standard approach and the test expectation.
- B. Encode the payload as hex first, then compute HMAC.
- C. Use base64 encoding instead of hex.
- D. Other (please describe)

**Why I recommend A:** HMAC-SHA256 produces a 32-byte digest. Converting those 32 bytes to hexadecimal gives 64 characters (2 hex digits per byte). The test shows a 64-character lowercase hex string, confirming this approach.

[Answer]:

---

## Question 2: Token validation order
When checking a token, should we validate the signature first or the expiry first?

**Options:**
- A. Validate the form and signature first, then check expiry. **(Recommended)** — This prevents timing attacks that could reveal whether an expired token had a valid signature.
- B. Check expiry first (faster), then validate signature.
- C. Check both simultaneously.
- D. Other (please describe)

**Why I recommend A:** If we check expiry first and return "expired" for an invalid signature, an attacker learns the signature was wrong. By checking signature first (with constant-time comparison), we ensure invalid tokens are rejected regardless of their expiry, preventing information leakage.

[Answer]:

---

## Question 3: Signature comparison timing
The rules say to use `hmac.compare_digest` to compare signatures. Should we also use it for other string comparisons in the token?

**Options:**
- A. Use `hmac.compare_digest` only for the signature; normal `==` is fine for claim_id, decision, and expiry. **(Recommended)** — Only the signature is secret; other fields are public data.
- B. Use `hmac.compare_digest` for all comparisons in the token for consistency.
- C. Use `hmac.compare_digest` for the signature and decision, but `==` for claim_id and expiry.
- D. Other (please describe)

**Why I recommend A:** Timing attacks matter when comparing secrets. The signature is secret (derived from the key), but claim_id ("EXP-0035"), decision ("approve"), and expiry (timestamp) are public information visible in the URL. Using constant-time comparison for public data adds no security and complicates the code.

[Answer]:

---

## Question 4: Database transaction handling
The rules say `record_decision()` doesn't commit, and `approvals.py` runs it inside its own transaction. Should we explicitly start a transaction in `record_decision()`?

**Options:**
- A. Don't start or commit any transaction in `record_decision()`. Just execute the UPDATE and return the row count. **(Recommended)** — The caller manages the transaction boundary.
- B. Start a transaction but don't commit it, letting the caller commit.
- C. Use a savepoint within the existing transaction.
- D. Other (please describe)

**Why I recommend A:** The docstring says "Don't commit: approvals.py runs this inside its own transaction." Looking at approvals.py, it calls `BEGIN IMMEDIATE`, then `record_decision()`, then `COMMIT` or `ROLLBACK`. Our function should just do the UPDATE and return, leaving transaction control to the caller.

[Answer]:

---

## Assumptions

I am assuming:

1. **Payload encoding:** The payload for the signature (e.g., "EXP-0035.approve.1795755245") is encoded as UTF-8 bytes before hashing, as stated in the sign() docstring.

2. **Token structure:** A valid token has exactly 4 parts separated by dots: `claim_id.decision.expires_at.signature`. The claim_id matches the pattern `EXP-\d+`, decision is exactly "approve" or "reject", expires_at is 1-12 digits, and signature is exactly 64 lowercase hex characters.

3. **Expiry check:** A token expires at its expiry time, not after. So if `now >= expires_at`, the token is expired. The test confirms this: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

4. **Invalid token returns:** When a token is invalid (wrong form or bad signature), `check_token` returns `("invalid", "", "")` with empty strings for claim_id and decision.

5. **UPDATE row count:** SQLite's `cursor.rowcount` after an UPDATE statement tells us how many rows were affected: 1 means the update succeeded (first click), 0 means no row matched the WHERE clause (already decided or claim doesn't exist).

6. **Status values:** The UPDATE sets `status` to the new_status ("approved" or "rejected") and `decided_by` to "manager", but only if the current status is "manager_review".

Please review these assumptions and let me know if any need adjustment.
