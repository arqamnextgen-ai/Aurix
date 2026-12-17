# AURIX Plugin & Connector Security Architecture

## 1. Zero-Trust Invariants
1. **Frontend Isolation**: Credentials (OAuth tokens, API keys, client secrets) are **never** returned to client-side JavaScript. Only securely masked fingerprints (e.g. `sk-a...9f12`) are exposed.
2. **Backend Vault Storage**: Raw credentials reside exclusively within the backend memory vault ([`aurix/plugins/connector_ecosystem.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/plugins/connector_ecosystem.py)) and encrypted persistent vaults.
3. **Explicit User Authorization**: No connector is active until the user explicitly saves valid authorization tokens.
4. **Least-Privilege Scopes**: Connectors declare explicit `required_scopes`. Requests exceeding granted scopes are rejected with `HTTP 403 Forbidden`.
5. **Deterministic Revocation**: Disconnecting any plugin immediately purges raw credentials from the backend vault and flags subsequent actions as unauthorized.

---

## 2. Threat Modeling & Mitigations

### 2.1 Prompt Injection Protection
- External plugin outputs are treated as untrusted data strings.
- Plugin responses cannot inject unauthorized system instructions or escalate privileges.

### 2.2 Rate Limiting & Resource Exhaustion
- Connectors enforce configurable rate limits per minute (`rate_limit_per_min`).
- Background calls execute with strict timeout ceilings (default: 30 seconds).

### 2.3 Comprehensive Audit Logging
Every connector event is recorded in immutable audit logs:
```json
{
  "timestamp": "2026-10-14T08:45:00.000Z",
  "user_id": "default_user",
  "connector_id": "openai_models",
  "action": "chat_completion",
  "status": "SUCCESS",
  "details": { "params_keys": ["prompt", "model"] }
}
```
Audit logs are queryable via `GET /api/plugins/audit`.
