# AURIX Live: System Architecture & Technical Implementation
**Milestone**: M57  
**Module Package**: `aurix.live`  
**Frontend Component**: `frontend/src/components/AurixLiveOverlay.tsx`  

---

## 1. System Architecture Overview

AURIX Live bridges real-time client-side media capture (Web Audio API, Web Speech API, MediaDevices) with backend multimodal AI engines (Gemini 1.5 Flash and offline cognitive vision engines) across low-latency WebSockets and REST channels.

```
+-----------------------------------------------------------------------------------+
|                        AURIX Frontend (React 19 / TypeScript)                     |
|                                                                                   |
|   +---------------------------------------------------------------------------+   |
|   | Chat Composer Toolbar: [Voice Call] [Live Video]                          |   |
|   +---------------------------------------------------------------------------+   |
|                                     |                                             |
|                                     v                                             |
|   +---------------------------------------------------------------------------+   |
|   | AurixLiveOverlay: Audio Waveform Canvas, Video Preview, Screen Capture    |   |
|   | Web Speech Recognition | Web Speech Synthesis | Real-Time Subtitles Drawer |   |
|   +---------------------------------------------------------------------------+   |
+--------------------------------------|--------------------------------------------+
                                       |
                REST (/api/live/*)     |    WebSocket (/ws/live/{session_id})
                                       v
+-----------------------------------------------------------------------------------+
|                            AURIX Backend (FastAPI / Python)                       |
|                                                                                   |
|   +--------------------------+  +------------------------+  +-----------------+   |
|   | AurixLiveSessionManager  |  | RealTimeAudioPipeline  |  | LiveVision      |   |
|   | • FSM Lifecycle State    |  | • 16-bit PCM Framing   |  |   Adapter       |   |
|   | • Heartbeat & Timeout    |  | • Energy-based VAD     |  | • Base64 Decode |   |
|   | • Context Preservation   |  | • Barge-In Detector    |  | • Gemini 1.5    |   |
|   +--------------------------+  +------------------------+  |   Flash Vision  |   |
|                 |                            |              | • Cognitive     |   |
|                 v                            v              |   Fallback      |   |
|   +------------------------------------------------------+  +-----------------+   |
|   | LiveSessionSecurityPolicy & MediaPermissionManager   |           |            |
|   | • Zero-Retention Buffer Wipe | Rate Throttling       |           |            |
|   | • Explicit Mic/Camera/Screen Grant Audit Log         |<----------+            |
|   +------------------------------------------------------+                        |
|                                      |                                            |
|                                      v                                            |
|   +---------------------------------------------------------------------------+   |
|   | Universal Tool Gateway: AurixLiveTool (name="live_multimodal_core")       |   |
|   +---------------------------------------------------------------------------+   |
+-----------------------------------------------------------------------------------+
```

---

## 2. Component Details

### 2.1 `aurix.live.session_manager.AurixLiveSessionManager`
- Manages active in-memory `LiveSession` instances.
- Maintains short-lived cryptographically secure tokens (`secrets.token_urlsafe(24)`).
- Coordinates state transitions across `CONNECTING`, `LISTENING`, `THINKING`, `SPEAKING`, `MUTED`, and `ENDED`.
- Maintains turn history and bridges live spoken turns back to the conversational agent memory.

### 2.2 `aurix.live.audio_pipeline.RealTimeAudioPipeline`
- Ingests raw 16-bit PCM buffers.
- Calculates Root Mean Square (RMS) energy:
  $$\text{RMS} = \frac{1}{32768}\sqrt{\frac{1}{N}\sum_{i=1}^N x_i^2}$$
- Compares against `vad_energy_threshold` (default `0.02`).
- Detects user barge-in when energy exceeds threshold for $\ge 2$ consecutive chunks while the agent is in `SPEAKING` state, immediately emitting `barge_in` interrupt signals.

### 2.3 `aurix.live.vision_adapter.LiveVisionAdapter` & `VideoFrameProcessor`
- Accepts base64 encoded JPEG or PNG image strings from browser canvas.
- Strips data URI headers and loads in-memory via PIL `Image.open(io.BytesIO(raw_bytes))`.
- Downsamples frames exceeding 1280px to optimize transport and processing speed.
- Formulates multimodal queries for Gemini 1.5 Flash (`genai.GenerativeModel("gemini-1.5-flash")`).
- Provides deterministic cognitive vision fallback if API keys are not configured.

### 2.4 `aurix.live.security_policy.LiveSessionSecurityPolicy`
- Tracks granted permissions (`MICROPHONE`, `CAMERA`, `SCREEN_SHARE`).
- Throttles incoming frame uploads (maximum 60 frames per minute).
- Purges all data buffers and references upon session close (`purge_session_security()`), ensuring compliance with zero-retention privacy mandates.

### 2.5 `frontend/src/components/AurixLiveOverlay.tsx`
- Renders an interactive modal with full-screen or minimized PIP capability.
- Draws real-time radial audio waveform energy using Web Audio API `AudioContext` and `AnalyserNode`.
- Binds `<video>` element to `navigator.mediaDevices.getUserMedia` and `navigator.mediaDevices.getDisplayMedia`.
- Implements speech recognition and speech synthesis with automatic interruption.
- Flips camera between front (`user`) and rear (`environment`).
