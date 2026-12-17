import React, { useState, useEffect, useRef } from 'react';
import {
  Film,
  Play,
  Pause,
  RotateCcw,
  Scissors,
  Volume2,
  VolumeX,
  Download,
  Sparkles,
  Layers,
  Sliders,
  Plus,
  Trash2,
  CheckCircle2,
  AlertCircle,
  FileVideo,
  FileAudio,
  Crop,
  Sparkle,
  Settings,
} from 'lucide-react';

interface Clip {
  clip_id: string;
  track_id: string;
  track_type: string;
  name: string;
  start_time: number;
  duration: number;
  source_path?: string;
  text_content?: string;
  volume: number;
  speed: number;
  opacity?: number;
  position_x?: number;
  position_y?: number;
  scale?: number;
  transition_in?: string;
  filters?: string[];
}

interface Track {
  track_id: string;
  name: string;
  track_type: string;
  is_muted: boolean;
  is_locked: boolean;
  clips: Clip[];
}

interface VideoProject {
  project_id: string;
  title: string;
  aspect_ratio: string;
  resolution: string;
  fps: number;
  total_duration: number;
  tracks: Track[];
}

interface MediaAsset {
  id: string;
  name: string;
  type: 'video' | 'audio' | 'image' | 'caption';
  duration: number;
  size: string;
  thumbnailUrl?: string;
}

export const VideoStudio: React.FC = () => {
  const [project, setProject] = useState<VideoProject | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [zoomLevel, setZoomLevel] = useState(1);
  const [selectedClipId, setSelectedClipId] = useState<string | null>(null);
  const [safeAreaGuides, setSafeAreaGuides] = useState(true);
  const [aiPrompt, setAiPrompt] = useState('');
  const [isProcessingAi, setIsProcessingAi] = useState(false);
  const [aiReport, setAiReport] = useState<string | null>(null);
  const [isRendering, setIsRendering] = useState(false);
  const [renderProgress, setRenderProgress] = useState(0);
  const [renderResult, setRenderResult] = useState<any | null>(null);
  const [systemStatus, setSystemStatus] = useState<any | null>(null);

  // Media Library
  const [mediaLibrary, setMediaLibrary] = useState<MediaAsset[]>([
    { id: 'm1', name: 'tech_keynote_raw.mp4', type: 'video', duration: 45.0, size: '64.2 MB' },
    { id: 'm2', name: 'ambient_synth_pulse.wav', type: 'audio', duration: 60.0, size: '8.4 MB' },
    { id: 'm3', name: 'cyber_glitch_overlay.mp4', type: 'video', duration: 12.0, size: '14.8 MB' },
    { id: 'm4', name: 'aurix_brand_mark.png', type: 'image', duration: 5.0, size: '1.2 MB' },
  ]);

  const animFrameRef = useRef<number | null>(null);
  const lastTimeRef = useRef<number | null>(null);

  // Initialize or fetch default project
  useEffect(() => {
    fetchSystemStatus();
    loadOrCreateDefaultProject();
  }, []);

  const fetchSystemStatus = async () => {
    try {
      const resp = await fetch('http://localhost:8000/api/video/system/status');
      if (resp.ok) {
        const data = await resp.json();
        setSystemStatus(data);
      }
    } catch {
      // Backend status fallback
      setSystemStatus({
        engine: 'AURIX Universal Video Studio',
        ffmpeg_installed: false,
        hardware_acceleration: 'Software Fallback Active',
      });
    }
  };

  const loadOrCreateDefaultProject = async () => {
    try {
      const resp = await fetch('http://localhost:8000/api/video/projects');
      if (resp.ok) {
        const data = await resp.json();
        if (data.projects && data.projects.length > 0) {
          setProject(data.projects[0]);
          return;
        }
      }
    } catch {}

    // Create a new default project
    try {
      const resp = await fetch('http://localhost:8000/api/video/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: 'Cinematic Technology Reel',
          aspect_ratio: '16:9',
          resolution: '1920x1080',
          fps: 30,
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const newProj = data.project;
        // Populate default demo clips
        await addDefaultClips(newProj.project_id);
      }
    } catch (err) {
      console.error('Error creating project:', err);
    }
  };

  const addDefaultClips = async (projectId: string) => {
    const defaultClips = [
      { track_id: 'track_v1', name: 'A-Roll Opening Keynote', start_time: 0, duration: 18.0 },
      { track_id: 'track_v1', name: 'B-Roll System Telemetry', start_time: 18.0, duration: 14.0 },
      { track_id: 'track_a1', name: 'Narration Voiceover', start_time: 0.5, duration: 30.0, volume: 1.0 },
      { track_id: 'track_a2', name: 'Electronic Ambient BGM', start_time: 0, duration: 32.0, volume: 0.25 },
      { track_id: 'track_t1', name: 'Title: AURIX INTELLIGENCE', start_time: 1.0, duration: 4.5, text_content: 'AURIX INTELLIGENCE' },
      { track_id: 'track_c1', name: 'Hook: Universal AI Operating Mesh', start_time: 0.5, duration: 3.5, text_content: 'Universal AI Operating Mesh' },
      { track_id: 'track_c1', name: 'Captions: Verified Autonomous Agents', start_time: 4.0, duration: 4.0, text_content: 'Verified Autonomous Agents in Action' },
    ];

    let updatedProj: VideoProject | null = null;
    for (const c of defaultClips) {
      try {
        const resp = await fetch(`http://localhost:8000/api/video/projects/${projectId}/clips`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(c),
        });
        if (resp.ok) {
          const res = await resp.json();
          updatedProj = res.project;
        }
      } catch {}
    }
    if (updatedProj) {
      setProject(updatedProj);
    }
  };

  // Playback timer animation
  useEffect(() => {
    if (isPlaying) {
      lastTimeRef.current = performance.now();
      const tick = (now: number) => {
        if (lastTimeRef.current !== null) {
          const deltaSec = (now - lastTimeRef.current) / 1000;
          setCurrentTime((prev) => {
            const next = prev + deltaSec;
            const maxDuration = project?.total_duration || 32;
            if (next >= maxDuration) {
              setIsPlaying(false);
              return maxDuration;
            }
            return next;
          });
        }
        lastTimeRef.current = now;
        animFrameRef.current = requestAnimationFrame(tick);
      };
      animFrameRef.current = requestAnimationFrame(tick);
    } else {
      if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current);
      lastTimeRef.current = null;
    }
    return () => {
      if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current);
    };
  }, [isPlaying, project?.total_duration]);

  // AI Prompt Editing
  const handleExecuteAiPrompt = async (presetPrompt?: string) => {
    const promptToRun = presetPrompt || aiPrompt;
    if (!promptToRun.trim() || !project) return;

    setIsProcessingAi(true);
    setAiReport(null);

    try {
      const resp = await fetch(`http://localhost:8000/api/video/projects/${project.project_id}/prompt-edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: promptToRun }),
      });
      if (resp.ok) {
        const data = await resp.json();
        setProject(data.project);
        setAiReport(data.actions_executed.join('\n'));
        if (!presetPrompt) setAiPrompt('');
      }
    } catch (err: any) {
      setAiReport(`Error applying prompt edit: ${err.message}`);
    } finally {
      setIsProcessingAi(false);
    }
  };

  // Split Clip
  const handleSplitSelectedClip = async () => {
    if (!project || !selectedClipId) return;
    try {
      const resp = await fetch(`http://localhost:8000/api/video/projects/${project.project_id}/split`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          clip_id: selectedClipId,
          split_time: currentTime,
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        setProject(data.project);
      }
    } catch (err) {
      console.error('Error splitting clip:', err);
    }
  };

  // Delete Clip
  const handleDeleteSelectedClip = async () => {
    if (!project || !selectedClipId) return;
    try {
      const resp = await fetch(`http://localhost:8000/api/video/projects/${project.project_id}/clips/${selectedClipId}`, {
        method: 'DELETE',
      });
      if (resp.ok) {
        const data = await resp.json();
        setProject(data.project);
        setSelectedClipId(null);
      }
    } catch (err) {
      console.error('Error deleting clip:', err);
    }
  };

  // Render & Export
  const handleRenderExport = async () => {
    if (!project) return;
    setIsRendering(true);
    setRenderProgress(10);
    setRenderResult(null);

    // Progress emulation while executing real render pipeline
    const interval = setInterval(() => {
      setRenderProgress((prev) => {
        if (prev >= 85) {
          clearInterval(interval);
          return 85;
        }
        return prev + 15;
      });
    }, 200);

    try {
      const resp = await fetch(`http://localhost:8000/api/video/projects/${project.project_id}/render`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          export_format: 'mp4',
          resolution: project.resolution,
          fps: project.fps,
        }),
      });

      clearInterval(interval);
      setRenderProgress(100);

      if (resp.ok) {
        const data = await resp.json();
        setRenderResult(data);
      } else {
        const err = await resp.json();
        setRenderResult({ success: false, error: err.detail || 'Export render failed.' });
      }
    } catch (err: any) {
      clearInterval(interval);
      setRenderResult({ success: false, error: err.message });
    } finally {
      setIsRendering(false);
    }
  };

  // Selected clip object lookup
  const selectedClip = project?.tracks
    .flatMap((t) => t.clips)
    .find((c) => c.clip_id === selectedClipId);

  // Time format helper
  const formatTime = (secs: number) => {
    const mins = Math.floor(secs / 60);
    const s = Math.floor(secs % 60);
    const ms = Math.floor((secs % 1) * 10);
    return `${mins.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}.${ms}`;
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        minHeight: 'calc(100vh - 72px)',
        background: '#0d1117',
        color: '#f0f6fc',
        fontFamily: 'Inter, -apple-system, sans-serif',
      }}
    >
      {/* Top Header Bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '12px 24px',
          background: '#161b22',
          borderBottom: '1px solid #30363d',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              fontWeight: 700,
              fontSize: '16px',
              letterSpacing: '-0.02em',
              color: '#ffffff',
            }}
          >
            <Film size={20} color="#8b0000" />
            <span>AURIX Video Studio</span>
            <span
              style={{
                fontSize: '10px',
                fontWeight: 600,
                padding: '2px 8px',
                borderRadius: '999px',
                background: 'rgba(139, 0, 0, 0.2)',
                color: '#ff6b6b',
                border: '1px solid rgba(139, 0, 0, 0.4)',
              }}
            >
              PRO TIMELINE
            </span>
          </div>

          <div style={{ color: '#8b949e', fontSize: '13px' }}>
            <span>Project: </span>
            <strong style={{ color: '#c9d1d9' }}>{project?.title || 'Loading Project...'}</strong>
            <span style={{ margin: '0 8px' }}>•</span>
            <span>{project?.aspect_ratio} ({project?.resolution})</span>
            <span style={{ margin: '0 8px' }}>•</span>
            <span>{project?.fps} FPS</span>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          {systemStatus && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                fontSize: '11px',
                padding: '4px 10px',
                borderRadius: '6px',
                background: systemStatus.ffmpeg_installed ? 'rgba(35, 134, 54, 0.15)' : 'rgba(210, 153, 34, 0.15)',
                color: systemStatus.ffmpeg_installed ? '#3fb950' : '#d29922',
                border: `1px solid ${systemStatus.ffmpeg_installed ? 'rgba(35, 134, 54, 0.3)' : 'rgba(210, 153, 34, 0.3)'}`,
              }}
            >
              <Settings size={12} />
              <span>
                {systemStatus.ffmpeg_installed ? 'FFmpeg HW Acceleration' : 'Python Media Pipeline (Fallback Active)'}
              </span>
            </div>
          )}

          <button
            onClick={handleRenderExport}
            disabled={isRendering}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '8px 18px',
              borderRadius: '6px',
              background: '#8b0000',
              color: '#ffffff',
              border: 'none',
              fontWeight: 600,
              fontSize: '13px',
              cursor: isRendering ? 'not-allowed' : 'pointer',
              boxShadow: '0 2px 8px rgba(139, 0, 0, 0.4)',
            }}
          >
            <Download size={15} />
            <span>{isRendering ? `Rendering (${renderProgress}%)...` : 'Export Video (MP4)'}</span>
          </button>
        </div>
      </div>

      {/* Main Studio Body: Media Library, Video Preview, Inspector */}
      <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr 320px', flex: 1, minHeight: '440px' }}>
        {/* Left Column: Media Library */}
        <div
          style={{
            background: '#0d1117',
            borderRight: '1px solid #30363d',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div
            style={{
              padding: '12px 16px',
              borderBottom: '1px solid #30363d',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 600 }}>
              <Layers size={16} color="#8b949e" />
              <span>Media Library</span>
            </div>
            <button
              onClick={() => {
                const name = prompt('Enter media asset filename:', 'clip_recording.mp4');
                if (name) {
                  setMediaLibrary((prev) => [
                    ...prev,
                    { id: `m_${Date.now()}`, name, type: name.endsWith('.wav') ? 'audio' : 'video', duration: 15.0, size: '22.0 MB' },
                  ]);
                }
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
                fontSize: '11px',
                padding: '4px 8px',
                background: '#21262d',
                color: '#c9d1d9',
                border: '1px solid #30363d',
                borderRadius: '4px',
                cursor: 'pointer',
              }}
            >
              <Plus size={12} />
              <span>Import</span>
            </button>
          </div>

          <div style={{ flex: 1, overflowY: 'auto', padding: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {mediaLibrary.map((asset) => (
              <div
                key={asset.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  padding: '8px 12px',
                  background: '#161b22',
                  border: '1px solid #30363d',
                  borderRadius: '6px',
                  fontSize: '12px',
                }}
              >
                {asset.type === 'video' ? <FileVideo size={16} color="#58a6ff" /> : <FileAudio size={16} color="#3fb950" />}
                <div style={{ flex: 1, overflow: 'hidden' }}>
                  <div style={{ fontWeight: 500, textOverflow: 'ellipsis', overflow: 'hidden', whiteSpace: 'nowrap' }}>
                    {asset.name}
                  </div>
                  <div style={{ color: '#8b949e', fontSize: '10px' }}>
                    {asset.duration}s • {asset.size}
                  </div>
                </div>
                <button
                  onClick={async () => {
                    if (!project) return;
                    const track = asset.type === 'audio' ? 'track_a2' : 'track_v1';
                    try {
                      const resp = await fetch(`http://localhost:8000/api/video/projects/${project.project_id}/clips`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                          track_id: track,
                          name: asset.name,
                          start_time: currentTime,
                          duration: asset.duration,
                        }),
                      });
                      if (resp.ok) {
                        const data = await resp.json();
                        setProject(data.project);
                      }
                    } catch {}
                  }}
                  title="Insert at playhead"
                  style={{
                    background: 'none',
                    border: 'none',
                    color: '#58a6ff',
                    cursor: 'pointer',
                    fontSize: '11px',
                    fontWeight: 600,
                  }}
                >
                  + Add
                </button>
              </div>
            ))}
          </div>

          {/* AI Prompt Editing Bar (Inside Left Panel for quick access) */}
          <div style={{ padding: '12px', borderTop: '1px solid #30363d', background: '#161b22' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', fontWeight: 600, marginBottom: '8px' }}>
              <Sparkles size={14} color="#facc15" />
              <span>AI Video Director</span>
            </div>

            <textarea
              value={aiPrompt}
              onChange={(e) => setAiPrompt(e.target.value)}
              placeholder="E.g. Cut to 30s, add animated subtitles, and duck background music..."
              rows={3}
              style={{
                width: '100%',
                padding: '8px',
                borderRadius: '6px',
                background: '#0d1117',
                border: '1px solid #30363d',
                color: '#f0f6fc',
                fontSize: '12px',
                resize: 'none',
                boxSizing: 'border-box',
                fontFamily: 'inherit',
              }}
            />

            <button
              onClick={() => handleExecuteAiPrompt()}
              disabled={isProcessingAi || !aiPrompt.trim()}
              style={{
                width: '100%',
                marginTop: '8px',
                padding: '6px 12px',
                background: '#238636',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                cursor: isProcessingAi ? 'not-allowed' : 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '6px',
              }}
            >
              <Sparkle size={13} />
              <span>{isProcessingAi ? 'Executing Edit...' : 'Apply AI Edit'}</span>
            </button>

            {/* Quick 1-click preset buttons */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '8px' }}>
              {[
                'Cut to 30s',
                'Shorts 9:16',
                'Add Captions',
                'Cinematic Grade',
                'Lower Third',
              ].map((chip) => (
                <button
                  key={chip}
                  onClick={() => handleExecuteAiPrompt(chip)}
                  style={{
                    fontSize: '10px',
                    padding: '3px 6px',
                    borderRadius: '4px',
                    background: '#21262d',
                    color: '#8b949e',
                    border: '1px solid #30363d',
                    cursor: 'pointer',
                  }}
                >
                  {chip}
                </button>
              ))}
            </div>

            {aiReport && (
              <div
                style={{
                  marginTop: '8px',
                  padding: '6px 8px',
                  background: 'rgba(56, 139, 253, 0.1)',
                  border: '1px solid rgba(56, 139, 253, 0.3)',
                  borderRadius: '4px',
                  fontSize: '10px',
                  color: '#58a6ff',
                  whiteSpace: 'pre-line',
                }}
              >
                {aiReport}
              </div>
            )}
          </div>
        </div>

        {/* Center Column: Video Preview Player */}
        <div
          style={{
            background: '#0a0c10',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            padding: '24px',
          }}
        >
          {/* Canvas Viewport Frame */}
          <div
            style={{
              position: 'relative',
              width: project?.aspect_ratio === '9:16' ? '280px' : '620px',
              height: project?.aspect_ratio === '9:16' ? '498px' : '348px',
              background: '#000000',
              borderRadius: '8px',
              boxShadow: '0 8px 32px rgba(0,0,0,0.8)',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              border: '1px solid #30363d',
            }}
          >
            {/* Visual content representation */}
            <div style={{ textAlign: 'center', padding: '16px' }}>
              <Film size={48} color="#8b0000" style={{ marginBottom: '12px' }} />
              <div style={{ fontWeight: 600, fontSize: '15px', color: '#e6edf3' }}>
                {project?.title}
              </div>
              <div style={{ fontSize: '11px', color: '#8b949e', marginTop: '4px' }}>
                Timeline: {formatTime(currentTime)} / {formatTime(project?.total_duration || 32)}
              </div>
            </div>

            {/* Active Caption Overlay */}
            {project?.tracks
              .find((t) => t.track_type === 'CAPTION')
              ?.clips.filter((c) => currentTime >= c.start_time && currentTime <= c.start_time + c.duration)
              .map((cap) => (
                <div
                  key={cap.clip_id}
                  style={{
                    position: 'absolute',
                    bottom: '24px',
                    left: '16px',
                    right: '16px',
                    textAlign: 'center',
                    background: 'rgba(0,0,0,0.75)',
                    color: '#facc15',
                    padding: '6px 12px',
                    borderRadius: '4px',
                    fontWeight: 700,
                    fontSize: '14px',
                    letterSpacing: '0.02em',
                  }}
                >
                  {cap.text_content}
                </div>
              ))}

            {/* Title / Lower Third Overlay */}
            {project?.tracks
              .find((t) => t.track_type === 'TEXT')
              ?.clips.filter((c) => currentTime >= c.start_time && currentTime <= c.start_time + c.duration)
              .map((txt) => (
                <div
                  key={txt.clip_id}
                  style={{
                    position: 'absolute',
                    top: txt.position_y && txt.position_y > 0.7 ? undefined : '20px',
                    bottom: txt.position_y && txt.position_y > 0.7 ? '40px' : undefined,
                    left: '20px',
                    background: 'rgba(139, 0, 0, 0.85)',
                    color: '#ffffff',
                    padding: '4px 10px',
                    borderRadius: '4px',
                    fontWeight: 700,
                    fontSize: '11px',
                    letterSpacing: '0.05em',
                  }}
                >
                  {txt.text_content}
                </div>
              ))}

            {/* Safe Area Guides */}
            {safeAreaGuides && (
              <div
                style={{
                  position: 'absolute',
                  top: '10%',
                  bottom: '10%',
                  left: '10%',
                  right: '10%',
                  border: '1px dashed rgba(255, 255, 255, 0.2)',
                  pointerEvents: 'none',
                }}
              />
            )}
          </div>

          {/* Transport Controls */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '16px',
              marginTop: '16px',
              padding: '6px 16px',
              background: '#161b22',
              borderRadius: '999px',
              border: '1px solid #30363d',
            }}
          >
            <button
              onClick={() => setCurrentTime(0)}
              style={{ background: 'none', border: 'none', color: '#c9d1d9', cursor: 'pointer' }}
              title="Return to start"
            >
              <RotateCcw size={16} />
            </button>

            <button
              onClick={() => setIsPlaying(!isPlaying)}
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                background: '#8b0000',
                border: 'none',
                color: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
              }}
            >
              {isPlaying ? <Pause size={16} /> : <Play size={16} style={{ marginLeft: '2px' }} />}
            </button>

            <span style={{ fontSize: '13px', fontFamily: 'monospace', fontWeight: 600, minWidth: '90px' }}>
              {formatTime(currentTime)}
            </span>

            <div style={{ height: '16px', width: '1px', background: '#30363d' }} />

            <button
              onClick={() => setSafeAreaGuides(!safeAreaGuides)}
              style={{
                background: 'none',
                border: 'none',
                color: safeAreaGuides ? '#58a6ff' : '#8b949e',
                cursor: 'pointer',
                fontSize: '11px',
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
              }}
              title="Toggle Safe Area Guides"
            >
              <Crop size={14} />
              <span>Safe Area</span>
            </button>
          </div>
        </div>

        {/* Right Column: Properties Inspector & Export Status */}
        <div
          style={{
            background: '#0d1117',
            borderLeft: '1px solid #30363d',
            padding: '16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '16px',
            overflowY: 'auto',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 600 }}>
            <Sliders size={16} color="#8b949e" />
            <span>Clip Properties</span>
          </div>

          {selectedClip ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ fontSize: '12px' }}>
                <span style={{ color: '#8b949e' }}>Clip: </span>
                <strong>{selectedClip.name}</strong>
              </div>

              <div>
                <label style={{ fontSize: '11px', color: '#8b949e' }}>Start Time (s)</label>
                <input
                  type="number"
                  step="0.1"
                  value={selectedClip.start_time}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value) || 0;
                    setProject((prev) => {
                      if (!prev) return null;
                      const next = { ...prev };
                      for (const t of next.tracks) {
                        for (const c of t.clips) {
                          if (c.clip_id === selectedClip.clip_id) c.start_time = val;
                        }
                      }
                      return next;
                    });
                  }}
                  style={{
                    width: '100%',
                    padding: '6px 8px',
                    borderRadius: '4px',
                    background: '#161b22',
                    border: '1px solid #30363d',
                    color: '#f0f6fc',
                    fontSize: '12px',
                    boxSizing: 'border-box',
                  }}
                />
              </div>

              <div>
                <label style={{ fontSize: '11px', color: '#8b949e' }}>Duration (s)</label>
                <input
                  type="number"
                  step="0.1"
                  value={selectedClip.duration}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value) || 0.1;
                    setProject((prev) => {
                      if (!prev) return null;
                      const next = { ...prev };
                      for (const t of next.tracks) {
                        for (const c of t.clips) {
                          if (c.clip_id === selectedClip.clip_id) c.duration = val;
                        }
                      }
                      return next;
                    });
                  }}
                  style={{
                    width: '100%',
                    padding: '6px 8px',
                    borderRadius: '4px',
                    background: '#161b22',
                    border: '1px solid #30363d',
                    color: '#f0f6fc',
                    fontSize: '12px',
                    boxSizing: 'border-box',
                  }}
                />
              </div>

              {selectedClip.text_content !== undefined && (
                <div>
                  <label style={{ fontSize: '11px', color: '#8b949e' }}>Text Content</label>
                  <input
                    type="text"
                    value={selectedClip.text_content || ''}
                    onChange={(e) => {
                      const txt = e.target.value;
                      setProject((prev) => {
                        if (!prev) return null;
                        const next = { ...prev };
                        for (const t of next.tracks) {
                          for (const c of t.clips) {
                            if (c.clip_id === selectedClip.clip_id) c.text_content = txt;
                          }
                        }
                        return next;
                      });
                    }}
                    style={{
                      width: '100%',
                      padding: '6px 8px',
                      borderRadius: '4px',
                      background: '#161b22',
                      border: '1px solid #30363d',
                      color: '#f0f6fc',
                      fontSize: '12px',
                      boxSizing: 'border-box',
                    }}
                  />
                </div>
              )}

              <div>
                <label style={{ fontSize: '11px', color: '#8b949e' }}>Volume ({Math.round(selectedClip.volume * 100)}%)</label>
                <input
                  type="range"
                  min="0"
                  max="1.5"
                  step="0.05"
                  value={selectedClip.volume}
                  onChange={(e) => {
                    const vol = parseFloat(e.target.value);
                    setProject((prev) => {
                      if (!prev) return null;
                      const next = { ...prev };
                      for (const t of next.tracks) {
                        for (const c of t.clips) {
                          if (c.clip_id === selectedClip.clip_id) c.volume = vol;
                        }
                      }
                      return next;
                    });
                  }}
                  style={{ width: '100%' }}
                />
              </div>

              <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                <button
                  onClick={handleSplitSelectedClip}
                  style={{
                    flex: 1,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '4px',
                    padding: '6px',
                    background: '#21262d',
                    color: '#c9d1d9',
                    border: '1px solid #30363d',
                    borderRadius: '4px',
                    fontSize: '11px',
                    cursor: 'pointer',
                  }}
                >
                  <Scissors size={12} />
                  <span>Split at Playhead</span>
                </button>

                <button
                  onClick={handleDeleteSelectedClip}
                  style={{
                    padding: '6px 10px',
                    background: 'rgba(248, 81, 73, 0.15)',
                    color: '#f85149',
                    border: '1px solid rgba(248, 81, 73, 0.3)',
                    borderRadius: '4px',
                    fontSize: '11px',
                    cursor: 'pointer',
                  }}
                >
                  <Trash2 size={12} />
                </button>
              </div>
            </div>
          ) : (
            <div style={{ color: '#8b949e', fontSize: '12px', textAlign: 'center', padding: '24px 0' }}>
              Select a clip on the timeline to inspect and edit its properties.
            </div>
          )}

          {/* Export Render Result Display */}
          {renderResult && (
            <div
              style={{
                marginTop: 'auto',
                padding: '12px',
                borderRadius: '6px',
                background: renderResult.success ? 'rgba(35, 134, 54, 0.1)' : 'rgba(218, 54, 51, 0.1)',
                border: `1px solid ${renderResult.success ? 'rgba(35, 134, 54, 0.3)' : 'rgba(218, 54, 51, 0.3)'}`,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', fontWeight: 600, color: renderResult.success ? '#3fb950' : '#f85149' }}>
                {renderResult.success ? <CheckCircle2 size={15} /> : <AlertCircle size={15} />}
                <span>{renderResult.success ? 'Render Complete' : 'Render Failed'}</span>
              </div>

              {renderResult.success ? (
                <div style={{ fontSize: '11px', marginTop: '6px', color: '#c9d1d9' }}>
                  <div>File: <strong>{renderResult.filename}</strong></div>
                  <div>Size: {(renderResult.file_size_bytes / (1024 * 1024)).toFixed(2)} MB</div>
                  <div>Engine: {renderResult.rendering_engine}</div>
                  <a
                    href={`http://localhost:8000${renderResult.download_url}`}
                    target="_blank"
                    rel="noreferrer"
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '4px',
                      marginTop: '8px',
                      padding: '4px 10px',
                      borderRadius: '4px',
                      background: '#238636',
                      color: '#ffffff',
                      textDecoration: 'none',
                      fontWeight: 600,
                    }}
                  >
                    <Download size={12} />
                    <span>Download MP4 File</span>
                  </a>
                </div>
              ) : (
                <div style={{ fontSize: '11px', marginTop: '4px', color: '#f85149' }}>
                  {renderResult.error}
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Bottom Area: Multitrack Timeline Editor */}
      <div
        style={{
          height: '280px',
          background: '#161b22',
          borderTop: '1px solid #30363d',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* Timeline Header Controls */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '8px 16px',
            borderBottom: '1px solid #30363d',
            background: '#0d1117',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '12px' }}>
            <span style={{ fontWeight: 600, color: '#c9d1d9' }}>Tracks ({project?.tracks.length || 0})</span>
            <button
              onClick={handleSplitSelectedClip}
              disabled={!selectedClipId}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
                padding: '3px 8px',
                background: '#21262d',
                color: selectedClipId ? '#c9d1d9' : '#484f58',
                border: '1px solid #30363d',
                borderRadius: '4px',
                cursor: selectedClipId ? 'pointer' : 'not-allowed',
                fontSize: '11px',
              }}
            >
              <Scissors size={12} />
              <span>Split (S)</span>
            </button>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', color: '#8b949e' }}>
            <span>Zoom:</span>
            <input
              type="range"
              min="0.5"
              max="2.5"
              step="0.1"
              value={zoomLevel}
              onChange={(e) => setZoomLevel(parseFloat(e.target.value))}
              style={{ width: '80px' }}
            />
          </div>
        </div>

        {/* Multitrack Lanes */}
        <div style={{ flex: 1, overflowX: 'auto', overflowY: 'auto', position: 'relative', display: 'flex' }}>
          {/* Left Track Headers */}
          <div
            style={{
              width: '180px',
              flexShrink: 0,
              background: '#0d1117',
              borderRight: '1px solid #30363d',
              position: 'sticky',
              left: 0,
              zIndex: 10,
            }}
          >
            {project?.tracks.map((track) => (
              <div
                key={track.track_id}
                style={{
                  height: '32px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0 8px',
                  borderBottom: '1px solid #21262d',
                  fontSize: '11px',
                  color: '#c9d1d9',
                }}
              >
                <span style={{ textOverflow: 'ellipsis', overflow: 'hidden', whiteSpace: 'nowrap' }}>
                  {track.name}
                </span>
                <div style={{ display: 'flex', gap: '4px' }}>
                  <button
                    onClick={() => {
                      setProject((prev) => {
                        if (!prev) return null;
                        const next = { ...prev };
                        const t = next.tracks.find((x) => x.track_id === track.track_id);
                        if (t) t.is_muted = !t.is_muted;
                        return next;
                      });
                    }}
                    style={{ background: 'none', border: 'none', color: track.is_muted ? '#f85149' : '#8b949e', cursor: 'pointer' }}
                  >
                    {track.is_muted ? <VolumeX size={11} /> : <Volume2 size={11} />}
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Right Timeline Canvas Lanes */}
          <div
            style={{
              flex: 1,
              position: 'relative',
              minWidth: `${(project?.total_duration || 32) * 25 * zoomLevel}px`,
              background: '#161b22',
            }}
            onClick={(e) => {
              const rect = e.currentTarget.getBoundingClientRect();
              const clickX = e.clientX - rect.left;
              const newTime = Math.max(0, clickX / (25 * zoomLevel));
              setCurrentTime(newTime);
            }}
          >
            {/* Playhead Vertical Line */}
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: `${currentTime * 25 * zoomLevel}px`,
                width: '2px',
                background: '#ff6b6b',
                zIndex: 20,
                pointerEvents: 'none',
              }}
            >
              <div
                style={{
                  position: 'absolute',
                  top: '-4px',
                  left: '-4px',
                  width: '10px',
                  height: '10px',
                  background: '#ff6b6b',
                  borderRadius: '2px',
                  transform: 'rotate(45deg)',
                }}
              />
            </div>

            {/* Tracks */}
            {project?.tracks.map((track) => (
              <div
                key={track.track_id}
                style={{
                  height: '32px',
                  position: 'relative',
                  borderBottom: '1px solid #21262d',
                }}
              >
                {track.clips.map((clip) => {
                  const isSelected = selectedClipId === clip.clip_id;
                  const clipLeft = clip.start_time * 25 * zoomLevel;
                  const clipWidth = Math.max(12, clip.duration * 25 * zoomLevel);

                  let clipBg = '#1f6feb';
                  if (track.track_type === 'AUDIO') clipBg = '#238636';
                  if (track.track_type === 'CAPTION') clipBg = '#d29922';
                  if (track.track_type === 'TEXT') clipBg = '#8b0000';

                  return (
                    <div
                      key={clip.clip_id}
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedClipId(clip.clip_id);
                      }}
                      style={{
                        position: 'absolute',
                        top: '4px',
                        left: `${clipLeft}px`,
                        width: `${clipWidth}px`,
                        height: '24px',
                        background: isSelected ? '#58a6ff' : clipBg,
                        border: isSelected ? '2px solid #ffffff' : '1px solid rgba(255,255,255,0.2)',
                        borderRadius: '3px',
                        padding: '0 6px',
                        display: 'flex',
                        alignItems: 'center',
                        fontSize: '10px',
                        fontWeight: 600,
                        color: '#ffffff',
                        overflow: 'hidden',
                        whiteSpace: 'nowrap',
                        cursor: 'pointer',
                        boxShadow: isSelected ? '0 0 8px rgba(88, 166, 255, 0.6)' : 'none',
                      }}
                    >
                      {clip.name}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
