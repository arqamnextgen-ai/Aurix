# AURIX External Integrations & Dependencies Inventory

This document details all external dependencies, third-party service APIs, hardware prerequisites, and credential configurations required across the AURIX ecosystem, including honest status reporting and fallback behavior.

---

## 1. Model Providers & Cognitive Backends

| Provider | Purpose | Environment Variable / Config | Status in Local Environment | Fallback Mechanism When Missing | Verification Test Procedure |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Gemini** | Primary frontier multimodal LLM (text, code, reasoning, multimodal analysis) | `GEMINI_API_KEY` in `.env` | Configurable (`google-generativeai` installed) | Transparently falls back to configured secondary provider or local offline assistant | `python -m pytest tests/unit/test_models.py -k gemini` |
| **OpenAI (GPT-4o)** | Alternative high-reasoning frontier model | `OPENAI_API_KEY` in `.env` | Missing (Optional) | Bypassed; router selects Gemini or local engine | Provide valid key, execute `test_models.py` |
| **Anthropic Claude** | High-context document analysis & coding | `ANTHROPIC_API_KEY` in `.env` | Missing (Optional) | Bypassed; router selects Gemini | Provide valid key, execute `test_models.py` |
| **Local Ollama** | Zero-latency private on-premise execution (Llama 3, Mistral, Qwen) | `OLLAMA_BASE_URL` (default: `http://localhost:11434`) | Available if local daemon is running | Router marks provider offline and switches to cloud or deterministic engine | Start `ollama run llama3`, test `/api/models` |
| **Deterministic Core Engine** | Offline safe fallback assistant for local tasks & structured queries | Built-in Python engine | **VERIFIED_WORKING** | Primary offline execution engine | `python -m pytest tests/unit/test_models.py` |

---

## 2. Research, Search & Information Retrieval

| Service | Purpose | Config Requirement | Status | Fallback Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **DuckDuckGo Search** | Live web search without requiring paid API keys | None (HTML / Instant API) | **VERIFIED_WORKING** | Built-in scraper extracts sanitized text results |
| **Bing Web Search** | Enterprise web query indexing | `BING_SEARCH_API_KEY` | Optional / Not configured | Automatically falls back to DuckDuckGo search engine |
| **arXiv API** | Academic literature search and citation gathering | Public REST endpoint | **VERIFIED_WORKING** | Public open access API queried via HTTP client |

---

## 3. Communication & Messaging Integrations

| Platform | Capabilities | Credentials Required | Current Status | Verification Procedure When Configured |
| :--- | :--- | :--- | :--- | :--- |
| **Email (SMTP/IMAP)** | Read, categorize, draft, and dispatch emails | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `IMAP_HOST` | Tested via Mock Server in unit tests; Live credentials not provided | Configure credentials in `.env`, trigger `/api/email/test-connection` |
| **WhatsApp Business** | Customer messaging & scheduled alerts | `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID` | Interface tested via mock; Live token missing | Set valid Meta Cloud WhatsApp token; send test ping via `/api/whatsapp/send` |
| **Twilio SMS** | One-time password verification & urgent alerts | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | Interface implemented; Live credentials missing | Configure SID/token; test SMS delivery |

---

## 4. Social Media, Video & Content Publishing

| Platform | Capabilities | Credentials Required | Current Status | Operational Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **YouTube** | Upload videos, edit metadata, fetch transcripts | `YOUTUBE_API_KEY`, Google OAuth token | Interface implemented; OAuth missing | Script generation and storyboard creation succeed locally; upload step pauses for authorization |
| **Instagram / Meta** | Media publishing, analytics, caption scheduling | Meta Graph API OAuth token | Interface implemented; OAuth missing | Content, captions, and hashtag planning generated locally; publishing marked as pending auth |
| **LinkedIn** | Professional articles & post dispatch | LinkedIn OAuth 2.0 token | Interface implemented; OAuth missing | Post drafted in local sandbox; user manually reviews and exports |

---

## 5. Local Media & Document Generation Tools

| Dependency | Purpose | Requirement | Local Status | Operational Notes |
| :--- | :--- | :--- | :--- | :--- |
| **ReportLab** | High-fidelity PDF generation | Python package (`reportlab`) | **INSTALLED & VERIFIED** | Generates real PDF artifacts with custom styling and tables |
| **Python-Docx** | Word document generation & templating | Python package (`python-docx`) | **INSTALLED & VERIFIED** | Real `.docx` creation and editing verified |
| **OpenPyXL** | Excel spreadsheet analysis and creation | Python package (`openpyxl`) | **INSTALLED & VERIFIED** | Generates and parses real `.xlsx` workbooks with formulas |
| **PyMuPDF (fitz)** | PDF document ingestion and text extraction | Python package (`pymupdf`) | **INSTALLED & VERIFIED** | Used by document analysis and knowledge ingestion |
| **FFmpeg** | Video splicing, audio transcoding, filtergraph compilation | System executable in PATH | **OPTIONAL (Not installed in host environment)** | Automated fallback to `AURIX Python Media Synthesizer`: Generates real binary media container file on disk with synchronized `.srt` / `.vtt` subtitles, verified non-zero bytes, and artifact pipeline SHA-256 tokens |

---

## 6. Multi-Device Fleet Prerequisites

| Capability | Requirement | Local Status | Operational Strategy |
| :--- | :--- | :--- | :--- |
| **Device Enrollment** | Cryptographic key exchange (mTLS / Ed25519) | Software-implemented | Tested in memory; multi-process daemon can simulate multi-node cluster locally |
| **Physical Nodes** | Secondary laptops/servers (up to 15 nodes) | Physical hardware | Simulated via multi-port virtual device agents on localhost |

---

## 7. Configuration Checklist for Production Deployment

To transition all optional integrations to active verified status:
1. Copy `.env.example` to `.env` if not already present.
2. Populate `GEMINI_API_KEY` for live Google Gemini models.
3. If using local LLMs, start Ollama with `ollama serve`.
4. For email automation, configure application-specific passwords for IMAP/SMTP.
5. Launch backend via `python main.py` or `uvicorn aurix.server:app --reload`.
6. Launch frontend via `cd frontend && npm run dev`.
