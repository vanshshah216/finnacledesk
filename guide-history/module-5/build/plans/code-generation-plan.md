# Code Generation Plan for Module 5

## Step 1: Import the required modules
- [x] Import `hmac` from the standard library for HMAC signature generation
- [x] Import `hashlib` from the standard library for SHA256
- [x] Import `re` from the standard library for token pattern validation
- [x] `sqlite3` is already imported in the given file

## Step 2: Implement sign()
- [x] Define `sign(payload: str, key: bytes) -> str`
- [x] Encode the payload as UTF-8 bytes: `payload.encode("utf-8")`
- [x] Create the HMAC: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest: `.hexdigest()` (automatically lowercase)
- [x] This produces exactly 64 hex characters (32 bytes → 64 hex digits)

## Step 3: Implement make_token()
- [x] Define `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

## Step 4: Implement check_token() - Part A: Parse and validate form
- [x] Define `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expires_at_str, signature = parts`
- [x] Validate the form with a regex or manual checks:
  - `claim_id` matches `EXP-\d+` (starts with "EXP-" followed by digits)
  - `decision` is exactly "approve" or "reject"
  - `expires_at_str` is 1-12 digits (use `.isdigit()` and length check)
  - `signature` is exactly 64 lowercase hex characters (all in "0123456789abcdef")
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert expires_at_str to int: `expires_at = int(expires_at_str)`

## Step 5: Implement check_token() - Part B: Verify signature
- [x] Rebuild the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using constant-time comparison: `hmac.compare_digest(signature, expected_sig)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - Part C: Check expiry
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision()
- [x] Define `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
- [x] Execute the guarded UPDATE:
  ```python
  cursor = conn.execute(
      "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'",
      (new_status, "manager", claim_id)
  )
  ```
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, `False` otherwise
- [x] Do NOT call `conn.commit()` - the caller owns the transaction

## Step 8: Verify the implementation
- [x] Check that `sign()` uses `hmac` with SHA256 and returns lowercase hex
- [x] Check that `make_token()` joins with dots and appends the signature
- [x] Check that `check_token()` validates form, signature (with `hmac.compare_digest`), and expiry in that order
- [x] Check that `record_decision()` uses one UPDATE with the status check in the WHERE clause
- [x] Check that no function commits the database connection
- [x] Check that no function prints, logs, or returns the secret key
