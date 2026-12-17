# AURIX Subscription, Pricing & Commercial Architecture

## 1. Commercial Philosophy & Architecture
AURIX implements an **entitlement-driven monetization architecture**. Access to models, context lengths, parallel agent tasks, and multimodal generation quotas is strictly governed by server-side authorization in [`aurix/subscriptions/entitlements.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/subscriptions/entitlements.py).

* **Dual Currency Support:** Transparent pricing in both United States Dollar (USD) and Indian Rupee (INR).
* **Transparent Quotas:** Eliminates deceptive "unlimited" claims by publishing exact compute budgets and rate limits.
* **Air-Gapped & Free Core:** Ordinary users retain perpetual, zero-cost access to `aurix.origin.1.0` and local office document generation without requiring external credit cards or API keys.

---

## 2. Comprehensive Plan Pricing & Quota Matrix

| Subscription Plan | Monthly (USD) | Monthly (INR) | Annual Discount | Daily Messages | Monthly Token Budget | File Upload Limit | Multimodal Quotas (Images / Audio / Videos) | Parallel Tasks Limit |
|---|---|---|---|---|---|---|---|---|
| **`FREE`** (AURIX ORIGIN) | **$0.00** | **₹0** | 0% | 100 msgs/day | 500,000 | 10 MB | 10 / 15 / 0 | 1 task |
| **`PLUS`** (AURIX AI Plus) | **$20.00** | **₹1,699** | 17% | 500 msgs/day | 3,000,000 | 50 MB | 100 / 120 / 5 | 3 tasks |
| **`PRO`** (AURIX AI Pro) | **$50.00** | **₹4,199** | 20% | 2,000 msgs/day | 15,000,000 | 250 MB | 500 / 500 / 25 | 8 tasks |
| **`ULTRA`** (AURIX AI Ultra) | **$120.00** | **₹9,999** | 20% | 5,000 msgs/day | 45,000,000 | 1,000 MB | 1,500 / 2,000 / 100 | 20 tasks |
| **`ULTRA_PRO`** (Flagship APEX) | **$250.00** | **₹20,999** | 25% | 15,000 msgs/day | 150,000,000 | 5,000 MB | 5,000 / 10,000 / 300 | 50 tasks |
| **`ENTERPRISE`** | **$1,200.00+** | **₹99,999+** | 25% | 100,000 msgs/day | 1,000,000,000 | 25,000 MB | 25,000 / 50,000 / 2,000 | 250 tasks |
| **`DEVELOPER_API`** | Pay-as-you-go | Metered INR | 0% | 50,000 msgs/day | 50,000,000 | 500 MB | Metered / Metered / Metered | 30 tasks |
| **`RESEARCH_LAB`** | **$0.00 (Grant)** | **₹0 (Grant)** | 0% | 10,000 msgs/day | 100,000,000 | 2,000 MB | 1,000 / 1,000 / 100 | 20 tasks |

---

## 3. Plan Entitlements & Included Capabilities

### TIER 1: AURIX ORIGIN (FREE)
* **Target:** General users, students, personal inquiries.
* **Included Models:** `aurix.origin.1.0` (70B Balanced Foundation).
* **Entitlements:** Standard conversational AI, general question answering, natural writing, file analysis (PDF/DOCX/XLSX), office deliverable generation, and local execution.
* **Constraints:** No access to high-complexity coding models (`VECTOR`), formal math (`QUANTA`), or swarm consensus (`SYNAPSE`).

### TIER 2: AURIX AI PLUS
* **Target:** High-productivity individuals, students, writers.
* **Included Models:** `aurix.origin.1.0`, `aurix.origin.2.0` (Preview), `aurix.nova.1.0` (Fast edge).
* **Entitlements:** Sub-15ms fast inference, expanded 256k context window, real-time voice speech input, higher document file processing limits, and priority response generation.

### TIER 3: AURIX AI PRO
* **Target:** Full-stack developers, quantitative researchers, content creators.
* **Included Models:** `ORIGIN`, `NOVA`, `QUANTA` (1.0 Math/Proofs), `SPECTRA` (1.0 Multimodal Vision), `VECTOR` (1.0 Software Engineering), `GENESIS` (1.0 Agent Factory).
* **Entitlements:** Full AST code synthesis, multi-file software editing, sandboxed unit test execution, 3D interactive WebGL visualization, and API key provisioning.

### TIER 4: AURIX AI ULTRA
* **Target:** Technical leads, scientific researchers, workflow architects.
* **Included Models:** All Pro models plus `SYNAPSE` (1.0 Swarm Consensus), `ENTROPY` (1.0 Scientific Discovery), and `EPOCH` (1.0 1M Token Context Window).
* **Entitlements:** Multi-agent swarm consensus coordination, 1,000,000 token context corpus analysis, Bio-Lingua acoustic analysis, and in-silico simulation workflows.

### TIER 5: AURIX AI ULTRA PRO
* **Target:** Power engineering leadership, AI architects, enterprise specialists.
* **Included Models:** Direct access to `AURIX APEX 1.0` Flagship Frontier Cognitive Master.
* **Entitlements:** Unrestricted cross-domain synthesis, highest individual compute priority, extensive multi-agent coordination, and full artifact creation pipelines.

### TIER 6: AURIX ENTERPRISE
* **Target:** Corporations, government bodies, universities.
* **Included Models:** Full ecosystem access (`*`) including dedicated on-premise cluster deployment options.
* **Entitlements:** SAML/OIDC SSO, multi-tenant RBAC, cryptographic audit logs, custom SLAs, compliance guarantees, and dedicated compute endpoints.

### TIER 7: AURIX DEVELOPER / API
* **Target:** Software engineers and independent software vendors (ISVs).
* **Included Models:** `ORIGIN`, `NOVA`, `VECTOR`.
* **Entitlements:** Programmatic REST inference, developer API keys, token usage telemetry, rate limit tiers, and webhook dispatching.

### TIER 8: AURIX RESEARCH / LAB
* **Target:** Approved safety and academic researchers.
* **Included Models:** `ORIGIN`, `QUANTA`, `ENTROPY`, `NEUROLEARN` (`aurix.neurolearn.1.0`).
* **Entitlements:** Few-shot LoRA adapter distillation, continuous adaptation evaluation, active learning benchmarks, and anti-forgetting validation.
