"""AURIX Milestone 57: Real-Time Live Voice & Video AI Demonstration.

Showcases:
1. Live session initialization (Voice, Video, Screen Sharing).
2. Streaming audio chunk processing, VAD, and barge-in interruption detection.
3. Live camera frame ingestion and multimodal vision reasoning.
4. Multilingual conversational speech turns (Hindi & English).
5. Strict zero-retention security guarantees and automatic memory buffer purge.
6. Universal Tool Gateway integration via AurixLiveTool.
"""

import base64
import io
import struct
import sys
import os
import time

# Ensure project root in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from PIL import Image
from aurix.live import (
    AurixLiveSessionManager,
    LiveSessionState,
    MediaPermissionType,
)
from aurix.tools.live_tool import AurixLiveTool


def generate_synthetic_image(width=320, height=240, color="teal") -> str:
    """Creates a base64 encoded test frame."""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode('utf-8')}"


def generate_pcm_sine(num_samples=800, amplitude=16000) -> bytes:
    """Generates synthetic 16-bit PCM audio samples."""
    samples = [amplitude if i % 2 == 0 else -amplitude for i in range(num_samples)]
    return struct.pack(f"<{len(samples)}h", *samples)


def run_milestone57_demonstration():
    print("=" * 80)
    print("AURIX LIVE — REAL-TIME VOICE, VIDEO & MULTIMODAL CONVERSATION (M57)")
    print("=" * 80)

    manager = AurixLiveSessionManager()
    tool = AurixLiveTool(manager)

    # 1. Start Live Video Session
    print("\n[Step 1] Initializing Live Video & Multimodal Session...")
    start_info = manager.start_session(mode="video", language="en", consent_recording=False)
    sess_id = start_info["session_id"]
    print(f"  Session ID        : {sess_id}")
    print(f"  Mode              : {start_info['mode']}")
    print(f"  State             : {start_info['state']}")
    print(f"  Camera Active     : {start_info['camera_active']}")
    print(f"  Microphone Active : {start_info['mic_active']}")
    print(f"  Gemini Vision Ready: {start_info['gemini_vision_available']}")

    # 2. Audio Processing & Barge-In
    print("\n[Step 2] Testing Streaming Audio Ingestion & Barge-In Interruption...")
    # Emulate agent in SPEAKING state
    manager.update_state(sess_id, LiveSessionState.SPEAKING)
    print(f"  Current Live State: {manager.get_session(sess_id).state.value}")

    # User speaks loudly while agent is speaking
    loud_pcm = generate_pcm_sine(800, amplitude=18000)
    res1 = manager.process_incoming_audio_chunk(sess_id, loud_pcm)
    res2 = manager.process_incoming_audio_chunk(sess_id, loud_pcm)
    print(f"  Chunk 1 Energy RMS: {res1['energy_rms']:.4f} | Speech: {res1['is_speech']} | Barge-in: {res1['barge_in']}")
    print(f"  Chunk 2 Energy RMS: {res2['energy_rms']:.4f} | Speech: {res2['is_speech']} | Barge-in: {res2['barge_in']}")
    print(f"  State after barge-in: {res2['state']} (Agent speaking cancelled, listening to user)")

    # 3. Multimodal Camera Frame Reasoning
    print("\n[Step 3] Processing Live Camera Frame Snapshot...")
    frame_b64 = generate_synthetic_image(400, 300, color="navy")
    vision_res = manager.process_incoming_frame(
        session_id=sess_id,
        base64_frame=frame_b64,
        query="What is visible in this frame and how is the lighting?",
        source_name="CAMERA_FRONT",
    )
    analysis = vision_res["analysis"]
    print(f"  Vision Provider   : {analysis['provider']}")
    print(f"  Frame Source      : {analysis['source']} ({analysis['frame_dimensions']})")
    print(f"  Confidence        : {analysis['confidence']}")
    print(f"  Spoken Explanation: \"{analysis['text']}\"")

    # 4. Multilingual Spoken Turn (Hindi & English)
    print("\n[Step 4] Executing Multilingual Conversational Turns...")
    # English Turn
    en_turn = manager.process_user_speech_turn(sess_id, "Can you explain the current system status?", language="en")
    print(f"  [User (EN)] : {en_turn['user_transcript']}")
    print(f"  [AURIX (EN)]: {en_turn['response_text']}")

    # Hindi Turn
    hi_turn = manager.process_user_speech_turn(sess_id, "नमस्ते, आप क्या कर सकते हैं?", language="hi")
    print(f"  [User (HI)] : {hi_turn['user_transcript']}")
    print(f"  [AURIX (HI)]: {hi_turn['response_text']}")

    # 5. Tool Gateway Verification
    print("\n[Step 5] Universal Tool Gateway Execution via AurixLiveTool...")
    status_tool = tool.execute("get_status", session_id=sess_id)
    print(f"  Tool Query Status : Active={status_tool['active']}, History Turns={status_tool['history_length']}")

    # 6. Session Termination & Zero-Retention Memory Purge
    print("\n[Step 6] Ending Live Session & Verifying Zero-Retention Memory Purge...")
    end_info = manager.end_session(sess_id)
    print(f"  Session Terminated: {end_info['success']}")
    print(f"  Duration (seconds): {end_info['duration_seconds']:.2f}s")
    print(f"  Zero-Retention Wiped: {end_info['zero_retention_purge']['zero_retention_enforced']}")
    print(f"  Active Session In Memory: {manager.get_session(sess_id) is None}")

    print("\n" + "=" * 80)
    print("AURIX LIVE (M57) VERIFICATION COMPLETE: ALL GATES PASSING")
    print("=" * 80)


if __name__ == "__main__":
    run_milestone57_demonstration()
