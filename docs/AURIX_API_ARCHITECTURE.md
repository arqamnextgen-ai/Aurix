# AURIX API Architecture Specification

## 1. System Overview
The AURIX Developer API provides a high-performance, OpenAI-compatible REST API interface allowing client applications to interact with the entire AURIX model family without direct exposure of underlying cloud providers or local runtime infrastructure.

---

## 2. API Endpoints Specification

### A. Chat Completions
* **Method & Route:** `POST /v1/chat/completions`
* **Authentication:** `Authorization: Bearer aurix_sk_live_...`
* **Request Schema:**
  ```json
  {
    "model": "aurix-origin",
    "messages": [
      {"role": "system", "content": "You are AURIX, a frontier autonomous intelligence."},
      {"role": "user", "content": "Explain quantum superposition."}
    ],
    "temperature": 0.7,
    "max_tokens": 2048,
    "stream": false
  }
  ```
* **Response Schema:**
  ```json
  {
    "id": "chatcmpl-a9f82d14b8e",
    "object": "chat.completion",
    "created": 1728904800,
    "model": "aurix.origin.1.0",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "Quantum superposition is..."
        },
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 24,
      "completion_tokens": 156,
      "total_tokens": 180
    },
    "system_fingerprint": "fp_aurix_origin_v1"
  }
  ```

---

### B. Capabilities Matrix
* **Method & Route:** `GET /v1/capabilities`
* **Response Schema:**
  ```json
  {
    "object": "list",
    "data": [
      {
        "id": "conversational_ai",
        "name": "Conversational AI",
        "category": "Core Intelligence",
        "description": "Multi-turn conversational dialogue...",
        "status": "AVAILABLE",
        "supported_models": ["aurix.origin.1.0", "aurix.origin.2.0", "aurix.apex.1.0"],
        "provider_status": "Active on sovereign AURIX cognitive inference engine"
      }
    ]
  }
  ```

---

### C. Models Catalog
* **Method & Route:** `GET /v1/models`
* **Response Schema:**
  ```json
  {
    "object": "list",
    "data": [
      {
        "id": "aurix-origin",
        "object": "model",
        "created": 1728900000,
        "owned_by": "aurix",
        "display_name": "AURIX ORIGIN 1.0",
        "capabilities": ["chat", "reasoning", "document_generation"],
        "availability": "AVAILABLE",
        "pricing_tier": "Free / Developer / Pro",
        "version": "1.0.0",
        "access_requirements": "Free / Developer / Pro Tier"
      }
    ]
  }
  ```

---

### D. Usage & Rate Limits
* **Method & Route:** `GET /v1/usage`
* **Response Schema:**
  ```json
  {
    "user_id": "lead_architect",
    "tier": "developer_api",
    "tokens_prompt": 12500,
    "tokens_completion": 48200,
    "requests_today": 34,
    "daily_quota": 50000,
    "rate_limit_rpm": 60,
    "period_start": "2026-10-14T00:00:00Z",
    "period_end": "2026-10-14T23:59:59Z"
  }
  ```

---

### E. API Key Lifecycle Management
* **List Keys:** `GET /v1/api-keys`
* **Create Key:** `POST /v1/api-keys`
  ```json
  {
    "name": "Production Microservice",
    "tier": "developer_api",
    "scopes": ["chat:write", "models:read", "usage:read"],
    "rate_limit_rpm": 60
  }
  ```
* **Revoke Key:** `DELETE /v1/api-keys/{key_id}`

---

### F. SSE Streaming Protocol
When `stream: true` is included in `POST /v1/chat/completions`:
Returns `Content-Type: text/event-stream` with chunks:
```
data: {"id":"chatcmpl-...","object":"chat.completion.chunk","created":1728904800,"model":"aurix-origin","choices":[{"index":0,"delta":{"content":"Quantum"},"finish_reason":null}]}

data: {"id":"chatcmpl-...","object":"chat.completion.chunk","created":1728904800,"model":"aurix-origin","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}

data: [DONE]
```

---

## 3. Model Alias Resolution Standard

| Public Model Alias | Resolved Canonical Model ID | Family | Status | Description |
|---|---|---|---|---|
| `aurix-origin` | `aurix.origin.1.0` | `ORIGIN` | AVAILABLE | Default conversational and reasoning model |
| `aurix-nova` | `aurix.nova.1.0` | `NOVA` | AVAILABLE | Ultra-fast low latency edge model |
| `aurix-quanta` | `aurix.quanta.1.0` | `QUANTA` | AVAILABLE | Formal mathematics and logic model |
| `aurix-spectra` | `aurix.spectra.1.0` | `SPECTRA` | PREVIEW | Vision and multimodal reasoning |
| `aurix-vector` | `aurix.vector.1.0` | `VECTOR` | AVAILABLE | Code synthesis, AST transforms & debugging |
| `aurix-genesis` | `aurix.genesis.1.0` | `GENESIS` | AVAILABLE | Dynamic agent synthesis |
| `aurix-synapse` | `aurix.synapse.1.0` | `SYNAPSE` | AVAILABLE | Multi-agent swarm consensus |
| `aurix-entropy` | `aurix.entropy.1.0` | `ENTROPY` | AVAILABLE | Scientific discovery and research |
| `aurix-epoch` | `aurix.epoch.1.0` | `EPOCH` | AVAILABLE | 1M token episodic memory model |
| `aurix-apex` | `aurix.apex.1.0` | `APEX` | AVAILABLE | Frontier master cognitive orchestrator |
| `aurix-neurolearn` | `aurix.neurolearn.1.0` | `NEUROLEARN` | PREVIEW | Meta-learning & offline adaptation |

