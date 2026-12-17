# AURIX Live: Real-Time Voice, Video & Multimodal Conversation Specification
**Milestone**: M57  
**Status**: Realized & Production Verified  
**Integration**: Main Chat Composer (`frontend/src/components/ChatInterface.tsx`), `AurixLiveOverlay.tsx`, WebSocket `/ws/live/{session_id}`, FastAPI Endpoints (`/api/live/*`), Model Router, and Universal Tool Gateway.

---

## 1. Executive Summary & Vision

AURIX Live provides low-latency, bi-directional conversational AI featuring real-time spoken audio, streaming speech synthesis, camera and screen vision processing, and barge-in interruption handling directly integrated into the primary AURIX chat composer.

Users can converse with AURIX via microphone, toggle on their camera to point at real-world objects, documents, errors, or devices, or share their screen for instant technical assistance, with live captions, transcript preservation, and zero-retention security guarantees.

---

## 2. Core Capabilities

### 2.1 Real-Time Voice Conversation
- **Direct Composer Integration**: Two dedicated action buttons (`[Voice Call]` and `[Live Video]`) embedded inside the chat composer action toolbar.
- **Natural Turn-Taking & Barge-In**: Employs energy-based Voice Activity Detection (VAD). If the user speaks while AURIX is speaking, audio synthesis is cancelled immediately (`speechSynthesis.cancel()`), returning AURIX to the `LISTENING` state without lag.
- **Multilingual Support**: Supports English (`en`), Hindi (`hi`), Spanish (`es`), French (`fr`), German (`de`), and Japanese (`ja`) with localized speech recognition and synthesis voices.
- **Context Continuity**: All turns and transcripts generated during a live voice call are synchronized directly into the active chat session upon completion.

### 2.2 Real-Time Video Conversation
- **Camera Stream Ingestion**: Captures camera video feeds using browser `navigator.mediaDevices.getUserMedia`.
- **Dual Camera Switching**: Supports front (`user`) and rear (`environment`) camera flipping on mobile and multi-camera devices.
- **Multimodal Visual Reasoning**: Periodically samples camera keyframes (or on-demand during spoken questions) and evaluates visual attributes via Gemini 1.5 Flash multimodal vision or the offline deterministic cognitive vision analyzer.
- **Live Captions & Self-View**: Displays real-time live captions overlay and an interactive preview window.

### 2.3 Live Screen & Content Understanding
- **Screen Share Capture**: Allows users to share their entire desktop or application window via `navigator.mediaDevices.getDisplayMedia`.
- **Application & Code Diagnostics**: Interprets terminals, IDE code, architecture diagrams, and error traces visible on the shared display.
- **Immediate Termination**: Prominent banner indicator with instant one-click termination of screen capture.

### 2.4 Zero-Retention Security & Ephemeral Memory
- **No Disk Retention by Default**: Media buffers (PCM audio frames, JPEG camera frames, screen snapshots) are processed in ephemeral memory and discarded immediately after inference.
- **Session Purge Gate**: When the session ends, `LiveSessionSecurityPolicy.purge_session_security()` revokes all permission grants and zeroes memory references.
- **Explicit Permission Enforcement**: Microphone, camera, and display media access require explicit user authorization.

---

## 3. API & Protocol Endpoints

| Endpoint | Method / Protocol | Description |
| :--- | :--- | :--- |
| `/api/live/session/start` | POST | Initializes a new live session with short-lived session token and permissions. |
| `/api/live/session/end` | POST | Terminates session, releases locks, and executes zero-retention memory purge. |
| `/api/live/frame` | POST | Ingests camera/screen frame (base64) and performs multimodal visual reasoning. |
| `/api/live/message` | POST | Ingests finalized user speech turn and synthesizes conversational AI response. |
| `/api/live/session/control` | POST | Toggles microphone mute, camera on/off, screen share, or barge-in interrupt. |
| `/api/live/session/{id}/status` | GET | Returns real-time session health, state machine, and peripheral telemetry. |
| `/ws/live/{session_id}` | WebSocket | Low-latency bi-directional stream for events (`user_speech_final`, `agent_speech`, `barge_in`, `frame_snapshot`, `ping`/`pong`). |

---

## 4. Finite State Machine (FSM)

```mermaid
stateDiagram-v2
    [*] --> CONNECTING: start_session()
    CONNECTING --> LISTENING: WebSocket Handshake Complete
    LISTENING --> THINKING: User Speech Detected / Frame Ingested
    THINKING --> SPEAKING: AI Synthesis Ready
    SPEAKING --> LISTENING: Speech Synthesis End
    SPEAKING --> LISTENING: User Barge-In Interruption
    LISTENING --> MUTED: Mic Mute Toggle
    MUTED --> LISTENING: Mic Unmute Toggle
    LISTENING --> ENDED: end_session()
    SPEAKING --> ENDED: end_session()
    ENDED --> [*]
```
