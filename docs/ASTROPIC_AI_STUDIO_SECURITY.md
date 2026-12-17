# ASTROPIC AI STUDIO: Security, Isolation & Privacy Architecture

> **Product**: ASTROPIC AI STUDIO  
> **Parent Ecosystem**: ASTROPIC  
> **Security Standard**: Enterprise Zero-Trust & Sandboxed Multi-Tenant Isolation  
> **Document Version**: 1.0.0

---

## 1. Threat Model & Security Invariants

ASTROPIC AI STUDIO is designed under the premise that user inputs, prompts, and generated code may contain adversarial injection attempts, malformed payloads, or attempts to access host resources. The platform enforces five non-negotiable security invariants:

1. **Host Isolation Invariant**: Code generated or submitted by users is never executed directly on the host system without sandboxing.
2. **Credential Privacy Invariant**: Third-party API keys, master credentials, and database secrets are never exposed in browser bundles, responses, or client-side storage.
3. **Deterministic Human Gate Invariant**: Autonomous agent workflows that execute destructive, irreversible, or high-cost operations must halt and await explicit human authorization.
4. **Zero-Retention Guarantee**: Prompts, intermediate tokens, and file attachments are processed ephemerally unless explicitly saved by the user to their local project workspace.
5. **Cross-Tenant Project Isolation**: Users and sessions can only access project workspaces for which they possess valid scoped credentials.

---

## 2. Sandboxed Code Execution Architecture

### 2.1 Python Execution Sandbox (`SandboxedCodeExecutor`)
- **Restricted Builtins**: Strips dangerous functions including `eval`, `exec`, `open`, `__import__`, `compile`, `globals`, `locals`, and `getattr`.
- **Allowed Libraries**: Safe computational, mathematical, and data structure utilities (`math`, `json`, `re`, `datetime`, `collections`).
- **Resource Constraints**:
  - Maximum CPU execution timeout: 5.0 seconds.
  - Standard I/O redirection: Captures stdout and stderr in-memory without disk writes.
  - Exception sanitization: Full tracebacks are caught and returned safely without leaking internal server paths.

### 2.2 Client-Side Web Sandbox
- Synthesized application prototypes (HTML/CSS/JS) run inside an isolated `<iframe>` configured with:
  ```html
  <iframe sandbox="allow-scripts" srcdoc="..." />
  ```
- **Disallowed Capabilities**: `allow-top-navigation`, `allow-same-origin`, `allow-modals`, `allow-popups`. The guest iframe cannot read parent cookies, localStorage, session tokens, or API credentials.

---

## 3. Credential Protection & API Key Management

- **Zero-Leak Vault**: External model provider keys (e.g. Gemini, OpenAI, Anthropic) reside exclusively on the server in encrypted environment variables or the zero-leak credential vault.
- **Client API Tokens**: ASTROPIC AI STUDIO generates scoped developer keys with the canonical prefix `aurix_sk_live_...`. Plaintext keys are hashed at rest using SHA-256 and only shown to the developer once upon initial creation.
- **Header Transport**: All client-to-server API communications require standard Bearer token authorization:
  ```http
  Authorization: Bearer aurix_sk_live_...
  ```

---

## 4. Rate Limiting & Quota Management

- **Sliding-Window Throttling**: Developer API keys are restricted to configured requests-per-minute (RPM) rates based on their subscription tier (e.g., Free: 15 RPM, Pro: 60 RPM, Enterprise: 300 RPM).
- **Excess Burst Rejection**: Requests exceeding quota limits receive HTTP 429 (`Too Many Requests`) with descriptive retry headers.
- **Token Accounting**: Prompts and completions are accounted for in real-time, preventing quota overrun or unauthorized compute consumption.

---

## 5. Audit Logging & Chained Provenance

- Every project modification, model invocation, agent workflow step, and code execution is recorded with:
  - Unique transaction identifier (`uuid4`).
  - UTC timestamp in ISO 8601 format.
  - Subsystem name and action type.
  - SHA-256 chained audit hash guaranteeing tamper-evident event trails.
