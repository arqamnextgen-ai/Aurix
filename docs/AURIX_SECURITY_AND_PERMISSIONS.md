# AURIX Security, Permissions, and Governance Architecture

## 1. Zero-Trust Security Philosophy
AURIX enforces defense-in-depth across every layer of the platform:
* **Least Privilege**: Agents and tools operate with the minimum necessary scope of authority.
* **Deterministic Containment**: Language models cannot grant themselves permissions, modify security policies, or execute privileged commands.
* **Secret Redaction**: API keys and authorization tokens are masked at rest, in transit, and across all log outputs (`aurix_sk_live_...`).
* **Path Traversal Defense**: All file creation, artifact reading, and download endpoints enforce directory containment strictly inside the designated `artifacts/` root directory.

---

## 2. Risk-Tiering & Human Approval Enforcement

| Risk Tier | Scope of Actions | Automation Policy | Override Policy |
| :--- | :--- | :--- | :--- |
| **LOW** | File reads in allowed roots, summarization, draft generation, timeline edits | Fully Automated | Can be cancelled by user at any time |
| **MEDIUM** | File edits, project compilation, local sandbox executions | Automated with audit logging | Full rollback available |
| **HIGH** | External messages, file deletions, payment authorizations, production deploys | **Strictly Halted** pending explicit human approval | Cannot be bypassed by agent prompts or autonomy settings |

### Consequential Action Guardrails
Actions involving the following domains ALWAYS require human sign-off:
1. Sending real emails, WhatsApp messages, or social media posts.
2. IRCTC Tatkal train and airline travel bookings (CAPTCHA and payment gates).
3. Deletion of files or database tables.
4. Deployment to production servers or remote repositories.

---

## 3. Directory Traversal & Artifact Pipeline Security
The `UniversalArtifactPipeline` ([`aurix/artifacts/pipeline.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/artifacts/pipeline.py)) defends against malicious path injection:
```python
def get_safe_path(self, filename: str) -> str:
    if ".." in filename or "/" in filename or "\\" in filename:
        raise ArtifactSecurityError(f"Directory traversal detected: {filename}")
    base = os.path.basename(filename)
    clean = re.sub(r"[^\w\.\-_]", "_", base)
    target_path = os.path.abspath(os.path.join(self.storage_root, clean))
    if not target_path.startswith(self.storage_root):
        raise ArtifactSecurityError(f"Directory traversal detected: {filename}")
    return target_path
```

* Arbitrary host filesystem paths are never returned to clients.
* Downloads require ephemeral or session-bound cryptographic tokens (`art_...`).
* Magic byte signatures (`%PDF`, `PK\x03\x04`, `ftyp`) verify format authenticity.

---

## 4. Device Fleet Access Controls
* Explicit device enrollment with hardware session tokens (`dev_tok_...`).
* Strict 15-device concurrent capacity limit preventing unauthorized cluster proliferation.
* Instant quarantine mechanism (`quarantine_device(device_id, reason)`) isolating suspect nodes.
* Full revocation support removing device credentials immediately.

---

## 5. Realistic Safety Disclaimer
AURIX does not claim to be "unhackable" or "infallible". Security is maintained through continuous monitoring, defense-in-depth, cryptographic auditing, and hard human-in-the-loop governance.
