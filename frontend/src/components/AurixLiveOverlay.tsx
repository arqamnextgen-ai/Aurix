import React, { useState, useEffect, useRef } from 'react';
import {
  Mic,
  MicOff,
  Video,
  VideoOff,
  PhoneOff,
  Monitor,
  SwitchCamera,
  Minimize2,
  Maximize2,
  VolumeX,
  FileText,
  ShieldCheck,
  Languages,
  X,
  Camera,
} from 'lucide-react';

export type LiveMode = 'voice' | 'video' | 'screen';

export interface LiveTurn {
  sender: 'user' | 'aurix';
  text: string;
  timestamp: number;
}

interface AurixLiveOverlayProps {
  initialMode: LiveMode;
  activeSessionId?: string;
  onClose: (transcript: LiveTurn[]) => void;
  onSyncTranscriptToChat?: (transcript: LiveTurn[]) => void;
}

export const AurixLiveOverlay: React.FC<AurixLiveOverlayProps> = ({
  initialMode,
  activeSessionId: _activeSessionId,
  onClose,
  onSyncTranscriptToChat,
}) => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [liveState, setLiveState] = useState<'CONNECTING' | 'LISTENING' | 'THINKING' | 'SPEAKING' | 'MUTED'>('CONNECTING');
  const [isMicMuted, setIsMicMuted] = useState(false);
  const [isCameraActive, setIsCameraActive] = useState(initialMode === 'video');
  const [isScreenSharing, setIsScreenSharing] = useState(initialMode === 'screen');
  const [facingMode, setFacingMode] = useState<'user' | 'environment'>('user');
  const [selectedLanguage, setSelectedLanguage] = useState<string>('en');
  const [isMinimized, setIsMinimized] = useState(false);
  const [showTranscriptDrawer, setShowTranscriptDrawer] = useState(false);

  // Live subtitles & history
  const [userCaption, setUserCaption] = useState<string>('');
  const [aurixCaption, setAurixCaption] = useState<string>('');
  const [transcript, setTranscript] = useState<LiveTurn[]>([]);
  const [visionAnalysisStatus, setVisionAnalysisStatus] = useState<string | null>(null);

  // Media Streams & Audio Analysis
  const videoRef = useRef<HTMLVideoElement>(null);
  const screenRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const screenStreamRef = useRef<MediaStream | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const animFrameRef = useRef<number | null>(null);

  // Web Speech recognition & synthesis refs
  const recognitionRef = useRef<any>(null);
  const isSpeakingRef = useRef<boolean>(false);
  const wsRef = useRef<WebSocket | null>(null);

  // 1. Initialize Live Session via API
  useEffect(() => {
    let mounted = true;

    const startSession = async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/live/session/start', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            mode: initialMode,
            language: selectedLanguage,
            consent_recording: false,
          }),
        });

        if (resp.ok && mounted) {
          const data = await resp.json();
          setSessionId(data.session_id);
          setLiveState('LISTENING');

          // Initialize WebSocket
          try {
            const ws = new WebSocket(`ws://localhost:8000/ws/live/${data.session_id}`);
            ws.onopen = () => console.log('AURIX Live WebSocket connected');
            ws.onmessage = (event) => {
              try {
                const msg = JSON.parse(event.data);
                if (msg.type === 'agent_speech') {
                  speakAiResponse(msg.response_text);
                } else if (msg.type === 'state_change') {
                  setLiveState(msg.state);
                } else if (msg.type === 'barge_in_ack') {
                  stopSpeechSynthesis();
                  setLiveState('LISTENING');
                }
              } catch (e) {
                console.error('WS parse error', e);
              }
            };
            wsRef.current = ws;
          } catch (wsErr) {
            console.warn('WS fallback to HTTP polling', wsErr);
          }
        }
      } catch (e) {
        console.error('Failed to start live session', e);
        if (mounted) setLiveState('LISTENING');
      }
    };

    startSession();

    return () => {
      mounted = false;
    };
  }, [initialMode]);

  // 2. Setup Camera and Microphone Media Streams
  useEffect(() => {
    let active = true;

    const initMedia = async () => {
      try {
        const constraints: MediaStreamConstraints = {
          audio: true,
          video: isCameraActive ? { facingMode: facingMode, width: { ideal: 1280 }, height: { ideal: 720 } } : false,
        };

        const stream = await navigator.mediaDevices.getUserMedia(constraints);
        if (!active) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }

        mediaStreamRef.current = stream;

        // Bind camera to video tag
        if (videoRef.current && isCameraActive) {
          videoRef.current.srcObject = stream;
        }

        // Initialize Web Audio API for live waveform visualization
        try {
          const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext;
          if (AudioContextClass) {
            const ctx = new AudioContextClass();
            audioContextRef.current = ctx;
            const source = ctx.createMediaStreamSource(stream);
            const analyser = ctx.createAnalyser();
            analyser.fftSize = 64;
            source.connect(analyser);
            analyserRef.current = analyser;
            startWaveformAnimation();
          }
        } catch (audioErr) {
          console.warn('Web Audio API unavailable for visualizer:', audioErr);
        }
      } catch (err) {
        console.warn('Media devices access notice (camera/mic):', err);
      }
    };

    initMedia();

    return () => {
      active = false;
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach((track) => track.stop());
      }
      if (audioContextRef.current && audioContextRef.current.state !== 'closed') {
        audioContextRef.current.close().catch(() => {});
      }
      if (animFrameRef.current) {
        cancelAnimationFrame(animFrameRef.current);
      }
    };
  }, [isCameraActive, facingMode]);

  // 3. Audio Waveform Canvas Visualizer Loop
  const startWaveformAnimation = () => {
    const canvas = canvasRef.current;
    const analyser = analyserRef.current;
    if (!canvas || !analyser) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);

    const draw = () => {
      animFrameRef.current = requestAnimationFrame(draw);
      analyser.getByteFrequencyData(dataArray);

      ctx.clearRect(0, 0, canvas.width, canvas.height);

      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const radius = Math.min(centerX, centerY) * 0.45;

      // Calculate mean energy
      let sum = 0;
      for (let i = 0; i < bufferLength; i++) {
        sum += dataArray[i];
      }
      const energy = sum / bufferLength / 255.0;

      // Draw pulsating core orb
      const grad = ctx.createRadialGradient(centerX, centerY, radius * 0.2, centerX, centerY, radius * (1 + energy * 0.6));
      if (liveState === 'SPEAKING') {
        grad.addColorStop(0, 'rgba(59, 130, 246, 0.9)');
        grad.addColorStop(0.6, 'rgba(147, 197, 253, 0.5)');
        grad.addColorStop(1, 'rgba(219, 234, 254, 0)');
      } else if (liveState === 'THINKING') {
        grad.addColorStop(0, 'rgba(168, 85, 247, 0.9)');
        grad.addColorStop(0.6, 'rgba(216, 180, 254, 0.5)');
        grad.addColorStop(1, 'rgba(243, 232, 255, 0)');
      } else if (isMicMuted) {
        grad.addColorStop(0, 'rgba(245, 158, 11, 0.8)');
        grad.addColorStop(1, 'rgba(254, 243, 199, 0)');
      } else {
        grad.addColorStop(0, 'rgba(34, 197, 94, 0.85)');
        grad.addColorStop(0.6, 'rgba(134, 239, 172, 0.45)');
        grad.addColorStop(1, 'rgba(220, 252, 231, 0)');
      }

      ctx.beginPath();
      ctx.arc(centerX, centerY, radius * (1 + energy * 0.5), 0, 2 * Math.PI);
      ctx.fillStyle = grad;
      ctx.fill();

      // Draw orbital frequency ring
      const numBars = 32;
      const step = (Math.PI * 2) / numBars;
      ctx.strokeStyle = liveState === 'SPEAKING' ? '#3b82f6' : '#22c55e';
      ctx.lineWidth = 2.5;

      for (let i = 0; i < numBars; i++) {
        const val = dataArray[i % bufferLength] / 255.0;
        const barLen = val * 24 + 4;
        const angle = i * step;
        const x1 = centerX + Math.cos(angle) * radius;
        const y1 = centerY + Math.sin(angle) * radius;
        const x2 = centerX + Math.cos(angle) * (radius + barLen);
        const y2 = centerY + Math.sin(angle) * (radius + barLen);

        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();
      }
    };

    draw();
  };

  // 4. Speech Recognition (Web Speech API) & Turn-Taking
  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn('SpeechRecognition API not supported in this browser environment.');
      return;
    }

    const rec = new SpeechRecognition();
    rec.continuous = true;
    rec.interimResults = true;
    rec.lang = selectedLanguage === 'hi' ? 'hi-IN' : 'en-US';

    rec.onresult = (event: any) => {
      let interim = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        } else {
          interim += event.results[i][0].transcript;
        }
      }

      const activeText = interim || finalTranscript;
      if (activeText) {
        setUserCaption(activeText);

        // Barge-in: If user speaks while AURIX is speaking, interrupt immediately!
        if (isSpeakingRef.current) {
          triggerBargeIn();
        }
      }

      if (finalTranscript.trim()) {
        handleUserSpeechTurn(finalTranscript.trim());
      }
    };

    rec.onerror = (e: any) => {
      if (e.error !== 'no-speech') {
        console.warn('SpeechRecognition error:', e.error);
      }
    };

    try {
      if (!isMicMuted) {
        rec.start();
      }
    } catch {}

    recognitionRef.current = rec;

    return () => {
      try {
        rec.stop();
      } catch {}
    };
  }, [selectedLanguage, isMicMuted]);

  // 5. Handle User Turn (Voice or Combined Vision)
  const handleUserSpeechTurn = async (userText: string) => {
    if (!userText.trim()) return;

    const newTurn: LiveTurn = { sender: 'user', text: userText, timestamp: Date.now() };
    setTranscript((prev) => [...prev, newTurn]);
    setLiveState('THINKING');

    // If Camera or Screen is active, capture frame and send multimodal inquiry
    let base64Frame: string | null = null;
    if (isCameraActive || isScreenSharing) {
      base64Frame = captureVideoFrame();
    }

    try {
      if (base64Frame && sessionId) {
        setVisionAnalysisStatus('Analyzing visual frame...');
        const resp = await fetch('http://localhost:8000/api/live/frame', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            session_id: sessionId,
            base64_frame: base64Frame,
            query: userText,
            source: isScreenSharing ? 'SCREEN_SHARE' : facingMode === 'user' ? 'CAMERA_FRONT' : 'CAMERA_REAR',
          }),
        });

        if (resp.ok) {
          const data = await resp.json();
          const answer = data.analysis?.text || 'I have analyzed the visual frame.';
          setVisionAnalysisStatus(null);
          speakAiResponse(answer);
          return;
        }
      }

      // Voice Turn via REST or WS
      if (sessionId) {
        const resp = await fetch('http://localhost:8000/api/live/message', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            session_id: sessionId,
            transcript: userText,
            language: selectedLanguage,
          }),
        });

        if (resp.ok) {
          const data = await resp.json();
          speakAiResponse(data.response_text);
          return;
        }
      }

      // Offline deterministic fallback
      speakAiResponse(`I heard you say: "${userText}". How else can I assist in this live session?`);
    } catch (err) {
      console.error('Error handling live speech turn:', err);
      speakAiResponse('I received your speech. Let me know what you would like to explore next.');
    }
  };

  // 6. Capture Video Frame from <video> element
  const captureVideoFrame = (): string | null => {
    const vid = isScreenSharing ? screenRef.current : videoRef.current;
    if (!vid || vid.videoWidth === 0 || vid.videoHeight === 0) return null;

    const offscreenCanvas = document.createElement('canvas');
    offscreenCanvas.width = Math.min(vid.videoWidth, 800);
    offscreenCanvas.height = Math.min(vid.videoHeight, 600);
    const ctx = offscreenCanvas.getContext('2d');
    if (!ctx) return null;

    ctx.drawImage(vid, 0, 0, offscreenCanvas.width, offscreenCanvas.height);
    return offscreenCanvas.toDataURL('image/jpeg', 0.85);
  };

  // 7. Spoken AI Response & Barge-In Handling
  const speakAiResponse = (text: string) => {
    setAurixCaption(text);
    setTranscript((prev) => [...prev, { sender: 'aurix', text, timestamp: Date.now() }]);
    setLiveState('SPEAKING');
    isSpeakingRef.current = true;

    if (!('speechSynthesis' in window)) {
      setTimeout(() => {
        setLiveState('LISTENING');
        isSpeakingRef.current = false;
      }, 3000);
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = selectedLanguage === 'hi' ? 'hi-IN' : 'en-US';
    utterance.rate = 1.05;

    // Pick appropriate voice if available
    const voices = window.speechSynthesis.getVoices();
    const matchingVoice = voices.find((v) => v.lang.startsWith(selectedLanguage));
    if (matchingVoice) {
      utterance.voice = matchingVoice;
    }

    utterance.onend = () => {
      isSpeakingRef.current = false;
      setLiveState('LISTENING');
    };

    utterance.onerror = () => {
      isSpeakingRef.current = false;
      setLiveState('LISTENING');
    };

    window.speechSynthesis.speak(utterance);
  };

  const stopSpeechSynthesis = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    isSpeakingRef.current = false;
  };

  const triggerBargeIn = () => {
    stopSpeechSynthesis();
    setLiveState('LISTENING');
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'barge_in' }));
    }
    if (sessionId) {
      fetch('http://localhost:8000/api/live/session/control', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, action: 'barge_in' }),
      }).catch(() => {});
    }
  };

  // 8. Screen Sharing Handler
  const toggleScreenSharing = async () => {
    if (isScreenSharing) {
      if (screenStreamRef.current) {
        screenStreamRef.current.getTracks().forEach((t) => t.stop());
        screenStreamRef.current = null;
      }
      setIsScreenSharing(false);
      if (sessionId) {
        fetch('http://localhost:8000/api/live/session/control', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: sessionId, action: 'toggle_screen', active: false }),
        }).catch(() => {});
      }
    } else {
      try {
        const stream = await navigator.mediaDevices.getDisplayMedia({ video: true });
        screenStreamRef.current = stream;
        if (screenRef.current) {
          screenRef.current.srcObject = stream;
        }
        setIsScreenSharing(true);
        stream.getVideoTracks()[0].onended = () => {
          setIsScreenSharing(false);
        };
        if (sessionId) {
          fetch('http://localhost:8000/api/live/session/control', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, action: 'toggle_screen', active: true }),
          }).catch(() => {});
        }
      } catch (err) {
        console.warn('Screen share cancelled or not allowed:', err);
      }
    }
  };

  // 9. Camera Flip (Front/Rear)
  const toggleFacingMode = () => {
    setFacingMode((prev) => (prev === 'user' ? 'environment' : 'user'));
  };

  // 10. End Call & Cleanup
  const handleEndCall = async () => {
    stopSpeechSynthesis();

    if (sessionId) {
      try {
        await fetch('http://localhost:8000/api/live/session/end', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: sessionId }),
        });
      } catch {}
    }

    if (wsRef.current) {
      wsRef.current.close();
    }

    if (onSyncTranscriptToChat && transcript.length > 0) {
      onSyncTranscriptToChat(transcript);
    }

    onClose(transcript);
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: isMinimized ? 'auto 24px 24px auto' : 0,
        width: isMinimized ? '380px' : '100vw',
        height: isMinimized ? '280px' : '100vh',
        background: isMinimized ? '#0f172a' : 'rgba(15, 23, 42, 0.94)',
        backdropFilter: isMinimized ? 'none' : 'blur(16px)',
        zIndex: 200,
        display: 'flex',
        flexDirection: 'column',
        borderRadius: isMinimized ? '16px' : '0px',
        boxShadow: isMinimized ? 'var(--shadow-xl)' : 'none',
        overflow: 'hidden',
        border: isMinimized ? '1px solid rgba(255, 255, 255, 0.15)' : 'none',
        transition: 'all 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        color: '#ffffff',
      }}
    >
      {/* Header Bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '12px 20px',
          background: 'rgba(0, 0, 0, 0.35)',
          borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div
            style={{
              width: '10px',
              height: '10px',
              borderRadius: '50%',
              background:
                liveState === 'SPEAKING'
                  ? '#3b82f6'
                  : liveState === 'THINKING'
                  ? '#a855f7'
                  : isMicMuted
                  ? '#f59e0b'
                  : '#22c55e',
              boxShadow: '0 0 10px currentColor',
            }}
          />
          <span style={{ fontSize: '13px', fontWeight: 700, letterSpacing: '0.5px' }}>
            AURIX LIVE
          </span>
          <span
            style={{
              fontSize: '11px',
              padding: '2px 8px',
              borderRadius: '12px',
              background: 'rgba(255, 255, 255, 0.12)',
              fontFamily: 'var(--font-mono)',
            }}
          >
            {liveState === 'SPEAKING'
              ? 'Speaking'
              : liveState === 'THINKING'
              ? 'Thinking...'
              : isMicMuted
              ? 'Mic Muted'
              : 'Listening'}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          {/* Language Selector */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '11px', background: 'rgba(255, 255, 255, 0.08)', padding: '4px 8px', borderRadius: '6px' }}>
            <Languages size={13} color="#94a3b8" />
            <select
              value={selectedLanguage}
              onChange={(e) => setSelectedLanguage(e.target.value)}
              style={{
                background: 'transparent',
                border: 'none',
                color: '#ffffff',
                fontSize: '11px',
                outline: 'none',
                cursor: 'pointer',
              }}
            >
              <option value="en" style={{ background: '#0f172a', color: '#fff' }}>English</option>
              <option value="hi" style={{ background: '#0f172a', color: '#fff' }}>हिंदी (Hindi)</option>
              <option value="es" style={{ background: '#0f172a', color: '#fff' }}>Español</option>
              <option value="fr" style={{ background: '#0f172a', color: '#fff' }}>Français</option>
              <option value="de" style={{ background: '#0f172a', color: '#fff' }}>Deutsch</option>
              <option value="ja" style={{ background: '#0f172a', color: '#fff' }}>日本語</option>
            </select>
          </div>

          {/* Transcript Toggle */}
          <button
            onClick={() => setShowTranscriptDrawer(!showTranscriptDrawer)}
            style={{
              background: showTranscriptDrawer ? 'rgba(255, 255, 255, 0.2)' : 'transparent',
              border: 'none',
              color: '#ffffff',
              padding: '6px',
              borderRadius: '6px',
              cursor: 'pointer',
            }}
            title="Toggle Transcript Drawer"
          >
            <FileText size={15} />
          </button>

          {/* Minimize / Maximize */}
          <button
            onClick={() => setIsMinimized(!isMinimized)}
            style={{ background: 'transparent', border: 'none', color: '#ffffff', padding: '6px', cursor: 'pointer' }}
            title={isMinimized ? 'Expand Call' : 'Minimize Call (Picture-in-Picture)'}
          >
            {isMinimized ? <Maximize2 size={15} /> : <Minimize2 size={15} />}
          </button>

          {/* Close / End Call */}
          <button
            onClick={handleEndCall}
            style={{
              background: '#ef4444',
              border: 'none',
              color: '#ffffff',
              padding: '6px 12px',
              borderRadius: '6px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
              fontSize: '11px',
              fontWeight: 600,
            }}
          >
            <PhoneOff size={13} />
            <span>End</span>
          </button>
        </div>
      </div>

      {/* Main Interactive Stage */}
      <div style={{ flex: 1, position: 'relative', display: 'flex', overflow: 'hidden' }}>
        {/* Viewport: Video / Screen or Voice Orb */}
        <div
          style={{
            flex: 1,
            position: 'relative',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'radial-gradient(circle at center, #1e293b 0%, #0f172a 100%)',
          }}
        >
          {/* Active Screen Sharing Feed */}
          {isScreenSharing && (
            <div style={{ width: '100%', height: '100%', position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <video
                ref={screenRef}
                autoPlay
                playsInline
                muted
                style={{ width: '100%', height: '100%', objectFit: 'contain' }}
              />
              <div
                style={{
                  position: 'absolute',
                  top: '16px',
                  left: '16px',
                  background: 'rgba(0, 0, 0, 0.65)',
                  padding: '6px 12px',
                  borderRadius: '20px',
                  fontSize: '12px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <Monitor size={14} color="#38bdf8" />
                <span>Screen Share Active</span>
              </div>
            </div>
          )}

          {/* Active Camera Feed */}
          {isCameraActive && !isScreenSharing && (
            <div style={{ width: '100%', height: '100%', position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  transform: facingMode === 'user' ? 'scaleX(-1)' : 'none',
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  top: '16px',
                  left: '16px',
                  background: 'rgba(0, 0, 0, 0.65)',
                  padding: '6px 12px',
                  borderRadius: '20px',
                  fontSize: '12px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <Camera size={14} color="#4ade80" />
                <span>Camera Stream ({facingMode === 'user' ? 'Front' : 'Rear'})</span>
              </div>
            </div>
          )}

          {/* Voice Mode Audio Visualizer Canvas */}
          {(!isCameraActive && !isScreenSharing) && (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '20px' }}>
              <canvas
                ref={canvasRef}
                width={320}
                height={320}
                style={{ borderRadius: '50%' }}
              />
              <div style={{ textAlign: 'center' }}>
                <h3 style={{ margin: '0 0 6px 0', fontSize: '1.2rem', fontWeight: 600 }}>
                  {liveState === 'SPEAKING'
                    ? 'AURIX is speaking...'
                    : liveState === 'THINKING'
                    ? 'Processing your request...'
                    : isMicMuted
                    ? 'Microphone is Muted'
                    : 'Speak naturally, I am listening'}
                </h3>
                <p style={{ margin: 0, fontSize: '13px', color: '#94a3b8' }}>
                  Natural turn-taking enabled. You can interrupt anytime.
                </p>
              </div>
            </div>
          )}

          {/* Vision analysis toast overlay */}
          {visionAnalysisStatus && (
            <div
              style={{
                position: 'absolute',
                top: '60px',
                background: 'rgba(59, 130, 246, 0.9)',
                padding: '6px 14px',
                borderRadius: '20px',
                fontSize: '12px',
                fontWeight: 600,
                boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
              }}
            >
              {visionAnalysisStatus}
            </div>
          )}

          {/* Live Captions Subtitle Box */}
          <div
            style={{
              position: 'absolute',
              bottom: '16px',
              left: '20px',
              right: '20px',
              maxWidth: '800px',
              margin: '0 auto',
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(255, 255, 255, 0.12)',
              borderRadius: '12px',
              padding: '12px 18px',
              backdropFilter: 'blur(8px)',
              display: 'flex',
              flexDirection: 'column',
              gap: '6px',
            }}
          >
            {userCaption && (
              <div style={{ fontSize: '13px', color: '#94a3b8', display: 'flex', gap: '8px' }}>
                <span style={{ fontWeight: 600, color: '#38bdf8' }}>You:</span>
                <span>{userCaption}</span>
              </div>
            )}
            {aurixCaption && (
              <div style={{ fontSize: '14px', color: '#ffffff', display: 'flex', gap: '8px', lineHeight: 1.4 }}>
                <span style={{ fontWeight: 600, color: '#4ade80' }}>AURIX:</span>
                <span>{aurixCaption}</span>
              </div>
            )}
            {!userCaption && !aurixCaption && (
              <div style={{ fontSize: '12px', color: '#64748b', fontStyle: 'italic' }}>
                Captions will appear here as you speak...
              </div>
            )}
          </div>
        </div>

        {/* Real-Time Transcript Drawer */}
        {showTranscriptDrawer && (
          <div
            style={{
              width: '320px',
              background: '#0f172a',
              borderLeft: '1px solid rgba(255, 255, 255, 0.1)',
              display: 'flex',
              flexDirection: 'column',
              height: '100%',
            }}
          >
            <div style={{ padding: '12px 16px', borderBottom: '1px solid rgba(255, 255, 255, 0.1)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '12px', fontWeight: 700 }}>Live Transcript</span>
              <button onClick={() => setShowTranscriptDrawer(false)} style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}>
                <X size={15} />
              </button>
            </div>
            <div style={{ flex: 1, overflowY: 'auto', padding: '14px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {transcript.map((t, idx) => (
                <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: '3px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 600, color: t.sender === 'user' ? '#38bdf8' : '#4ade80' }}>
                    {t.sender === 'user' ? 'You' : 'AURIX Live'}
                  </span>
                  <div
                    style={{
                      fontSize: '12px',
                      background: t.sender === 'user' ? 'rgba(56, 189, 248, 0.1)' : 'rgba(74, 222, 128, 0.1)',
                      padding: '8px 10px',
                      borderRadius: '8px',
                      lineHeight: 1.4,
                    }}
                  >
                    {t.text}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Interactive Bottom Control Toolbar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '14px',
          padding: '16px 24px',
          background: 'rgba(0, 0, 0, 0.45)',
          borderTop: '1px solid rgba(255, 255, 255, 0.1)',
        }}
      >
        {/* Mic Toggle */}
        <button
          onClick={() => setIsMicMuted(!isMicMuted)}
          style={{
            width: '46px',
            height: '46px',
            borderRadius: '50%',
            background: isMicMuted ? '#ef4444' : 'rgba(255, 255, 255, 0.15)',
            border: 'none',
            color: '#ffffff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
          }}
          title={isMicMuted ? 'Unmute Microphone' : 'Mute Microphone'}
        >
          {isMicMuted ? <MicOff size={20} /> : <Mic size={20} />}
        </button>

        {/* Camera Toggle */}
        <button
          onClick={() => setIsCameraActive(!isCameraActive)}
          style={{
            width: '46px',
            height: '46px',
            borderRadius: '50%',
            background: isCameraActive ? '#3b82f6' : 'rgba(255, 255, 255, 0.15)',
            border: 'none',
            color: '#ffffff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
          }}
          title={isCameraActive ? 'Turn Camera Off' : 'Turn Camera On'}
        >
          {isCameraActive ? <Video size={20} /> : <VideoOff size={20} />}
        </button>

        {/* Flip Camera (Front/Rear) */}
        {isCameraActive && (
          <button
            onClick={toggleFacingMode}
            style={{
              width: '46px',
              height: '46px',
              borderRadius: '50%',
              background: 'rgba(255, 255, 255, 0.15)',
              border: 'none',
              color: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: 'pointer',
            }}
            title="Switch Camera (Front / Rear)"
          >
            <SwitchCamera size={20} />
          </button>
        )}

        {/* Screen Share */}
        <button
          onClick={toggleScreenSharing}
          style={{
            width: '46px',
            height: '46px',
            borderRadius: '50%',
            background: isScreenSharing ? '#8b5cf6' : 'rgba(255, 255, 255, 0.15)',
            border: 'none',
            color: '#ffffff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
          }}
          title={isScreenSharing ? 'Stop Screen Sharing' : 'Share Screen'}
        >
          <Monitor size={20} />
        </button>

        {/* Barge-In / Interrupt Button */}
        {liveState === 'SPEAKING' && (
          <button
            onClick={triggerBargeIn}
            style={{
              padding: '8px 16px',
              borderRadius: '24px',
              background: '#f59e0b',
              border: 'none',
              color: '#0f172a',
              fontSize: '12px',
              fontWeight: 700,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
            }}
            title="Interrupt AI Speaking"
          >
            <VolumeX size={15} />
            <span>Interrupt</span>
          </button>
        )}

        {/* End Call Button */}
        <button
          onClick={handleEndCall}
          style={{
            width: '52px',
            height: '52px',
            borderRadius: '50%',
            background: '#ef4444',
            border: 'none',
            color: '#ffffff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            boxShadow: '0 4px 14px rgba(239, 68, 68, 0.4)',
          }}
          title="End Live Conversation"
        >
          <PhoneOff size={22} />
        </button>
      </div>

      {/* Security Zero-Retention Footer */}
      <div
        style={{
          padding: '6px 20px',
          background: 'rgba(0, 0, 0, 0.6)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          fontSize: '10px',
          color: '#94a3b8',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <ShieldCheck size={12} color="#4ade80" />
          <span>Zero-Retention Policy: Media frames and speech streams are processed purely in ephemeral memory.</span>
        </div>
        <span>AURIX Live v3.0</span>
      </div>
    </div>
  );
};
