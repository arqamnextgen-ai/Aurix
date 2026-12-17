# AURIX API Security & Credential Governance

## 1. Cryptographic Key Architecture

### Key Format Standard
All AURIX API keys follow the cryptographically secure pattern:
$$\mathbf{aurix\_sk\_}\{\text{env}\}\mathbf{\_}\{\text{32 bytes random base62/hex}\}$$

* `aurix_sk_live_...` for live production workloads.
* `aurix_sk_test_...` for test sandbox environments.

### Zero-Exposure Hash at Rest
1. **Entropy Generation:** Keys are generated on the server using `secrets.token_urlsafe(32)` providing $> 256$ bits of entropy.
2. **One-Time Secret Presentation:** The full plaintext secret is transmitted to the client strictly once in the creation response (`POST /v1/api-keys`).
3. **Irreversible Hashing:** The database stores only:
   * `key_id`: A public unique ID (e.g. `key_a8f9c1b2`)
   * `hashed_secret`: `sha256(secret_key)`
   * `prefix`: `aurix_sk_live_****...` (first 14 characters for UI identification)
4. **Log Sanitization:** Raw API keys are masked in all application logging and APM telemetry.

---

## 2. Authentication & Authorization Pipeline

```
Incoming Request: Authorization: Bearer <key>
                     |
                     v
             Extract Key Token
                     |
                     v
             Hash with SHA-256
                     |
                     v
             Lookup Hashed Key in Storage
                     |
          +----------+----------+
          |                     |
     [Not Found]             [Found]
          |                     |
          v                     v
     HTTP 401             Verify Status:
                          - If REVOKED -> HTTP 401 ("API key has been revoked")
                          - If EXPIRED -> HTTP 401 ("API key has expired")
                                |
                                v
                          Enforce Rate Limits (Sliding Window RPM)
                          - If Exceeded -> HTTP 429 ("Rate limit exceeded")
                                |
                                v
                          Verify Required Scope (e.g. "chat:write")
                          - If Missing -> HTTP 403 ("Insufficient permission")
                                |
                                v
                          Grant Access & Attach User Context
```

---

## 3. Rate Limiting & Resource Quotas
* **Per-Key RPM Enforcement:** Each key specifies an enforced request-per-minute (`rate_limit_rpm`) cap.
* **Monthly Token Quotas:** Cross-referenced against the account's subscription tier (`PlanDetails.token_budget_monthly`).
* **Tenant Isolation:** Users can only query, list, or revoke their own API keys. Attempting to access keys owned by another user returns HTTP 404 or 403.
