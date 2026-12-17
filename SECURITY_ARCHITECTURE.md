# AURIX SECURITY ARCHITECTURE

> Zero-Trust Security, Agent Firewall, Risk Classification, and Emergency Containment.

---

## 1. Fundamental Security Tenet

> **"The AI model is never the authority over permissions."**

LLMs are probabilistic reasoning systems susceptible to jailbreaks, prompt injection, hallucination, and goal drift. In Aurix, the AI generates **intents** and **proposed tool calls**, but **never directly executes them**. All requests must traverse a deterministic, non-bypassable security pipeline before any byte is written or any network packet is dispatched.

---

## 2. Security Pipeline

```
[Agent Emits Action Intent]
            │
            ▼
┌─────────────────────────────────────────────────┐
│ 1. IDENTITY & CAPABILITY CHECK                  │
│    - Validate Agent ID and Session Token        │
│    - Verify Agent is authorized for this tool   │
└───────────────────┬─────────────────────────────┘
                    │ Valid
                    ▼
┌─────────────────────────────────────────────────┐
│ 2. AGENT FIREWALL (DETERMINISTIC INTERCEPTOR)   │
│    - Parameter sanitization & path traversal check│
│    - Forbidden regex / pattern filtering        │
│    - Environment variable & secret leak check   │
└───────────────────┬─────────────────────────────┘
                    │ Clean
                    ▼
┌─────────────────────────────────────────────────┐
│ 3. RISK CLASSIFICATION ENGINE                   │
│    - Inspect action blast radius                │
│    - Assign Risk Tier: LOW, MEDIUM, HIGH, CRIT  │
└───────────────────┬─────────────────────────────┘
                    │
         ┌──────────┴──────────┐
         │                     │
   Tier <= MEDIUM        Tier >= HIGH
         │                     │
         ▼                     ▼
┌─────────────────┐   ┌───────────────────────────┐
│ SANDBOX GATE    │   │ 4. HUMAN APPROVAL QUEUE   │
│ - Ephemeral env │   │ - Interactive prompt      │
│ - Path jail     │   │ - Detailed diff & blast   │
│ - Process limits│   │ - Cryptographic sign-off  │
└────────┬────────┘   └────────────┬──────────────┘
         │                         │ Approved
         │ ◄───────────────────────┘
         ▼
┌─────────────────────────────────────────────────┐
│ 5. EXECUTION & IMMEDIATE VERIFICATION           │
└───────────────────┬─────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────┐
│ 6. CRYPTOGRAPHIC AUDIT LOG                      │
│    - SHA-256 hashed log record                  │
│    - Actor, timestamp, action, inputs, outputs  │
└─────────────────────────────────────────────────┘
```

---

## 3. Configurable Risk Classification Tiers

Every tool invocation is mapped to a strict risk classification tier. The tier determines whether autonomous execution is permitted or whether human sign-off is mandatory.

| Risk Tier | Autonomous Execution | Permitted Operations | Examples |
| :--- | :--- | :--- | :--- |
| **LOW** | ✅ Permitted | Read-only operations, search, public documentation lookup, internal summarization. | `read_file`, `web_search`, `list_directory`, `parse_ast`, `calculate_metrics` |
| **MEDIUM** | ✅ Permitted in Sandbox | Ephemeral workspace writes, local testing, branch creation, local sandbox compilation. | `write_scratch_file`, `run_pytest`, `git_checkout_branch`, `lint_code` |
| **HIGH** | ⚠️ Mandatory Human Approval | Operations that affect shared state, outbound communication, Git pushes, external PR creation. | `git_push`, `create_pull_request`, `send_email`, `send_webhook`, `update_env_config` |
| **CRITICAL** | 🚨 Mandatory Multi-Factor Approval | Permanent destruction, financial transactions, credential rotation, production deployment. | `delete_database`, `modify_iam_roles`, `spend_budget`, `deploy_production`, `execute_raw_os_script` |

---

## 4. The Agent Firewall

The **Agent Firewall** is an active deterministic layer sitting between the Agent Runtime and the Tool Execution subsystem:

1. **Path-Jailing (Chroot / Boundary Check)**:
   - File system tools are jailed to the authorized project directory (`$PROJECT_ROOT` or ephemeral sandbox).
   - Any path resolving to `..` outside the boundary, system directories (`/etc`, `C:\Windows`, `C:\Program Files`), or sensitive user files (`~/.ssh`, `~/.aws`, `~/.bashrc`) triggers an immediate hard violation.

2. **Secret Masking & Redaction**:
   - Outbound tool arguments and inbound results are continuously scanned for patterns matching API keys, JWTs, private keys, and passwords.
   - Detected secrets are redacted prior to logging and memory persistence.

3. **Command Whitelisting**:
   - Terminal/CLI execution tools reject raw string interpolation.
   - Only explicitly whitelisted binary commands (`git`, `pytest`, `npm`, `python -m unittest`) with validated arguments are permitted. Shell pipelines (`|`, `&&`, `;`) are prohibited in basic tools.

---

## 5. Emergency Containment ("Break-Glass")

Aurix implements an explicit, audited **Emergency Containment Protocol** rather than arbitrary backdoor logic.

### Triggers for Emergency Containment
- Detection of unauthorized privilege escalation attempts.
- Repeated sandbox escape or path-jail violations.
- Anomaly detector flagging abnormal rate of high-risk actions.
- Explicit human command (CLI `aurix halt --all`, Web UI Panic Button).

### Containment Actions
When Emergency Containment is engaged:
1. **Instant Session Termination**: All running agent execution loops are immediately canceled via OS-level signals (`SIGTERM` followed by `SIGKILL`).
2. **Token Revocation**: All active agent session tokens and temporary API credentials are instantaneously invalidated.
3. **Tool Freezing**: The Tool Registry locks, rejecting any incoming tool execution requests with `ERR_CONTAINMENT_ACTIVE`.
4. **Sandbox Isolation**: Ephemeral workspaces are preserved as read-only forensic snapshots for audit inspection.
5. **Admin Notification & Audit Lock**: The incident is permanently committed to the immutable audit log.

---

## 6. Auditability & Forensic Logging

Every action within Aurix generates an immutable JSON-Lines audit entry containing:
- `trace_id`: Distributed trace identifier.
- `session_id`: Session ID.
- `agent_id`: The specific agent responsible.
- `timestamp`: UTC ISO-8601 with microsecond precision.
- `risk_tier`: Assigned risk level.
- `action_type`: Tool invoked or policy evaluation.
- `parameters_sanitized`: Execution arguments with secrets redacted.
- `approval_record`: Approver ID, timestamp, and signature (if human approval was required).
- `verification_status`: Outcome of the empirical verification check.
- `hash`: SHA-256 integrity digest chained to the previous entry.
