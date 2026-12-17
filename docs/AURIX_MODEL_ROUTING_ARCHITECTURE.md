# AURIX Model Routing Architecture & Dynamic Auto-Router

## 1. Routing Pipeline Overview

The AURIX execution pipeline ensures that requests are dispatched to the most capable model generation allowed under the user's commercial tier, while maintaining deterministic zero-cloud fallback when external connectivity is absent:

```
[USER CHAT OR API REQUEST]
           |
           v
[Entitlement Verification] (aurix.subscriptions.EntitlementEngine)
           |
           +---> (Denied: Fallback to AURIX ORIGIN 1.0 with Disclosure Notice)
           |
           +---> (Granted)
           |
           v
[Auto Mode vs Direct Model Selection]
           |
    +------+------+
    |             |
    v             v
[Auto Mode]   [Direct Model: Validate Capability]
    |             |
    v             v
[Task Classifier] (Detects: Code, Math, Vision, Swarm, LongCtx, Docs)
    |
    v
[Route to Optimal Model Generation]
    * Code + Pro Tier   --> aurix.vector.1.0
    * Code + Free Tier  --> aurix.origin.1.0
    * Math + Pro Tier   --> aurix.quanta.1.0
    * Vision + Pro Tier --> aurix.spectra.1.0
    * Swarm + Ultra     --> aurix.synapse.1.0
    * 1M Ctx + Ultra    --> aurix.epoch.1.0
    * Flagship + UltraP --> aurix.apex.1.0
    * General / Edge    --> aurix.nova.1.0 or aurix.origin.1.0
           |
           v
[Execute via ModelProvider or Local Sandbox]
           |
           v
[Record Usage Telemetry] (Tokens prompt, completion, quota tracking)
```

---

## 2. Dynamic Auto-Routing Logic

Implemented in [`aurix/models/router.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/models/router.py):
The auto router analyzes the incoming prompt, active task mode, and the user's `SubscriptionTier`:

1. **Software & AST Programming:**
   * Detected keywords: `code`, `function`, `class`, `def`, `refactor`, `ast`, `git`, `python`, `typescript`.
   * **Pro / Ultra / Enterprise:** Dispatched to **`aurix.vector.1.0`** with reasoning explanation.
   * **Free / Plus:** Dispatched to **`aurix.origin.1.0`** with standard coding assistance.

2. **Formal Logic & Mathematics:**
   * Detected keywords: `proof`, `theorem`, `equation`, `formal logic`, `matrix`, `constraint`.
   * **Pro / Ultra / Enterprise:** Dispatched to **`aurix.quanta.1.0`** with formal verification reasoning.
   * **Free / Plus:** Dispatched to **`aurix.origin.1.0`**.

3. **Multimodal Vision & Screen Grounding:**
   * Detected keywords: `chart`, `diagram`, `screenshot`, `ui coordinate`, `bounding box`.
   * **Pro / Ultra / Enterprise:** Dispatched to **`aurix.spectra.1.0`**.
   * **Free / Plus:** Dispatched to **`aurix.origin.1.0`**.

4. **Multi-Agent Swarm Coordination:**
   * Detected keywords: `swarm`, `multi-agent`, `byzantine`, `consensus`, `p2p mesh`.
   * **Ultra / Enterprise:** Dispatched to **`aurix.synapse.1.0`**.
   * **Free / Plus / Pro:** Handled via single-agent **`aurix.origin.1.0`**.

5. **1,000,000 Token Context Corpuses:**
   * Detected keywords: `1m token`, `long context`, `entire codebase`, `novel`.
   * **Ultra / Enterprise:** Dispatched to **`aurix.epoch.1.0`**.
   * **Free / Plus / Pro:** Handled via standard 128k context on **`aurix.origin.1.0`**.

6. **Flagship Frontier Orchestration:**
   * Detected keywords: `flagship`, `frontier`, `complex master`.
   * **Ultra Pro / Enterprise:** Dispatched to **`aurix.apex.1.0`**.
   * **Other Tiers:** Handled via **`aurix.origin.1.0`**.

---

## 3. Transparent Fallback & Missing Dependency Disclosure

* **Deception Prohibition:** AURIX strictly forbids returning hallucinated or synthetic text as if a video or audio track had been created.
* **Provider Notice:** When a user triggers `video_gen` or `song_gen` without a configured downstream video or audio rendering engine, the router responds immediately with an actionable configuration guide directing the user to **Settings → Connected Integrations**.
* **Tier Downgrades:** When a Free tier user manually requests a premium model such as `aurix.apex.1.0`, the backend transparently responds with:
  `*(Plan Notice: 'aurix.apex.1.0' is reserved for higher subscription tiers. Your request is being handled by AURIX ORIGIN 1.0 under your current tier.)*`
  ensuring continuous task execution without unhelpful 500 errors.
