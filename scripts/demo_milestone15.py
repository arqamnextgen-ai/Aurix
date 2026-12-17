"""Aurix Milestone 15 Demo: Unified Multimodal Generation Engine.

Demonstrates:
1. Stylistic image generation with prompt enhancement and aspect ratio mapping
2. Multi-shot cinematic video synthesis with camera motion control
3. High-fidelity Speech TTS, Whisper STT audio transcription, and generative music
4. Screen vision coordinate grounding and visual difference action verification
5. Cohesive Multi-Asset Campaign Bundle synthesis
6. UniversalToolGateway governed execution boundary
"""

import sys
import os
import json

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.multimodal.image_engine import (
    ImageGenerationEngine,
    ImageStyle,
    ImageAspectRatio,
)
from aurix.multimodal.video_engine import (
    VideoSynthesisEngine,
    CameraMotion,
    StoryboardScene,
)
from aurix.multimodal.audio_engine import (
    AudioSynthesisEngine,
    VoiceProfile,
    MusicGenre,
)
from aurix.multimodal.screen_vision import ScreenVisionPipeline
from aurix.multimodal.unified_engine import UnifiedMultimodalEngine
from aurix.tools.multimodal_tool import UnifiedMultimodalTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def main():
    print("=" * 80)
    print(" AURIX M15: UNIFIED MULTIMODAL GENERATION ENGINE DEMO")
    print("=" * 80)

    # 1. Initialize Unified Multimodal Engine
    print("\n[Step 1] Initializing Unified Multimodal Suite...")
    engine = UnifiedMultimodalEngine()

    # 2. Image Synthesis Pipeline
    print("\n[Step 2] Generating High-Resolution Image Assets...")
    img = engine.image_engine.generate(
        prompt="Autonomous AI agent cluster orchestrating planetary infrastructure",
        style=ImageStyle.PHOTOREALISTIC,
        aspect_ratio=ImageAspectRatio.RATIO_16_9,
        seed=10492,
    )
    print(f" -> Image ID:    {img.image_id}")
    print(f" -> Resolution:  {img.width}x{img.height} ({img.aspect_ratio.value})")
    print(f" -> Style:       {img.style.value}")
    print(f" -> Prompt:      '{img.prompt}'")
    print(f" -> Enhanced:    '{img.enhanced_prompt[:70]}...'")
    print(f" -> Output Path: {img.image_url_or_path}")

    # 3. Cinematic Video Synthesis & Storyboarding
    print("\n[Step 3] Compiling Multi-Shot Cinematic Video Storyboard...")
    scenes = [
        StoryboardScene(scene_index=1, prompt="Wide establishing shot of autonomous server cluster", duration_seconds=3.5, camera_motion=CameraMotion.ZOOM_IN),
        StoryboardScene(scene_index=2, prompt="Close-up tracking shot along fiber optic core", duration_seconds=4.0, camera_motion=CameraMotion.PAN_RIGHT),
        StoryboardScene(scene_index=3, prompt="Orbital view of planetary AI nodes synchronizing", duration_seconds=4.5, camera_motion=CameraMotion.ORBIT),
    ]
    video = engine.video_engine.create_storyboard_production(
        title="AURIX Global Operating Intelligence",
        scenes=scenes,
        fps=30,
    )
    print(f" -> Video ID:       {video.video_id}")
    print(f" -> Total Duration: {video.total_duration_seconds}s @ {video.fps} FPS ({video.resolution})")
    print(f" -> Storyboard Scenes ({len(video.scenes)}):")
    for s in video.scenes:
        print(f"    * Scene #{s.scene_index}: [{s.camera_motion.value:<9}] {s.prompt[:45]}... ({s.duration_seconds}s)")

    # 4. Audio Engine: TTS Speech, STT Transcription, & Generative Music
    print("\n[Step 4] Synthesizing Voiceover, Background Music, & STT Transcription...")
    script = "Aurix empowers software teams with verified, self-governing intelligence."
    voice = engine.audio_engine.synthesize_speech(text=script, voice=VoiceProfile.EXECUTIVE)
    print(f" -> Voiceover TTS:  {voice.audio_id} ({voice.duration_seconds:.1f}s, {voice.sample_rate_hz}Hz) - Voice: {voice.metadata['voice']}")

    music = engine.audio_engine.generate_music(
        prompt="Cinematic ambient chords with subtle rising synth arpeggios",
        genre=MusicGenre.CINEMATIC_ORCHESTRAL,
        duration_seconds=12.0,
        tempo_bpm=92,
    )
    print(f" -> Music Track:    {music.audio_id} ({music.duration_seconds}s @ {music.metadata['tempo_bpm']} BPM, Genre: {music.metadata['genre']})")

    trans = engine.audio_engine.transcribe_audio(audio_path_or_url="user_audio_command.wav")
    print(f" -> STT Transcript: '{trans.text}' (Lang: {trans.detected_language}, Confidence: {trans.confidence*100:.1f}%)")

    # 5. Screen Vision Reasoning & Coordinate Grounding
    print("\n[Step 5] Executing Screen Vision UI Grounding & State Verification...")
    elements = engine.vision_pipeline.detect_elements("dashboard_active.png")
    print(f" -> Detected {len(elements)} interactive elements on display:")
    for el in elements:
        print(f"    * [{el.element_type:<11}] '{el.label}' at BBox: {el.bbox} -> Center Target: {el.center_point}")

    grounded_click = engine.vision_pipeline.ground_coordinate("Submit Order", elements)
    print(f" -> Grounded Click Coordinate for 'Submit Order': {grounded_click}")

    diff = engine.vision_pipeline.compare_screens("screen_before.png", "screen_after.png")
    print(f" -> UI State Verification: Has Changed={diff.has_changed} ({diff.change_percentage}% delta)")
    print(f"    State Change: {diff.detected_state_change}")

    # 6. Cohesive Multi-Asset Campaign Bundle
    print("\n[Step 6] Synthesizing Synchronized Multi-Asset Campaign Bundle...")
    bundle = engine.generate_campaign_bundle(
        title="Aurix Enterprise 2.0 Launch",
        image_prompt="Futuristic neural command center banner",
        video_prompt="Cinematic trailer for autonomous operating intelligence",
        voiceover_script="Experience the power of deterministic autonomy.",
        music_prompt="Heroic modern electronic soundtrack",
    )
    print(f" -> Campaign Bundle ID: {bundle.bundle_id}")
    print(f" -> Title:     '{bundle.campaign_title}'")
    print(f" -> Image:     {bundle.image_asset.image_id} ({bundle.image_asset.resolution})")
    print(f" -> Video:     {bundle.video_asset.video_id} ({bundle.video_asset.total_duration_seconds}s)")
    print(f" -> Voiceover: {bundle.voiceover_asset.audio_id}")
    print(f" -> Music:     {bundle.background_music_asset.audio_id}")

    # 7. Universal Tool Gateway Integration
    print("\n[Step 7] Universal Tool Gateway Governed Execution...")
    gateway = UniversalToolGateway()
    mm_tool = UnifiedMultimodalTool(engine=engine)
    gateway.register_tool(mm_tool)

    req = ToolRequest(
        tool_name="multimodal",
        arguments={
            "action": "GENERATE_IMAGE",
            "prompt": "Cybernetic neural architecture diagram",
            "style": "MINIMALIST_VECTOR",
        },
    )
    tool_res = gateway.execute_request(req)
    print(f" -> Tool Gateway Execution: Success={tool_res.success}, Time={tool_res.execution_time_ms}ms")
    print(f" -> Generated Asset Path: {tool_res.output['image_url_or_path']}")

    print("\n" + "=" * 80)
    print(" AURIX M15 UNIFIED MULTIMODAL ENGINE DEMO COMPLETED!")
    print("=" * 80)


if __name__ == "__main__":
    main()
