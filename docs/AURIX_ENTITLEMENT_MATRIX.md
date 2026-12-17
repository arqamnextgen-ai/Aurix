# AURIX Server-Side Entitlement Matrix & Access Governance

## 1. Many-to-Many Entitlement Architecture

Access in AURIX is **many-to-many**:
* A subscription plan grants a set of capabilities, quotas, and allowed model generations.
* A model generation declares which tiers may access it, its release status, and any extra risk permissions required.
* **Security Invariant:** Client-side UI state is untrusted. Modifying frontend selectors or DOM state cannot bypass server-side entitlement checks in [`aurix/subscriptions/entitlements.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/subscriptions/entitlements.py).

---

## 2. Model Family & Generation Access Matrix

| Model Identifier | Model Family | Generation | `FREE` | `PLUS` | `PRO` | `ULTRA` | `ULTRA_PRO` | `ENTERPRISE` | `DEV_API` | `RESEARCH` |
|---|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `aurix.origin.1.0` | `ORIGIN` | `1.0` | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** |
| `aurix.origin.2.0` | `ORIGIN` | `2.0 (Prev)`| ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.nova.1.0` | `NOVA` | `1.0` | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ |
| `aurix.quanta.1.0` | `QUANTA` | `1.0` | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | **ALLOWED** |
| `aurix.spectra.1.0` | `SPECTRA` | `1.0` | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.vector.1.0` | `VECTOR` | `1.0` | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ |
| `aurix.genesis.1.0` | `GENESIS` | `1.0` | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.synapse.1.0` | `SYNAPSE` | `1.0` | ❌ | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.entropy.1.0` | `ENTROPY` | `1.0` | ❌ | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | **ALLOWED** |
| `aurix.epoch.1.0` | `EPOCH` | `1.0` | ❌ | ❌ | ❌ | **ALLOWED** | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.apex.1.0` | `APEX` | `1.0` | ❌ | ❌ | ❌ | ❌ | **ALLOWED** | **ALLOWED** | ❌ | ❌ |
| `aurix.neurolearn.1.0`| `NEUROLEARN`| `1.0`| ❌ | ❌ | ❌ | ❌ | ❌ | **ALLOWED** | ❌ | **ALLOWED** |

---

## 3. High-Risk Tool & Operation Governance

A commercial subscription plan **does not override high-risk security policies**. 

Even if an Enterprise or Ultra Pro user accesses `aurix.vector.1.0` or `aurix.apex.1.0`, execution of destructive operations remains strictly governed by [`aurix/immunity/container_sandbox.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/immunity/container_sandbox.py) and the Zero-Trust AgentFirewall:

1. **Sandboxed Isolation:** Arbitrary bash, python code execution, and terminal commands execute inside isolated ephemeral scratch directories or containerized sandboxes. Direct host filesystem write access is blocked.
2. **Human-in-the-Loop (HITL) Gate:** Actions involving external financial transactions, email transmission, production code pushes, or external API modifications require explicit confirmation tokens before tool invocation.
3. **Emergency Containment:** If anomalous adversarial activity is detected, the Supreme Governor automatically revokes tool handles and halts agent loops without terminating the user session.
