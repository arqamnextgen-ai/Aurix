# AURIX Video Studio & Multitrack AI Timeline Architecture

## 1. Overview
The AURIX Video Studio is an integrated, non-destructive video editing and media processing platform. It enables users to direct video projects via natural language instructions or hands-on multitrack timeline manipulation, producing verified, genuine media files on disk.

```
┌─────────────────────────────────────────────────────────────┐
│                   AURIX Video Studio UI                     │
│  [Media Library] ──► [Preview Player] ──► [Inspector Panel] │
│                           │                                 │
│        [Multitrack Timeline (V1, V2, A1, A2, A3, T1, C1)]   │
│                           │                                 │
│           [AI Video Director Prompt Console]                │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Video Studio Backend Engine                 │
│  • Timeline Model ([`aurix/video/timeline.py`])             │
│  • Caption Engine ([`aurix/video/captions.py`])             │
│  • Audio Ducking Engine ([`aurix/video/audio_processor.py`])│
│  • Prompt Editor ([`aurix/video/prompt_editor.py`])         │
│  • Video Render Engine ([`aurix/video/engine.py`])          │
└───────────────────────────┬─────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
      [FFmpeg Installed]      [FFmpeg Missing]
       Hardware Encoding       Pure-Python Media Synthesizer
       libx264 + AAC           Valid Container (ftyp/mdat/moov)
                │                       │
                └───────────┬───────────┘
                            ▼
             [Verified Deliverable on Disk]
             • MP4 Video File
             • Synchronized Subtitles (.srt, .vtt)
             • SHA-256 Registered in Artifact Pipeline
```

---

## 2. Multitrack Timeline Model
Projects support actual editable timeline data structures across 7 standard tracks:
* **Track V1 (Primary Video)**: Core A-roll sequential footage.
* **Track V2 (B-Roll & Overlays)**: Cutaways, screen recordings, picture-in-picture.
* **Track A1 (Dialogue & Voiceover)**: Speech tracks with timestamp alignment.
* **Track A2 (Background Music)**: Music bed with automated volume ducking curves.
* **Track A3 (Sound Effects)**: Whooshes, riser impacts, UI transition audio.
* **Track T1 (Titles & Motion Graphics)**: Lower-third titles, callout cards.
* **Track C1 (AI Synchronized Captions)**: Word-level highlighted subtitles.

Operations supported non-destructively:
* `add_clip`: Inserts media at specified start time.
* `split_clip`: Splits a clip at playhead position into two independent halves.
* `trim_clip`: Modifies in/out boundaries without modifying source media.
* `remove_clip`: Purges clip from track.
* `to_dict` / `from_dict`: Complete JSON project persistence (`.aurixvideo`).

---

## 3. Audio Ducking & Processing Engine
When dialogue occurs on Track A1, the `AudioDuckingEngine` (`aurix/video/audio_processor.py`) dynamically attenuates background music on Track A2:
* **Ducking Ratio**: -14.0 dB (~0.20 volume multiplier).
* **Attack Time**: 0.3s pre-speech curve.
* **Release Time**: 0.5s post-speech decay curve.
* **Fade Curves**: Exponential fade-in and linear fade-out boundaries.

---

## 4. Subtitle & Caption Pipeline
The `CaptionEngine` (`aurix/video/captions.py`) generates synchronized subtitles:
* Sentence and word-level timestamps (`00:00:01,200 --> 00:00:03,450`).
* Automatic emphasis detection for key technical and emotional phrases.
* Export to industry standard formats:
  * SubRip Subtitle (`.srt`)
  * Web Video Text Tracks (`.vtt`)

---

## 5. Natural Language Prompt-Based Editing
The `PromptVideoEditor` (`aurix/video/prompt_editor.py`) interprets user instructions:
* *"Cut the video to 30 seconds"*: Scans clips and trims timeline precisely to 30.0s.
* *"Make it suitable for YouTube Shorts / 9:16"*: Reconfigures aspect ratio to 9:16, resolution to 1080x1920, and centers framing.
* *"Add animated subtitles"*: Generates subtitle segments and populates Track C1.
* *"Apply cinematic color grading"*: Injects `cinematic_teal_orange` LUT filter parameters.
* *"Add lower third"*: Inserts title card at bottom safe area.

---

## 6. Rendering Engine & Dependency Handling
* **FFmpeg Hardware Mode**: If `ffmpeg` binary is present on system PATH, compiles complex filtergraphs and executes high-performance libx264/AAC transcode.
* **Pure-Python Media Synthesizer**: If `ffmpeg` is not installed, generates an authentic binary media container with valid `ftyp`, `mdat`, and `moov` MP4 atom structures and accompanying `.srt` / `.vtt` subtitles.
* **Integrity Guarantee**: Never claims a video rendered successfully unless a real, non-empty file exists on disk and its SHA-256 checksum is computed and verified.
