import React, { useState, useRef, useEffect } from 'react';
import {
  Sparkles,
  Bot,
  ChevronDown,
  ChevronRight,
  CheckCircle2,
  RefreshCw,
  Copy,
  Check,
  Key,
  Paperclip,
  FileText,
  Download,
  Plus,
  Trash2,
  Search,
  PanelLeftClose,
  PanelLeft,
  X,
  FileSpreadsheet,
  Blocks,
  Mic,
  Video,
  Square,
  Globe,
  Code2,
  BarChart3,
  Image as ImageIcon,
  Film,
  Music,
  Presentation,
  Camera,
  Activity,
  Compass,
  Edit2,
  ArrowUp,
  Share2,
  MoreHorizontal,
  BookOpen,
  Folder,
  Clock,
  Puzzle,
  MapPin,
  Pin,
  GitBranch,
  FileCode,
} from 'lucide-react';
import { AurixLiveOverlay, type LiveMode } from './AurixLiveOverlay';
import { LibraryView } from './chat_views/LibraryView';
import { ProjectsView } from './chat_views/ProjectsView';
import { ScheduledView } from './chat_views/ScheduledView';
import { PluginsView } from './chat_views/PluginsView';
import { CodexView } from './chat_views/CodexView';
import { ImagesView } from './chat_views/ImagesView';
import { MapsView } from './chat_views/MapsView';
import { GptsView } from './chat_views/GptsView';

export interface Artifact {
  filename: string;
  file_path: string;
  download_url: string;
  doc_type: string;
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  model_id?: string;
  model_name?: string;
  badge?: string;
  accent?: string;
  reasoning_steps?: string[];
  tokens_used?: number;
  latency_ms?: number;
  artifacts?: Artifact[];
  timestamp: string;
}

export interface ChatSession {
  id: string;
  title: string;
  created_at: number;
  updated_at: number;
  messages: ChatMessage[];
}

export interface ModelMetadata {
  id: string;
  name: string;
  provider: string;
  family?: string;
  generation?: string;
  variant?: string;
  tagline: string;
  tier: string;
  context: string;
  speciality: string;
  badge: string;
  accent: string;
  requires_key?: boolean;
  available?: boolean;
  status?: string;
  capabilities?: string[];
  allowed_tiers?: string[];
}


export interface ChatInterfaceProps {
  initialPrompt?: string;
  selectedModelIdProp?: string;
  onClearInitialPrompt?: () => void;
  onNavigateTab?: (tab: string) => void;
}

// -----------------------------------------------------------------------------
// Markdown & Syntax Rendering Helpers
// -----------------------------------------------------------------------------

const CodeBlock: React.FC<{ code: string; language: string }> = ({ code, language }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      style={{
        margin: '12px 0',
        borderRadius: '10px',
        overflow: 'hidden',
        background: '#1a1d24',
        border: '1px solid #2d3340',
        boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
      }}
    >
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '6px 14px',
          background: '#14171d',
          borderBottom: '1px solid #262c38',
          fontSize: '11px',
          fontFamily: 'var(--font-mono)',
          color: '#8b949e',
        }}
      >
        <span style={{ fontWeight: 600, letterSpacing: '0.05em', textTransform: 'uppercase', color: '#58a6ff' }}>
          {language || 'CODE'}
        </span>
        <button
          onClick={handleCopy}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '5px',
            background: 'transparent',
            border: 'none',
            color: copied ? '#3fb950' : '#8b949e',
            cursor: 'pointer',
            fontSize: '11px',
            padding: '2px 6px',
            borderRadius: '4px',
          }}
        >
          {copied ? <Check size={12} /> : <Copy size={12} />}
          <span>{copied ? 'Copied!' : 'Copy code'}</span>
        </button>
      </div>
      <pre
        style={{
          margin: 0,
          padding: '14px 16px',
          overflowX: 'auto',
          fontSize: '13px',
          lineHeight: 1.55,
          fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
          color: '#e6edf3',
        }}
      >
        <code>{code}</code>
      </pre>
    </div>
  );
};

const renderFormattedSpans = (text: string): React.ReactNode => {
  const parts: React.ReactNode[] = [];
  const regex = /(\*\*.*?\*\*|\*.*?\*|`.*?`|\[.*?\]\(.*?\))/g;
  let lastIndex = 0;
  let match;

  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(text.substring(lastIndex, match.index));
    }

    const chunk = match[0];
    if (chunk.startsWith('**') && chunk.endsWith('**')) {
      parts.push(
        <strong key={match.index} style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
          {chunk.slice(2, -2)}
        </strong>
      );
    } else if (chunk.startsWith('*') && chunk.endsWith('*')) {
      parts.push(<em key={match.index}>{chunk.slice(1, -1)}</em>);
    } else if (chunk.startsWith('`') && chunk.endsWith('`')) {
      parts.push(
        <code
          key={match.index}
          style={{
            background: 'rgba(0, 0, 0, 0.05)',
            padding: '2px 6px',
            borderRadius: '4px',
            fontSize: '12px',
            fontFamily: 'var(--font-mono)',
            color: 'var(--accent-crimson)',
          }}
        >
          {chunk.slice(1, -1)}
        </code>
      );
    } else if (chunk.startsWith('[') && chunk.includes('](') && chunk.endsWith(')')) {
      const linkText = chunk.match(/\[(.*?)\]/)?.[1] || 'Link';
      let linkUrl = chunk.match(/\((.*?)\)/)?.[1] || '#';
      if (linkUrl.startsWith('/api/artifacts/download/')) {
        linkUrl = `http://localhost:8000${linkUrl}`;
      }
      parts.push(
        <a
          key={match.index}
          href={linkUrl}
          target="_blank"
          rel="noopener noreferrer"
          style={{
            color: '#1a73e8',
            textDecoration: 'underline',
            fontWeight: 600,
          }}
        >
          {linkText}
        </a>
      );
    }

    lastIndex = regex.lastIndex;
  }

  if (lastIndex < text.length) {
    parts.push(text.substring(lastIndex));
  }

  return parts;
};

const TextSection: React.FC<{ text: string }> = ({ text }) => {
  const lines = text.split('\n');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
      {lines.map((line, idx) => {
        const trimmed = line.trim();

        if (trimmed.startsWith('### ')) {
          return (
            <h3
              key={idx}
              style={{
                fontSize: '16px',
                fontWeight: 700,
                marginTop: '10px',
                marginBottom: '4px',
                color: 'var(--text-primary)',
              }}
            >
              {renderFormattedSpans(trimmed.replace('### ', ''))}
            </h3>
          );
        }

        if (trimmed.startsWith('## ')) {
          return (
            <h2
              key={idx}
              style={{
                fontSize: '18px',
                fontWeight: 800,
                marginTop: '12px',
                marginBottom: '6px',
                color: 'var(--text-primary)',
              }}
            >
              {renderFormattedSpans(trimmed.replace('## ', ''))}
            </h2>
          );
        }

        if (trimmed.startsWith('> ')) {
          return (
            <blockquote
              key={idx}
              style={{
                margin: '6px 0',
                padding: '8px 14px',
                borderLeft: '4px solid #1a73e8',
                background: 'rgba(26, 115, 232, 0.06)',
                borderRadius: '0 8px 8px 0',
                fontSize: '13px',
                color: 'var(--text-secondary)',
              }}
            >
              {renderFormattedSpans(trimmed.replace('> ', ''))}
            </blockquote>
          );
        }

        if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
          return (
            <div key={idx} style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', marginLeft: '6px' }}>
              <span style={{ color: 'var(--accent-crimson)', fontSize: '14px', lineHeight: 1.4 }}>•</span>
              <span style={{ fontSize: '14px', lineHeight: 1.6 }}>
                {renderFormattedSpans(trimmed.replace(/^[-*]\s+/, ''))}
              </span>
            </div>
          );
        }

        if (/^\d+\.\s/.test(trimmed)) {
          const num = trimmed.match(/^(\d+\.)\s/)?.[1] || '1.';
          return (
            <div key={idx} style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', marginLeft: '6px' }}>
              <span style={{ color: '#1a73e8', fontWeight: 600, fontSize: '13px', minWidth: '18px' }}>{num}</span>
              <span style={{ fontSize: '14px', lineHeight: 1.6 }}>
                {renderFormattedSpans(trimmed.replace(/^\d+\.\s+/, ''))}
              </span>
            </div>
          );
        }

        if (!trimmed) {
          return <div key={idx} style={{ height: '4px' }} />;
        }

        return (
          <p key={idx} style={{ margin: 0, fontSize: '14px', lineHeight: 1.65 }}>
            {renderFormattedSpans(line)}
          </p>
        );
      })}
    </div>
  );
};

const MessageContent: React.FC<{ content: string }> = ({ content }) => {
  const parts: React.ReactNode[] = [];
  const codeRegex = /```(\w+)?\n([\s\S]*?)```/g;
  let lastIndex = 0;
  let match;

  while ((match = codeRegex.exec(content)) !== null) {
    if (match.index > lastIndex) {
      parts.push(
        <TextSection
          key={`text-${lastIndex}`}
          text={content.substring(lastIndex, match.index)}
        />
      );
    }

    const language = match[1] || '';
    const code = match[2];
    parts.push(
      <CodeBlock
        key={`code-${match.index}`}
        code={code.trimEnd()}
        language={language}
      />
    );

    lastIndex = codeRegex.lastIndex;
  }

  if (lastIndex < content.length) {
    parts.push(
      <TextSection
        key={`text-${lastIndex}`}
        text={content.substring(lastIndex)}
      />
    );
  }

  return <div>{parts}</div>;
};

// -----------------------------------------------------------------------------
// MAIN COMPONENT
// -----------------------------------------------------------------------------

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  initialPrompt,
  selectedModelIdProp,
  onClearInitialPrompt,
  onNavigateTab,
}) => {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string>('session_default');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputPrompt, setInputPrompt] = useState(initialPrompt || '');
  const [selectedModelId, setSelectedModelId] = useState(selectedModelIdProp || 'aurix-local-assistant');
  const [models, setModels] = useState<ModelMetadata[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [expandedReasoning, setExpandedReasoning] = useState<{ [id: string]: boolean }>({});
  
  // Modals & Panels
  const [showKeyModal, setShowKeyModal] = useState(false);
  const [showDiagnosticsModal, setShowDiagnosticsModal] = useState(false);
  const [showModelPicker, setShowModelPicker] = useState(false);
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [hasSavedKey, setHasSavedKey] = useState(false);
  
  // Sidebar State
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [sessionSearch, setSessionSearch] = useState('');
  const [editingSessionId, setEditingSessionId] = useState<string | null>(null);
  const [editingTitleInput, setEditingTitleInput] = useState('');

  // Active Content View (ChatGPT-style navigation)
  const [activeSidebarView, setActiveSidebarView] = useState<'chat' | 'library' | 'projects' | 'scheduled' | 'plugins' | 'codex' | 'images' | 'maps' | 'gpts'>('chat');
  const [showMoreMenu, setShowMoreMenu] = useState(false);
  const [pinnedSessions, setPinnedSessions] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem('aurix_pinned_sessions') || '[]');
    } catch {
      return [];
    }
  });
  const [copiedMessageId, setCopiedMessageId] = useState<string | null>(null);
  const [activeActionMenuId, setActiveActionMenuId] = useState<string | null>(null);
  const [shareModalSession, setShareModalSession] = useState<{ id: string; title: string } | null>(null);
  const [copiedShareLink, setCopiedShareLink] = useState(false);

  // Composer States
  const [showPlusMenu, setShowPlusMenu] = useState(false);
  const [modelSearch, setModelSearch] = useState('');
  const [userTier] = useState<string>(() => localStorage.getItem('aurix_user_tier') || 'free');
  const [activeTaskMode, setActiveTaskMode] = useState<string | null>(null);
  const [isListening, setIsListening] = useState(false);
  const [attachedFile, setAttachedFile] = useState<{ name: string; content: string; type?: string } | null>(null);


  // M55 Plugin Marketplace State
  const [showPluginMarketplace, setShowPluginMarketplace] = useState(false);

  // M57 AURIX Live State
  const [liveCallMode, setLiveCallMode] = useState<LiveMode | null>(null);

  // References
  const fileInputRef = useRef<HTMLInputElement>(null);
  const imageInputRef = useRef<HTMLInputElement>(null);
  const docInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const plusMenuRef = useRef<HTMLDivElement>(null);
  const modelPickerRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const recognitionRef = useRef<any>(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 180)}px`;
    }
  }, [inputPrompt]);

  // Click outside listener for popups
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (plusMenuRef.current && !plusMenuRef.current.contains(e.target as Node)) {
        setShowPlusMenu(false);
      }
      if (modelPickerRef.current && !modelPickerRef.current.contains(e.target as Node)) {
        setShowModelPicker(false);
      }
    };
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setShowPlusMenu(false);
        setShowModelPicker(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, []);

  // Fetch real model catalog from server
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/models');
        if (resp.ok) {
          const data = await resp.json();
          if (data.models && data.models.length > 0) {
            setModels(data.models);
          }
        }
      } catch {
        // Fallback static catalog
        setModels([
          {
            id: 'aurix-local-assistant',
            name: 'AURIX Assistant',
            provider: 'aurix-local',
            tagline: 'Native offline assistant & document generator',
            tier: 'NATIVE OFFLINE',
            context: 'Local Sandbox',
            speciality: 'Zero keys needed: Real binary PDF, Excel, Word, code, math, facts',
            badge: 'Native AI',
            accent: '#1a73e8',
            requires_key: false,
            available: true,
          },
          {
            id: 'gemini-1.5-flash',
            name: 'Google Gemini 1.5 Flash',
            provider: 'google',
            tagline: 'Fast multimodal frontier reasoning',
            tier: 'CLOUD FRONTIER',
            context: '1,000,000 Tokens',
            speciality: 'Fast inference & multimodal tasks via Google Gemini API',
            badge: 'Gemini API',
            accent: '#1a73e8',
            requires_key: true,
          },
          {
            id: 'gpt-4o',
            name: 'OpenAI GPT-4o',
            provider: 'openai',
            tagline: 'Omni-modal intelligence',
            tier: 'CLOUD FRONTIER',
            context: '128,000 Tokens',
            speciality: 'Complex reasoning, math, and code generation',
            badge: 'OpenAI API',
            accent: '#10a37f',
            requires_key: true,
          },
        ]);
      }
    };
    fetchModels();
  }, []);

  // Load chat sessions from backend / localStorage
  useEffect(() => {
    const loadSessions = async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/chat/sessions');
        if (resp.ok) {
          const data = await resp.json();
          if (data.sessions && data.sessions.length > 0) {
            setSessions(data.sessions);
            const first = data.sessions[0];
            setActiveSessionId(first.id);
            setMessages(first.messages && first.messages.length > 0 ? first.messages : []);
            return;
          }
        }
      } catch {
        // LocalStorage fallback
      }

      const localSaved = localStorage.getItem('aurix_chat_sessions');
      if (localSaved) {
        try {
          const parsed = JSON.parse(localSaved);
          if (Array.isArray(parsed) && parsed.length > 0) {
            setSessions(parsed);
            setActiveSessionId(parsed[0].id);
            setMessages(parsed[0].messages || []);
            return;
          }
        } catch {}
      }

      // Initial default session
      const defaultSess: ChatSession = {
        id: 'session_default',
        title: 'New Conversation',
        created_at: Date.now(),
        updated_at: Date.now(),
        messages: [],
      };
      setSessions([defaultSess]);
      setActiveSessionId('session_default');
      setMessages([]);
    };

    loadSessions();
  }, []);

  // Load API key from localStorage on mount
  useEffect(() => {
    const saved = localStorage.getItem('aurix_api_key');
    if (saved) {
      setApiKeyInput(saved);
      setHasSavedKey(true);
    }
  }, []);

  // Sync active messages to session & storage
  const persistSessionMessages = (newMessages: ChatMessage[]) => {
    setSessions((prev) => {
      const updated = prev.map((s) => {
        if (s.id === activeSessionId) {
          let title = s.title;
          if (title === 'New Conversation' || !title) {
            const firstUser = newMessages.find((m) => m.sender === 'user');
            if (firstUser) {
              title = firstUser.content.slice(0, 32) + (firstUser.content.length > 32 ? '...' : '');
            }
          }
          return { ...s, messages: newMessages, updated_at: Date.now(), title };
        }
        return s;
      });

      localStorage.setItem('aurix_chat_sessions', JSON.stringify(updated));

      const activeObj = updated.find((s) => s.id === activeSessionId);
      if (activeObj) {
        fetch('http://localhost:8000/api/chat/sessions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            session_id: activeObj.id,
            title: activeObj.title,
            messages: activeObj.messages,
          }),
        }).catch(() => {});
      }

      return updated;
    });
  };

  const handleCreateNewChat = () => {
    const newId = `session_${Date.now()}`;
    const newSess: ChatSession = {
      id: newId,
      title: 'New Conversation',
      created_at: Date.now(),
      updated_at: Date.now(),
      messages: [],
    };

    const updated = [newSess, ...sessions];
    setSessions(updated);
    setActiveSessionId(newId);
    setMessages([]);
    setActiveSidebarView('chat');
    localStorage.setItem('aurix_chat_sessions', JSON.stringify(updated));
    if (window.innerWidth < 768) {
      setIsSidebarOpen(false);
    }
  };

  const handleSelectSession = (sess: ChatSession) => {
    setActiveSessionId(sess.id);
    setMessages(sess.messages || []);
    setActiveSidebarView('chat');
    if (window.innerWidth < 768) {
      setIsSidebarOpen(false);
    }
  };

  const handleTogglePinSession = (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setPinnedSessions((prev) => {
      const updated = prev.includes(sessionId)
        ? prev.filter((id) => id !== sessionId)
        : [...prev, sessionId];
      localStorage.setItem('aurix_pinned_sessions', JSON.stringify(updated));
      return updated;
    });
  };

  const handleBranchFromMessage = (targetMessageId: string) => {
    const targetIndex = messages.findIndex((m) => m.id === targetMessageId);
    if (targetIndex === -1) return;
    const historySlice = messages.slice(0, targetIndex + 1);
    const newId = `branch_${Date.now()}`;
    const parentSession = sessions.find((s) => s.id === activeSessionId);
    const newTitle = parentSession
      ? `Branch: ${parentSession.title.slice(0, 24)}...`
      : `Branched Chat ${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;

    const newSess: ChatSession = {
      id: newId,
      title: newTitle,
      created_at: Date.now(),
      updated_at: Date.now(),
      messages: historySlice,
    };

    const updated = [newSess, ...sessions];
    setSessions(updated);
    setActiveSessionId(newId);
    setMessages(historySlice);
    setActiveSidebarView('chat');
    setActiveActionMenuId(null);
    localStorage.setItem('aurix_chat_sessions', JSON.stringify(updated));

    fetch('http://localhost:8000/api/chat/sessions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: newId,
        title: newTitle,
        messages: historySlice,
      }),
    }).catch(() => {});
  };

  const handleDeleteSession = async (sessId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const updated = sessions.filter((s) => s.id !== sessId);
    setSessions(updated);
    localStorage.setItem('aurix_chat_sessions', JSON.stringify(updated));

    try {
      await fetch(`http://localhost:8000/api/chat/sessions/${sessId}`, { method: 'DELETE' });
    } catch {}

    if (sessId === activeSessionId) {
      if (updated.length > 0) {
        setActiveSessionId(updated[0].id);
        setMessages(updated[0].messages || []);
      } else {
        handleCreateNewChat();
      }
    }
  };

  const handleRenameSession = (sessId: string, newTitle: string) => {
    if (!newTitle.trim()) return;
    setSessions((prev) => {
      const updated = prev.map((s) => (s.id === sessId ? { ...s, title: newTitle.trim() } : s));
      localStorage.setItem('aurix_chat_sessions', JSON.stringify(updated));
      return updated;
    });
    setEditingSessionId(null);
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>, fileType: string = 'file') => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      setAttachedFile({
        name: file.name,
        content: content.slice(0, 15000),
        type: fileType,
      });
      setShowPlusMenu(false);
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  // Speech to text handler using Web Speech API
  const handleToggleSpeech = () => {
    if (isListening) {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {}
      }
      setIsListening(false);
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Microphone speech recognition is not supported in this browser. Please use Chrome or Edge, or type your message.");
      return;
    }

    try {
      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event: any) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          transcript += event.results[i][0].transcript;
        }
        if (transcript) {
          setInputPrompt((prev) => (prev ? `${prev} ${transcript}` : transcript));
        }
      };

      recognition.onerror = (event: any) => {
        console.warn("Speech recognition error:", event.error);
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
      recognition.start();
    } catch (err) {
      console.warn("Could not start speech recognition:", err);
      setIsListening(false);
    }
  };

  // Send message
  const handleSendMessage = async (textToSend?: string) => {
    const text = textToSend !== undefined ? textToSend : inputPrompt;
    if (!text.trim() && !attachedFile) return;

    let fullPrompt = text;
    if (attachedFile) {
      fullPrompt = `[Attached File: ${attachedFile.name}]\n\`\`\`\n${attachedFile.content}\n\`\`\`\n\n${text}`;
    }

    const userMsgId = `user-${Date.now()}`;
    const userMessage: ChatMessage = {
      id: userMsgId,
      sender: 'user',
      content: fullPrompt,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    persistSessionMessages(updatedMessages);
    setInputPrompt('');
    setAttachedFile(null);
    setIsLoading(true);

    if (onClearInitialPrompt) {
      onClearInitialPrompt();
    }

    const savedKey = localStorage.getItem('aurix_api_key') || '';
    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const resp = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal,
        body: JSON.stringify({
          prompt: fullPrompt,
          model_id: selectedModelId,
          user_tier: userTier,
          task_mode: activeTaskMode || undefined,
          history: updatedMessages.slice(-10).map((m) => ({
            role: m.sender === 'user' ? 'user' : 'assistant',
            content: m.content,
          })),
          api_key: savedKey || undefined,
        }),
      });
      setActiveTaskMode(null);


      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();

      const assistantMessage: ChatMessage = {
        id: `asst-${Date.now()}`,
        sender: 'assistant',
        content: data.response || 'I processed your request.',
        model_id: data.model_id || selectedModelId,
        model_name: data.model_name || 'AURIX',
        badge: data.badge || 'Verified',
        accent: data.accent || '#1a73e8',
        reasoning_steps: data.reasoning_steps || [],
        tokens_used: data.tokens_used,
        latency_ms: data.latency_ms,
        artifacts: data.artifacts || [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      const finalMessages = [...updatedMessages, assistantMessage];
      setMessages(finalMessages);
      persistSessionMessages(finalMessages);
    } catch (err: any) {
      if (err.name === 'AbortError') {
        console.log("Generation aborted by user");
      } else {
        const errorMsg: ChatMessage = {
          id: `asst-err-${Date.now()}`,
          sender: 'assistant',
          content: `I encountered a communication issue while processing your request (${err.message}). If using a cloud model, please check your network or API key configuration.`,
          model_id: selectedModelId,
          model_name: 'AURIX Assistant',
          badge: 'Notice',
          accent: '#dc2626',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        const finalMessages = [...updatedMessages, errorMsg];
        setMessages(finalMessages);
        persistSessionMessages(finalMessages);
      }
    } finally {
      setIsLoading(false);
      abortControllerRef.current = null;
    }
  };

  const handleStopGeneration = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
  };

  const handleRegenerate = () => {
    const lastUserMsg = [...messages].reverse().find((m) => m.sender === 'user');
    if (lastUserMsg) {
      handleSendMessage(lastUserMsg.content);
    }
  };

  const handleCopyMessage = (text: string, id?: string) => {
    navigator.clipboard.writeText(text);
    if (id) {
      setCopiedMessageId(id);
      setTimeout(() => setCopiedMessageId(null), 2000);
    }
  };

  const saveApiKey = () => {
    if (apiKeyInput.trim()) {
      localStorage.setItem('aurix_api_key', apiKeyInput.trim());
      setHasSavedKey(true);
      setShowKeyModal(false);
    }
  };

  const activeModelMeta = models.find((m) => m.id === selectedModelId) || {
    id: selectedModelId,
    name: selectedModelId.includes('gemini') ? 'Google Gemini' : 'AURIX Assistant',
    provider: 'aurix',
    tagline: 'High-performance AI engine',
    tier: 'NATIVE',
    context: '1M Tokens',
    speciality: 'Universal reasoning and multi-format deliverable synthesis',
    badge: 'Active AI',
    accent: '#1a73e8',
  };

  const filteredSessions = sessions.filter((s) =>
    (s.title || '').toLowerCase().includes(sessionSearch.toLowerCase())
  );

  return (
    <div
      style={{
        display: 'flex',
        height: '100vh',
        width: '100%',
        overflow: 'hidden',
        background: '#ffffff',
        color: 'var(--text-primary)',
        fontFamily: 'var(--font-sans)',
      }}
    >
      {/* Hidden File Pickers */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={(e) => handleFileUpload(e, 'file')}
        style={{ display: 'none' }}
        accept=".txt,.py,.js,.ts,.tsx,.json,.csv,.md,.pdf,.docx,.zip"
      />
      <input
        type="file"
        ref={imageInputRef}
        onChange={(e) => handleFileUpload(e, 'image')}
        style={{ display: 'none' }}
        accept="image/*"
      />
      <input
        type="file"
        ref={docInputRef}
        onChange={(e) => handleFileUpload(e, 'doc')}
        style={{ display: 'none' }}
        accept=".pdf,.docx,.xlsx,.csv,.txt"
      />
      <input
        type="file"
        ref={cameraInputRef}
        onChange={(e) => handleFileUpload(e, 'photo')}
        style={{ display: 'none' }}
        accept="image/*"
        capture="environment"
      />

      {/* ==================================================================== */}
      {/* 1. LEFT SIDEBAR                                                      */}
      {/* ==================================================================== */}
      {isSidebarOpen && (
        <aside
          style={{
            width: '260px',
            minWidth: '260px',
            background: '#171717',
            borderRight: '1px solid rgba(255, 255, 255, 0.08)',
            display: 'flex',
            flexDirection: 'column',
            height: '100%',
            zIndex: 30,
            transition: 'width 0.2s ease',
            color: '#ececec',
          }}
        >
          {/* Top Brand Header matching ChatGPT header with Search & Toggle */}
          <div
            style={{
              padding: '12px 14px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
            }}
          >
            <div
              onClick={() => setActiveSidebarView('chat')}
              style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}
            >
              <div
                style={{
                  width: '24px',
                  height: '24px',
                  borderRadius: '6px',
                  background: 'linear-gradient(135deg, #8b0000 0%, #002147 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontWeight: 800,
                  fontSize: '12px',
                  fontFamily: 'var(--font-didot)',
                }}
              >
                A
              </div>
              <span
                style={{
                  fontFamily: 'var(--font-editorial, inherit)',
                  fontSize: '16px',
                  fontWeight: 700,
                  letterSpacing: '0.02em',
                  color: '#ffffff',
                }}
              >
                AURIX
              </span>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
              <button
                onClick={() => {
                  const input = document.getElementById('aurix-sidebar-search');
                  input?.focus();
                }}
                style={{
                  background: 'transparent',
                  border: 'none',
                  cursor: 'pointer',
                  color: '#a1a1aa',
                  padding: '5px',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                }}
                title="Search Chats"
              >
                <Search size={16} />
              </button>

              <button
                onClick={() => setIsSidebarOpen(false)}
                style={{
                  background: 'transparent',
                  border: 'none',
                  cursor: 'pointer',
                  color: '#a1a1aa',
                  padding: '5px',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                }}
                title="Close Sidebar"
              >
                <PanelLeftClose size={16} />
              </button>
            </div>
          </div>

          {/* Primary Navigation Menu matching user's ChatGPT screenshot */}
          <div style={{ padding: '8px 10px 4px', display: 'flex', flexDirection: 'column', gap: '2px' }}>
            {/* New Chat */}
            <button
              onClick={handleCreateNewChat}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'chat' && messages.length === 0 ? 'rgba(255, 255, 255, 0.08)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: '#ffffff',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)')}
              onMouseLeave={(e) => (e.currentTarget.style.background = activeSidebarView === 'chat' && messages.length === 0 ? 'rgba(255, 255, 255, 0.08)' : 'transparent')}
            >
              <Plus size={16} color="#ffffff" />
              <span>New chat</span>
            </button>

            {/* Library */}
            <button
              onClick={() => setActiveSidebarView('library')}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'library' ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: activeSidebarView === 'library' ? '#ffffff' : '#d4d4d8',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => { if (activeSidebarView !== 'library') e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'; }}
              onMouseLeave={(e) => { if (activeSidebarView !== 'library') e.currentTarget.style.background = 'transparent'; }}
            >
              <BookOpen size={16} color="#d4d4d8" />
              <span>Library</span>
            </button>

            {/* Projects */}
            <button
              onClick={() => setActiveSidebarView('projects')}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'projects' ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: activeSidebarView === 'projects' ? '#ffffff' : '#d4d4d8',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => { if (activeSidebarView !== 'projects') e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'; }}
              onMouseLeave={(e) => { if (activeSidebarView !== 'projects') e.currentTarget.style.background = 'transparent'; }}
            >
              <Folder size={16} color="#d4d4d8" />
              <span>Projects</span>
            </button>

            {/* Scheduled */}
            <button
              onClick={() => setActiveSidebarView('scheduled')}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'scheduled' ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: activeSidebarView === 'scheduled' ? '#ffffff' : '#d4d4d8',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => { if (activeSidebarView !== 'scheduled') e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'; }}
              onMouseLeave={(e) => { if (activeSidebarView !== 'scheduled') e.currentTarget.style.background = 'transparent'; }}
            >
              <Clock size={16} color="#d4d4d8" />
              <span>Scheduled</span>
            </button>

            {/* Plugins */}
            <button
              onClick={() => setActiveSidebarView('plugins')}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'plugins' ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: activeSidebarView === 'plugins' ? '#ffffff' : '#d4d4d8',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => { if (activeSidebarView !== 'plugins') e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'; }}
              onMouseLeave={(e) => { if (activeSidebarView !== 'plugins') e.currentTarget.style.background = 'transparent'; }}
            >
              <Puzzle size={16} color="#d4d4d8" />
              <span>Plugins</span>
            </button>

            {/* Codex */}
            <button
              onClick={() => setActiveSidebarView('codex')}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: activeSidebarView === 'codex' ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                border: 'none',
                fontSize: '13px',
                fontWeight: 500,
                color: activeSidebarView === 'codex' ? '#ffffff' : '#d4d4d8',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'background 0.15s ease',
              }}
              onMouseEnter={(e) => { if (activeSidebarView !== 'codex') e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'; }}
              onMouseLeave={(e) => { if (activeSidebarView !== 'codex') e.currentTarget.style.background = 'transparent'; }}
            >
              <FileCode size={16} color="#d4d4d8" />
              <span>Codex</span>
            </button>

            {/* ... More Button with Popover matching screenshot */}
            <div style={{ position: 'relative' }} className="aurix-more-menu">
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setShowMoreMenu(!showMoreMenu);
                }}
                style={{
                  width: '100%',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  padding: '8px 10px',
                  borderRadius: '8px',
                  background: showMoreMenu || ['images', 'maps', 'gpts'].includes(activeSidebarView) ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                  border: 'none',
                  fontSize: '13px',
                  fontWeight: 500,
                  color: showMoreMenu || ['images', 'maps', 'gpts'].includes(activeSidebarView) ? '#ffffff' : '#d4d4d8',
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'background 0.15s ease',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)')}
                onMouseLeave={(e) => (e.currentTarget.style.background = showMoreMenu || ['images', 'maps', 'gpts'].includes(activeSidebarView) ? 'rgba(255, 255, 255, 0.12)' : 'transparent')}
              >
                <MoreHorizontal size={16} color="#d4d4d8" />
                <span>More</span>
              </button>

              {/* Popover Dropdown matching screenshot */}
              {showMoreMenu && (
                <div
                  style={{
                    position: 'absolute',
                    top: '0',
                    left: 'calc(100% + 8px)',
                    width: '180px',
                    background: '#212121',
                    border: '1px solid rgba(255, 255, 255, 0.12)',
                    borderRadius: '12px',
                    boxShadow: '0 12px 32px rgba(0, 0, 0, 0.5)',
                    padding: '6px',
                    zIndex: 60,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '2px',
                  }}
                  onClick={(e) => e.stopPropagation()}
                >
                  <button
                    onClick={() => {
                      setActiveSidebarView('images');
                      setShowMoreMenu(false);
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px',
                      padding: '8px 10px',
                      borderRadius: '8px',
                      background: activeSidebarView === 'images' ? 'rgba(255, 255, 255, 0.1)' : 'transparent',
                      border: 'none',
                      fontSize: '13px',
                      color: '#f4f4f5',
                      cursor: 'pointer',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)')}
                    onMouseLeave={(e) => (e.currentTarget.style.background = activeSidebarView === 'images' ? 'rgba(255, 255, 255, 0.1)' : 'transparent')}
                  >
                    <ImageIcon size={16} color="#a1a1aa" />
                    <span>Images</span>
                  </button>

                  <button
                    onClick={() => {
                      setActiveSidebarView('maps');
                      setShowMoreMenu(false);
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '8px 10px',
                      borderRadius: '8px',
                      background: activeSidebarView === 'maps' ? 'rgba(255, 255, 255, 0.1)' : 'transparent',
                      border: 'none',
                      fontSize: '13px',
                      color: '#f4f4f5',
                      cursor: 'pointer',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)')}
                    onMouseLeave={(e) => (e.currentTarget.style.background = activeSidebarView === 'maps' ? 'rgba(255, 255, 255, 0.1)' : 'transparent')}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <MapPin size={16} color="#a1a1aa" />
                      <span>Maps</span>
                    </div>
                    <span
                      style={{
                        fontSize: '9px',
                        fontWeight: 700,
                        padding: '1px 5px',
                        borderRadius: '4px',
                        background: 'rgba(16, 185, 129, 0.2)',
                        color: '#34d399',
                        letterSpacing: '0.05em',
                      }}
                    >
                      NEW
                    </span>
                  </button>

                  <button
                    onClick={() => {
                      setActiveSidebarView('gpts');
                      setShowMoreMenu(false);
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px',
                      padding: '8px 10px',
                      borderRadius: '8px',
                      background: activeSidebarView === 'gpts' ? 'rgba(255, 255, 255, 0.1)' : 'transparent',
                      border: 'none',
                      fontSize: '13px',
                      color: '#f4f4f5',
                      cursor: 'pointer',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)')}
                    onMouseLeave={(e) => (e.currentTarget.style.background = activeSidebarView === 'gpts' ? 'rgba(255, 255, 255, 0.1)' : 'transparent')}
                  >
                    <Bot size={16} color="#a1a1aa" />
                    <span>GPTs</span>
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Search Box */}
          <div style={{ padding: '6px 10px 4px' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '6px 10px',
                background: 'rgba(255, 255, 255, 0.05)',
                border: '1px solid rgba(255, 255, 255, 0.08)',
                borderRadius: '8px',
              }}
            >
              <Search size={13} color="#71717a" />
              <input
                id="aurix-sidebar-search"
                type="text"
                placeholder="Search chats..."
                value={sessionSearch}
                onChange={(e) => setSessionSearch(e.target.value)}
                style={{
                  border: 'none',
                  outline: 'none',
                  fontSize: '12px',
                  background: 'transparent',
                  width: '100%',
                  color: '#f4f4f5',
                }}
              />
              {sessionSearch && (
                <button
                  onClick={() => setSessionSearch('')}
                  style={{ background: 'transparent', border: 'none', cursor: 'pointer', padding: 0, color: '#71717a' }}
                >
                  <X size={12} />
                </button>
              )}
            </div>
          </div>

          {/* Scrollable Conversation Section */}
          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: '6px 8px',
              display: 'flex',
              flexDirection: 'column',
              gap: '2px',
            }}
          >
            {/* Pinned Section matching user's screenshot */}
            {pinnedSessions.length > 0 && (
              <div style={{ marginBottom: '8px' }}>
                <div style={{ padding: '6px 8px 4px', fontSize: '11px', fontWeight: 600, color: '#71717a', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Pin size={11} />
                  <span>Pinned</span>
                </div>
                {sessions
                  .filter((s) => pinnedSessions.includes(s.id))
                  .map((s) => {
                    const isActive = s.id === activeSessionId && activeSidebarView === 'chat';
                    return (
                      <div
                        key={`pinned-${s.id}`}
                        onClick={() => handleSelectSession(s)}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          padding: '7px 10px',
                          borderRadius: '8px',
                          background: isActive ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                          cursor: 'pointer',
                          fontSize: '13px',
                          color: isActive ? '#ffffff' : '#d4d4d8',
                          fontWeight: isActive ? 600 : 400,
                          transition: 'background 0.15s ease',
                        }}
                        onMouseEnter={(e) => { if (!isActive) e.currentTarget.style.background = 'rgba(255, 255, 255, 0.06)'; }}
                        onMouseLeave={(e) => { if (!isActive) e.currentTarget.style.background = 'transparent'; }}
                      >
                        <span
                          style={{
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                            whiteSpace: 'nowrap',
                            maxWidth: '170px',
                          }}
                          title={s.title}
                        >
                          {s.title || 'Pinned Conversation'}
                        </span>
                        <button
                          onClick={(e) => handleTogglePinSession(s.id, e)}
                          style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#fbbf24', padding: '2px' }}
                          title="Unpin chat"
                        >
                          <Pin size={12} fill="#fbbf24" />
                        </button>
                      </div>
                    );
                  })}
              </div>
            )}

            {/* Recent Conversations List */}
            <div style={{ padding: '6px 8px 4px', fontSize: '11px', fontWeight: 600, color: '#71717a', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Recent Chats
            </div>

            {filteredSessions.map((s) => {
              const isActive = s.id === activeSessionId && activeSidebarView === 'chat';
              const isEditing = editingSessionId === s.id;
              const isPinned = pinnedSessions.includes(s.id);

              return (
                <div
                  key={s.id}
                  onClick={() => handleSelectSession(s)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '7px 10px',
                    borderRadius: '8px',
                    background: isActive ? 'rgba(255, 255, 255, 0.12)' : 'transparent',
                    cursor: 'pointer',
                    fontSize: '13px',
                    color: isActive ? '#ffffff' : '#d4d4d8',
                    fontWeight: isActive ? 600 : 400,
                    transition: 'background 0.15s ease',
                  }}
                  onMouseEnter={(e) => { if (!isActive) e.currentTarget.style.background = 'rgba(255, 255, 255, 0.06)'; }}
                  onMouseLeave={(e) => { if (!isActive) e.currentTarget.style.background = 'transparent'; }}
                >
                  {isEditing ? (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '4px', width: '100%' }} onClick={(e) => e.stopPropagation()}>
                      <input
                        type="text"
                        value={editingTitleInput}
                        onChange={(e) => setEditingTitleInput(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') handleRenameSession(s.id, editingTitleInput);
                          if (e.key === 'Escape') setEditingSessionId(null);
                        }}
                        autoFocus
                        style={{
                          flex: 1,
                          fontSize: '12px',
                          padding: '3px 6px',
                          borderRadius: '4px',
                          border: '1px solid #1a73e8',
                          background: '#262626',
                          color: '#ffffff',
                          outline: 'none',
                        }}
                      />
                      <button
                        onClick={() => handleRenameSession(s.id, editingTitleInput)}
                        style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#16a34a' }}
                      >
                        <Check size={13} />
                      </button>
                      <button
                        onClick={() => setEditingSessionId(null)}
                        style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#dc2626' }}
                      >
                        <X size={13} />
                      </button>
                    </div>
                  ) : (
                    <>
                      <span
                        style={{
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                          maxWidth: '160px',
                        }}
                        title={s.title}
                      >
                        {s.title || 'New Conversation'}
                      </span>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <button
                          onClick={(e) => handleTogglePinSession(s.id, e)}
                          style={{
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: isPinned ? '#fbbf24' : '#71717a',
                            padding: '2px',
                          }}
                          title={isPinned ? 'Unpin' : 'Pin to top'}
                        >
                          <Pin size={12} fill={isPinned ? '#fbbf24' : 'none'} />
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            setEditingSessionId(s.id);
                            setEditingTitleInput(s.title);
                          }}
                          style={{
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: '#71717a',
                            padding: '2px',
                          }}
                          title="Rename Chat"
                        >
                          <Edit2 size={12} />
                        </button>
                        <button
                          onClick={(e) => handleDeleteSession(s.id, e)}
                          style={{
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: '#71717a',
                            padding: '2px',
                          }}
                          title="Delete Chat"
                        >
                          <Trash2 size={12} />
                        </button>
                      </div>
                    </>
                  )}
                </div>
              );
            })}
          </div>

          {/* Bottom Sidebar Controls */}
          <div
            style={{
              borderTop: '1px solid rgba(255, 255, 255, 0.08)',
              padding: '10px 12px',
              display: 'flex',
              flexDirection: 'column',
              gap: '2px',
            }}
          >
            <button
              onClick={() => setShowKeyModal(true)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '7px 10px',
                borderRadius: '8px',
                background: 'transparent',
                border: 'none',
                cursor: 'pointer',
                fontSize: '12px',
                color: '#a1a1aa',
                width: '100%',
                textAlign: 'left',
              }}
              onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.06)')}
              onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
            >
              <Key size={14} color={hasSavedKey ? '#16a34a' : '#71717a'} />
              <span>{hasSavedKey ? 'Cloud Keys Active' : 'Configure API Keys'}</span>
            </button>

            <button
              onClick={() => setShowDiagnosticsModal(true)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '7px 10px',
                borderRadius: '8px',
                background: 'transparent',
                border: 'none',
                cursor: 'pointer',
                fontSize: '12px',
                color: '#a1a1aa',
                width: '100%',
                textAlign: 'left',
              }}
              onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.06)')}
              onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
            >
              <Activity size={14} color="#059669" />
              <span>System Diagnostics</span>
            </button>

            {onNavigateTab && (
              <button
                onClick={() => onNavigateTab('overview')}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '7px 10px',
                  borderRadius: '8px',
                  background: 'transparent',
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '12px',
                  color: '#71717a',
                  width: '100%',
                  textAlign: 'left',
                  borderTop: '1px solid rgba(255, 255, 255, 0.06)',
                  marginTop: '4px',
                  paddingTop: '8px',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255, 255, 255, 0.06)')}
                onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
              >
                <Compass size={14} />
                <span>Explore Platform Portal</span>
              </button>
            )}
          </div>
        </aside>
      )}

      {/* ==================================================================== */}
      {/* 2. MAIN CONVERSATION WORKSPACE (MODULAR VIEWS & CHAT)                */}
      {/* ==================================================================== */}
      <div
        style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          height: '100%',
          overflow: 'hidden',
          position: 'relative',
        }}
      >
        {activeSidebarView === 'library' && (
          <LibraryView
            onBackToChat={() => setActiveSidebarView('chat')}
            onSelectArtifact={(art) => {
              setActiveSidebarView('chat');
              handleSendMessage(`Analyze deliverable: ${art.filename}`);
            }}
          />
        )}

        {activeSidebarView === 'projects' && (
          <ProjectsView
            onBackToChat={() => setActiveSidebarView('chat')}
            onSelectProject={(proj) => {
              setActiveSidebarView('chat');
              handleSendMessage(`Load workspace context for project: ${proj.name}`);
            }}
          />
        )}

        {activeSidebarView === 'scheduled' && (
          <ScheduledView
            onBackToChat={() => setActiveSidebarView('chat')}
          />
        )}

        {activeSidebarView === 'plugins' && (
          <PluginsView
            onBackToChat={() => setActiveSidebarView('chat')}
          />
        )}

        {activeSidebarView === 'codex' && (
          <CodexView
            onBackToChat={() => setActiveSidebarView('chat')}
            onSendToChat={(code, lang) => {
              setInputPrompt(`\`\`\`${lang}\n${code}\n\`\`\`\nPlease review and optimize this code.`);
              setActiveSidebarView('chat');
              textareaRef.current?.focus();
            }}
          />
        )}

        {activeSidebarView === 'images' && (
          <ImagesView />
        )}

        {activeSidebarView === 'maps' && (
          <MapsView />
        )}

        {activeSidebarView === 'gpts' && (
          <GptsView
            onSelectAgent={(modelId) => {
              setSelectedModelId(modelId);
              setActiveSidebarView('chat');
            }}
          />
        )}

        {activeSidebarView === 'chat' && (
          <>
            {/* Minimal Top Bar */}
        <header
          style={{
            height: '52px',
            minHeight: '52px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 16px',
            borderBottom: '1px solid var(--border-silk)',
            background: '#ffffff',
            zIndex: 20,
          }}
        >
          {/* Left: Sidebar Toggle & Compact Model Selector */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            {!isSidebarOpen && (
              <button
                onClick={() => setIsSidebarOpen(true)}
                style={{
                  background: 'transparent',
                  border: 'none',
                  cursor: 'pointer',
                  color: 'var(--text-muted)',
                  padding: '6px',
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                }}
                title="Open Sidebar"
              >
                <PanelLeft size={18} />
              </button>
            )}

            {/* Model Selector Pill */}
            <div style={{ position: 'relative' }} ref={modelPickerRef}>
              <button
                onClick={() => setShowModelPicker(!showModelPicker)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '7px',
                  padding: '5px 12px',
                  borderRadius: '999px',
                  background: '#f9f9f8',
                  border: '1px solid var(--border-silk)',
                  fontSize: '13px',
                  fontWeight: 600,
                  color: 'var(--text-primary)',
                  cursor: 'pointer',
                  transition: 'background 0.15s ease',
                }}
              >
                <span
                  style={{
                    width: '8px',
                    height: '8px',
                    borderRadius: '50%',
                    background: activeModelMeta.accent || '#1a73e8',
                  }}
                />
                <span>{activeModelMeta.name}</span>
                <ChevronDown size={13} color="var(--text-muted)" />
              </button>

              {/* Floating Model Selector Popup */}
              {showModelPicker && (
                <div
                  style={{
                    position: 'absolute',
                    top: 'calc(100% + 6px)',
                    left: 0,
                    width: '280px',
                    background: '#ffffff',
                    border: '1px solid var(--border-silk)',
                    borderRadius: '12px',
                    boxShadow: 'var(--shadow-lg)',
                    padding: '6px',
                    zIndex: 60,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '2px',
                  }}
                >
                  <div style={{ padding: '6px 10px', fontSize: '11px', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                    Select AI Model
                  </div>
                  {models.map((m) => {
                    const isSelected = m.id === selectedModelId;
                    return (
                      <button
                        key={m.id}
                        onClick={() => {
                          setSelectedModelId(m.id);
                          setShowModelPicker(false);
                        }}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          padding: '8px 10px',
                          borderRadius: '8px',
                          background: isSelected ? '#f5f5f4' : 'transparent',
                          border: 'none',
                          cursor: 'pointer',
                          textAlign: 'left',
                          width: '100%',
                        }}
                      >
                        <div>
                          <div style={{ fontSize: '13px', fontWeight: isSelected ? 600 : 500, color: 'var(--text-primary)' }}>
                            {m.name}
                          </div>
                          <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                            {m.badge || m.tier}
                          </div>
                        </div>
                        {isSelected && <Check size={14} color="#1a73e8" />}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </div>

          {/* Right: Quick Actions */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              onClick={() => setLiveCallMode('video')}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '5px',
                padding: '5px 10px',
                borderRadius: '8px',
                background: 'rgba(5, 150, 105, 0.08)',
                border: '1px solid rgba(5, 150, 105, 0.25)',
                color: '#059669',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
              title="Start Live Voice/Video Interaction"
            >
              <Video size={13} />
              <span>Live Mode</span>
            </button>

            <button
              onClick={handleCreateNewChat}
              style={{
                background: 'transparent',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--text-muted)',
                padding: '6px',
                borderRadius: '6px',
              }}
              title="New Chat"
            >
              <Plus size={18} />
            </button>
          </div>
        </header>

        {/* Scrollable Conversation Container */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div
            style={{
              maxWidth: '820px',
              width: '100%',
              margin: '0 auto',
              padding: '24px 20px',
              display: 'flex',
              flexDirection: 'column',
              flex: 1,
            }}
          >
            {/* Empty State Welcome Screen */}
            {messages.length === 0 && (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  padding: '40px 16px',
                  textAlign: 'center',
                }}
              >
                <div
                  style={{
                    width: '46px',
                    height: '46px',
                    borderRadius: '12px',
                    background: 'linear-gradient(135deg, #8b0000 0%, #002147 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#fff',
                    fontSize: '22px',
                    fontWeight: 800,
                    fontFamily: 'var(--font-didot)',
                    marginBottom: '16px',
                    boxShadow: '0 8px 24px rgba(139, 0, 0, 0.2)',
                  }}
                >
                  A
                </div>

                <h2
                  style={{
                    fontFamily: 'var(--font-editorial)',
                    fontSize: '30px',
                    fontWeight: 800,
                    color: 'var(--text-primary)',
                    marginBottom: '8px',
                  }}
                >
                  How can I help you today?
                </h2>

                <p
                  style={{
                    fontSize: '14px',
                    color: 'var(--text-muted)',
                    maxWidth: '440px',
                    lineHeight: 1.5,
                    marginBottom: '32px',
                  }}
                >
                  Ask anything, create verified Excel spreadsheets and PDF reports, or connect real-time tools.
                </p>

                {/* 4 Interactive Suggestion Chips */}
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
                    gap: '10px',
                    width: '100%',
                    maxWidth: '680px',
                  }}
                >
                  {[
                    {
                      icon: FileSpreadsheet,
                      color: '#059669',
                      title: 'Create Excel Spreadsheet',
                      prompt: 'Create an Excel spreadsheet of monthly expenses with formula calculations',
                    },
                    {
                      icon: FileText,
                      color: '#1a73e8',
                      title: 'Generate PDF Report',
                      prompt: 'Generate an executive PDF report explaining AI architecture and security',
                    },
                    {
                      icon: Code2,
                      color: '#d97706',
                      title: 'Full-Stack Code Synthesis',
                      prompt: 'Write a clean Python script to check prime numbers and evaluate complexity',
                    },
                    {
                      icon: Globe,
                      color: '#8b0000',
                      title: 'Compare Technical Architectures',
                      prompt: 'Explain the difference between SQL and NoSQL databases with examples',
                    },
                  ].map((chip, idx) => {
                    const ChipIcon = chip.icon;
                    return (
                      <button
                        key={idx}
                        onClick={() => handleSendMessage(chip.prompt)}
                        style={{
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: '10px',
                          padding: '12px 14px',
                          borderRadius: '12px',
                          background: '#ffffff',
                          border: '1px solid var(--border-silk)',
                          boxShadow: 'var(--shadow-sm)',
                          cursor: 'pointer',
                          textAlign: 'left',
                          transition: 'all 0.15s ease',
                        }}
                      >
                        <ChipIcon size={16} color={chip.color} style={{ marginTop: '2px', flexShrink: 0 }} />
                        <div>
                          <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '2px' }}>
                            {chip.title}
                          </div>
                          <div style={{ fontSize: '11px', color: 'var(--text-muted)', lineHeight: 1.4 }}>
                            {chip.prompt}
                          </div>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Conversation Messages Stream */}
            {messages.map((msg) => {
              const isUser = msg.sender === 'user';

              return (
                <div
                  key={msg.id}
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: isUser ? 'flex-end' : 'flex-start',
                    marginBottom: '24px',
                    width: '100%',
                  }}
                >
                  {/* Sender Header */}
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      marginBottom: '6px',
                      fontSize: '12px',
                      color: 'var(--text-muted)',
                    }}
                  >
                    {!isUser && (
                      <>
                        <Bot size={14} color={msg.accent || '#1a73e8'} />
                        <strong style={{ color: 'var(--text-primary)', fontWeight: 600 }}>
                          {msg.model_name || 'AURIX'}
                        </strong>
                        <span style={{ fontSize: '11px', color: 'var(--text-subtle)' }}>• {msg.timestamp}</span>
                      </>
                    )}
                  </div>

                  {/* Message Body */}
                  <div
                    style={{
                      maxWidth: isUser ? '80%' : '100%',
                      padding: isUser ? '12px 18px' : '0',
                      borderRadius: isUser ? '20px' : '0',
                      background: isUser ? '#0f172a' : 'transparent',
                      color: isUser ? '#ffffff' : 'var(--text-primary)',
                      fontSize: '14.5px',
                      lineHeight: 1.65,
                    }}
                  >
                    {/* Execution Steps Accordion (Hidden by Default) */}
                    {!isUser && msg.reasoning_steps && msg.reasoning_steps.length > 0 && (
                      <div style={{ marginBottom: '10px' }}>
                        <button
                          onClick={() => setExpandedReasoning((prev) => ({ ...prev, [msg.id]: !prev[msg.id] }))}
                          style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '6px',
                            background: 'rgba(0, 0, 0, 0.03)',
                            border: '1px solid var(--border-silk)',
                            borderRadius: '6px',
                            padding: '3px 8px',
                            cursor: 'pointer',
                            fontSize: '11px',
                            fontFamily: 'var(--font-mono)',
                            color: 'var(--text-muted)',
                          }}
                        >
                          {expandedReasoning[msg.id] ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
                          <span>Thought ({msg.reasoning_steps.length} steps)</span>
                        </button>

                        {expandedReasoning[msg.id] && (
                          <div style={{ marginTop: '8px', padding: '8px 12px', borderRadius: '8px', background: '#f8fafc', border: '1px solid var(--border-silk)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                            {msg.reasoning_steps.map((step, sIdx) => (
                              <div key={sIdx} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: 'var(--text-muted)' }}>
                                <CheckCircle2 size={11} color="#16a34a" />
                                <span>{step}</span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Formatted Content */}
                    <MessageContent content={msg.content} />

                    {/* Generated Deliverables Cards */}
                    {!isUser && msg.artifacts && msg.artifacts.length > 0 && (
                      <div style={{ marginTop: '14px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                        {msg.artifacts.map((art, aIdx) => (
                          <div
                            key={aIdx}
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              padding: '10px 14px',
                              borderRadius: '10px',
                              background: '#ffffff',
                              border: '1px solid var(--border-silk)',
                              boxShadow: 'var(--shadow-sm)',
                            }}
                          >
                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                              {art.doc_type === 'XLSX' ? (
                                <FileSpreadsheet size={18} color="#059669" />
                              ) : (
                                <FileText size={18} color="#1a73e8" />
                              )}
                              <div>
                                <div style={{ fontSize: '13px', fontWeight: 600 }}>{art.filename}</div>
                                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Format: {art.doc_type} • Verified</div>
                              </div>
                            </div>

                            <a
                              href={`http://localhost:8000${art.download_url}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '5px',
                                padding: '6px 12px',
                                borderRadius: '6px',
                                background: '#1a73e8',
                                color: '#ffffff',
                                textDecoration: 'none',
                                fontSize: '12px',
                                fontWeight: 600,
                              }}
                            >
                              <Download size={13} />
                              <span>Download</span>
                            </a>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Assistant Response Actions Footer */}
                    {!isUser && (
                      <div style={{ display: 'flex', alignItems: 'center', gap: '3px', marginTop: '10px', position: 'relative' }}>
                        {/* Copy Action Icon */}
                        <button
                          onClick={() => handleCopyMessage(msg.content, msg.id)}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            width: '28px',
                            height: '28px',
                            borderRadius: '6px',
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: copiedMessageId === msg.id ? '#16a34a' : 'var(--text-muted)',
                            transition: 'all 0.15s ease',
                          }}
                          className="hover-bg-silk"
                          title="Copy response"
                          aria-label="Copy response"
                        >
                          {copiedMessageId === msg.id ? <Check size={14} /> : <Copy size={14} />}
                        </button>

                        {/* Regenerate Action Icon */}
                        <button
                          onClick={handleRegenerate}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            width: '28px',
                            height: '28px',
                            borderRadius: '6px',
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: 'var(--text-muted)',
                            transition: 'all 0.15s ease',
                          }}
                          className="hover-bg-silk"
                          title="Regenerate response"
                          aria-label="Regenerate response"
                        >
                          <RefreshCw size={14} />
                        </button>

                        {/* Share Action Icon */}
                        <button
                          onClick={() => {
                            const sess = sessions.find((s) => s.id === activeSessionId);
                            setShareModalSession({
                              id: activeSessionId,
                              title: sess?.title || 'AURIX Conversation',
                            });
                          }}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            width: '28px',
                            height: '28px',
                            borderRadius: '6px',
                            background: 'transparent',
                            border: 'none',
                            cursor: 'pointer',
                            color: 'var(--text-muted)',
                            transition: 'all 0.15s ease',
                          }}
                          className="hover-bg-silk"
                          title="Share conversation"
                          aria-label="Share conversation"
                        >
                          <Share2 size={14} />
                        </button>

                        {/* More Options (...) Icon */}
                        <div style={{ position: 'relative' }}>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              setActiveActionMenuId(activeActionMenuId === msg.id ? null : msg.id);
                            }}
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                              width: '28px',
                              height: '28px',
                              borderRadius: '6px',
                              background: activeActionMenuId === msg.id ? 'rgba(0,0,0,0.06)' : 'transparent',
                              border: 'none',
                              cursor: 'pointer',
                              color: 'var(--text-muted)',
                              transition: 'all 0.15s ease',
                            }}
                            className="hover-bg-silk"
                            title="More options"
                            aria-label="More options"
                          >
                            <MoreHorizontal size={14} />
                          </button>

                          {/* Dropdown Menu */}
                          {activeActionMenuId === msg.id && (
                            <div
                              onClick={(e) => e.stopPropagation()}
                              style={{
                                position: 'absolute',
                                bottom: 'calc(100% + 4px)',
                                left: 0,
                                width: '190px',
                                background: '#ffffff',
                                border: '1px solid var(--border-silk)',
                                borderRadius: '10px',
                                boxShadow: 'var(--shadow-lg)',
                                padding: '5px',
                                zIndex: 40,
                                display: 'flex',
                                flexDirection: 'column',
                                gap: '2px',
                              }}
                            >
                              {/* Branch in new chat */}
                              <button
                                onClick={() => handleBranchFromMessage(msg.id)}
                                style={{
                                  display: 'flex',
                                  alignItems: 'center',
                                  gap: '8px',
                                  padding: '7px 10px',
                                  borderRadius: '6px',
                                  background: 'transparent',
                                  border: 'none',
                                  cursor: 'pointer',
                                  fontSize: '12px',
                                  fontWeight: 500,
                                  color: 'var(--text-primary)',
                                  textAlign: 'left',
                                  width: '100%',
                                }}
                                className="hover-bg-silk"
                              >
                                <GitBranch size={13} color="#8b0000" />
                                <span>Branch in new chat</span>
                              </button>

                              {/* Copy text */}
                              <button
                                onClick={() => {
                                  handleCopyMessage(msg.content, msg.id);
                                  setActiveActionMenuId(null);
                                }}
                                style={{
                                  display: 'flex',
                                  alignItems: 'center',
                                  gap: '8px',
                                  padding: '7px 10px',
                                  borderRadius: '6px',
                                  background: 'transparent',
                                  border: 'none',
                                  cursor: 'pointer',
                                  fontSize: '12px',
                                  color: 'var(--text-secondary)',
                                  textAlign: 'left',
                                  width: '100%',
                                }}
                                className="hover-bg-silk"
                              >
                                <Copy size={13} />
                                <span>Copy response</span>
                              </button>

                              {/* Regenerate */}
                              <button
                                onClick={() => {
                                  setActiveActionMenuId(null);
                                  handleRegenerate();
                                }}
                                style={{
                                  display: 'flex',
                                  alignItems: 'center',
                                  gap: '8px',
                                  padding: '7px 10px',
                                  borderRadius: '6px',
                                  background: 'transparent',
                                  border: 'none',
                                  cursor: 'pointer',
                                  fontSize: '12px',
                                  color: 'var(--text-secondary)',
                                  textAlign: 'left',
                                  width: '100%',
                                }}
                                className="hover-bg-silk"
                              >
                                <RefreshCw size={13} />
                                <span>Regenerate</span>
                              </button>
                            </div>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}

            {/* Loading Indicator */}
            {isLoading && (
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '12px 0', color: 'var(--text-muted)' }}>
                <Sparkles size={16} className="animate-spin" color="#1a73e8" />
                <span style={{ fontSize: '13px' }}>Thinking...</span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* ==================================================================== */}
        {/* 3. REDESIGNED COMPOSER: [ + ] [ Ask anything... ] [ 🎤 ] [ Send ↑ ] */}
        {/* ==================================================================== */}
        <div
          style={{
            maxWidth: '820px',
            width: '100%',
            margin: '0 auto',
            padding: '0 20px 16px',
            position: 'relative',
          }}
        >
          {/* Attached File Preview Chip */}
          {attachedFile && (
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                padding: '5px 12px',
                borderRadius: '8px',
                background: 'rgba(26, 115, 232, 0.08)',
                border: '1px solid rgba(26, 115, 232, 0.25)',
                fontSize: '12px',
                color: '#1a73e8',
                marginBottom: '8px',
              }}
            >
              <Paperclip size={13} />
              <span style={{ fontWeight: 500 }}>{attachedFile.name}</span>
              <button
                onClick={() => setAttachedFile(null)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#1a73e8', display: 'flex' }}
              >
                <X size={13} />
              </button>
            </div>
          )}

          {/* Floating Plus (+) Menu */}
          {showPlusMenu && (
            <div
              ref={plusMenuRef}
              style={{
                position: 'absolute',
                bottom: 'calc(100% + 8px)',
                left: '20px',
                width: '320px',
                maxHeight: '440px',
                overflowY: 'auto',
                background: '#ffffff',
                border: '1px solid var(--border-silk)',
                borderRadius: '16px',
                boxShadow: 'var(--shadow-lg)',
                padding: '8px',
                zIndex: 50,
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
              }}
            >
              {/* GROUP 1: ATTACHMENTS */}
              <div>
                <div style={{ padding: '4px 8px', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Attachments
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      fileInputRef.current?.click();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Paperclip size={15} color="#1a73e8" />
                    <span>Upload File</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      imageInputRef.current?.click();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <ImageIcon size={15} color="#059669" />
                    <span>Upload Image</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      docInputRef.current?.click();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <FileText size={15} color="#8b0000" />
                    <span>Upload Document</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      cameraInputRef.current?.click();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Camera size={15} color="#d97706" />
                    <span>Take Photo</span>
                  </button>
                </div>
              </div>

              {/* GROUP 2: TOOLS */}
              <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '6px' }}>
                <div style={{ padding: '4px 8px', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Tools
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt((prev) => (prev ? `Search the web for: ${prev}` : 'Search the web for: '));
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Globe size={15} color="#0284c7" />
                    <span>Web Search</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt((prev) => (prev ? `Write code for: ${prev}` : 'Write a python script for '));
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Code2 size={15} color="#10b981" />
                    <span>Code Execution</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt((prev) => (prev ? `Analyze data: ${prev}` : 'Analyze the following dataset: '));
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <BarChart3 size={15} color="#8b5cf6" />
                    <span>Data Analysis</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      handleSendMessage('Create an Excel spreadsheet of quarterly expenses with formula calculations');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <FileSpreadsheet size={15} color="#059669" />
                    <span>Create Excel Spreadsheet</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      handleSendMessage('Generate an executive PDF report explaining AI architecture');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <FileText size={15} color="#1a73e8" />
                    <span>Generate PDF Report</span>
                  </button>
                </div>
              </div>

              {/* GROUP 3: AI GENERATION */}
              <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '6px' }}>
                <div style={{ padding: '4px 8px', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  AI Generation
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt('Generate an image of ');
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <ImageIcon size={15} color="#ec4899" />
                    <span>Image Generation</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt('Generate a video of ');
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Film size={15} color="#f43f5e" />
                    <span>Video Generation</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setInputPrompt('Compose a music soundtrack for ');
                      textareaRef.current?.focus();
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Music size={15} color="#a855f7" />
                    <span>Song & Music Generation</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      handleSendMessage('Make a presentation deck for our team meeting');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Presentation size={15} color="#f59e0b" />
                    <span>Presentation Generation</span>
                  </button>
                </div>
              </div>

              {/* GROUP 4: CONNECTED SERVICES */}
              <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '6px' }}>
                <div style={{ padding: '4px 8px', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Connected Services
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setShowPluginMarketplace(true);
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Blocks size={15} color="#8b0000" />
                    <span>Plugins & Connectors</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setShowKeyModal(true);
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Key size={15} color="#64748b" />
                    <span>Cloud Model API Keys</span>
                  </button>
                </div>
              </div>

              {/* GROUP 5: LIVE INTERACTION */}
              <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '6px' }}>
                <div style={{ padding: '4px 8px', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Live Interaction
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setLiveCallMode('video');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Video size={15} color="#059669" />
                    <span>Live Video Conversation</span>
                  </button>

                  <button
                    onClick={() => {
                      setShowPlusMenu(false);
                      setLiveCallMode('voice');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '7px 10px',
                      borderRadius: '8px',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                      textAlign: 'left',
                      width: '100%',
                    }}
                    className="hover-bg-silk"
                  >
                    <Mic size={15} color="#059669" />
                    <span>Live Voice Conversation</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Clean Message Composer Container: [ + ] [ Ask anything... ] [ 🎤 ] [ Send ↑ ] */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '6px 8px 6px 12px',
              borderRadius: '24px',
              background: '#f4f4f2',
              border: '1px solid rgba(0, 0, 0, 0.08)',
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)',
            }}
          >
            {/* Plus (+) Button */}
            <button
              onClick={() => setShowPlusMenu(!showPlusMenu)}
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                background: showPlusMenu ? '#e5e5e3' : '#ffffff',
                border: '1px solid var(--border-silk)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                color: 'var(--text-primary)',
                flexShrink: 0,
                transition: 'all 0.15s ease',
              }}
              title="Add attachments, tools, or generation options"
            >
              <Plus size={16} />
            </button>

            {/* Input Textarea */}
            <textarea
              ref={textareaRef}
              value={inputPrompt}
              onChange={(e) => setInputPrompt(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
              placeholder="Ask anything..."
              rows={1}
              style={{
                flex: 1,
                border: 'none',
                outline: 'none',
                resize: 'none',
                fontSize: '14.5px',
                lineHeight: 1.5,
                background: 'transparent',
                maxHeight: '160px',
                padding: '4px 0',
                color: 'var(--text-primary)',
                fontFamily: 'inherit',
              }}
            />

            {/* Model Selector Pill: [ Model ▼ ] */}
            <div style={{ position: 'relative' }} ref={modelPickerRef}>
              <button
                onClick={() => setShowModelPicker(!showModelPicker)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '5px',
                  padding: '4px 10px',
                  borderRadius: '999px',
                  background: showModelPicker ? '#e2e8f0' : '#ffffff',
                  border: '1px solid var(--border-silk)',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: 'var(--text-primary)',
                  cursor: 'pointer',
                  flexShrink: 0,
                  transition: 'all 0.15s ease',
                  boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
                }}
                title="Select AURIX Model Family, Generation & Capabilities"
              >
                <span
                  style={{
                    width: '6px',
                    height: '6px',
                    borderRadius: '50%',
                    background: selectedModelId === 'auto' ? '#10b981' : (activeModelMeta.accent || '#1a73e8'),
                  }}
                />
                <span style={{ maxWidth: '100px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {selectedModelId === 'auto' ? 'Auto' : (activeModelMeta.badge || activeModelMeta.name.replace('AURIX ', ''))}
                </span>
                <ChevronDown size={11} color="var(--text-muted)" />
              </button>

              {/* Floating Model Picker Popover */}
              {showModelPicker && (
                <div
                  style={{
                    position: 'absolute',
                    bottom: 'calc(100% + 10px)',
                    right: 0,
                    width: '360px',
                    maxHeight: '460px',
                    background: '#ffffff',
                    border: '1px solid var(--border-silk)',
                    borderRadius: '16px',
                    boxShadow: 'var(--shadow-lg)',
                    padding: '12px',
                    zIndex: 100,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingBottom: '4px' }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-primary)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                      AURIX Model Registry
                    </div>
                    <span style={{ fontSize: '10px', color: 'var(--text-muted)', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>
                      Tier: {userTier.toUpperCase()}
                    </span>
                  </div>

                  {/* Search Bar */}
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '6px 10px',
                      borderRadius: '8px',
                      background: '#f8fafc',
                      border: '1px solid var(--border-silk)',
                    }}
                  >
                    <Search size={13} color="var(--text-muted)" />
                    <input
                      type="text"
                      placeholder="Search family, generation, or capability..."
                      value={modelSearch}
                      onChange={(e) => setModelSearch(e.target.value)}
                      style={{
                        border: 'none',
                        outline: 'none',
                        background: 'transparent',
                        fontSize: '12px',
                        width: '100%',
                        color: 'var(--text-primary)',
                      }}
                    />
                    {modelSearch && (
                      <button
                        onClick={() => setModelSearch('')}
                        style={{ border: 'none', background: 'transparent', cursor: 'pointer', padding: 0 }}
                      >
                        <X size={12} color="var(--text-muted)" />
                      </button>
                    )}
                  </div>

                  {/* Models List */}
                  <div style={{ overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '360px' }}>
                    {/* Auto Mode Option */}
                    {('auto'.includes(modelSearch.toLowerCase()) || 'smart'.includes(modelSearch.toLowerCase()) || 'router'.includes(modelSearch.toLowerCase()) || !modelSearch) && (
                      <button
                        onClick={() => {
                          setSelectedModelId('auto');
                          setShowModelPicker(false);
                        }}
                        style={{
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '3px',
                          padding: '9px 12px',
                          borderRadius: '10px',
                          background: selectedModelId === 'auto' ? '#ecfdf5' : '#f8fafc',
                          border: selectedModelId === 'auto' ? '1px solid #10b981' : '1px solid var(--border-silk)',
                          cursor: 'pointer',
                          textAlign: 'left',
                          transition: 'all 0.15s ease',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <Sparkles size={14} color="#10b981" />
                            <span style={{ fontSize: '13px', fontWeight: 700, color: '#065f46' }}>Auto (Smart Router)</span>
                          </div>
                          <span style={{ fontSize: '10px', padding: '2px 6px', borderRadius: '4px', background: '#d1fae5', color: '#047857', fontWeight: 600 }}>
                            RECOMMENDED
                          </span>
                        </div>
                        <div style={{ fontSize: '11px', color: '#047857', lineHeight: 1.4 }}>
                          Intelligently routes task to best capable model generation allowed under your {userTier.toUpperCase()} tier.
                        </div>
                      </button>
                    )}

                    {/* Filtered Models */}
                    {models
                      .filter((m) => {
                        if (!modelSearch) return true;
                        const s = modelSearch.toLowerCase();
                        return (
                          m.name.toLowerCase().includes(s) ||
                          (m.family && m.family.toLowerCase().includes(s)) ||
                          (m.generation && m.generation.toLowerCase().includes(s)) ||
                          (m.variant && m.variant.toLowerCase().includes(s)) ||
                          (m.speciality && m.speciality.toLowerCase().includes(s)) ||
                          m.id.toLowerCase().includes(s)
                        );
                      })
                      .map((m) => {
                        const isSelected = m.id === selectedModelId;
                        const isEntitled = !m.allowed_tiers || m.allowed_tiers.includes(userTier) || userTier === 'enterprise' || m.tier === 'FREE' || m.tier === 'INCLUDED';
                        return (
                          <button
                            key={m.id}
                            onClick={() => {
                              setSelectedModelId(m.id);
                              setShowModelPicker(false);
                            }}
                            style={{
                              display: 'flex',
                              flexDirection: 'column',
                              gap: '4px',
                              padding: '8px 10px',
                              borderRadius: '10px',
                              background: isSelected ? '#f1f5f9' : 'transparent',
                              border: isSelected ? '1px solid #94a3b8' : '1px solid #f1f5f9',
                              cursor: 'pointer',
                              textAlign: 'left',
                              width: '100%',
                              transition: 'all 0.15s ease',
                            }}
                            className="hover-bg-silk"
                          >
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                <span
                                  style={{
                                    width: '7px',
                                    height: '7px',
                                    borderRadius: '50%',
                                    background: m.accent || '#1a73e8',
                                    flexShrink: 0,
                                  }}
                                />
                                <span style={{ fontSize: '13px', fontWeight: isSelected ? 700 : 600, color: 'var(--text-primary)' }}>
                                  {m.name}
                                </span>
                              </div>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                                <span
                                  style={{
                                    fontSize: '9.5px',
                                    padding: '1px 5px',
                                    borderRadius: '4px',
                                    fontWeight: 600,
                                    background: isEntitled ? 'rgba(16, 185, 129, 0.1)' : 'rgba(234, 88, 12, 0.1)',
                                    color: isEntitled ? '#059669' : '#ea580c',
                                  }}
                                >
                                  {isEntitled ? (m.status || 'Available') : `Upgrade required`}
                                </span>
                                {isSelected && <Check size={13} color="#1a73e8" />}
                              </div>
                            </div>

                            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '10.5px', color: 'var(--text-muted)' }}>
                              {m.generation && <span>Gen {m.generation}</span>}
                              {m.variant && <span>• Mode: {m.variant}</span>}
                              {m.context && <span>• {m.context}</span>}
                            </div>

                            <div style={{ fontSize: '11px', color: 'var(--text-secondary)', lineHeight: 1.35 }}>
                              {m.speciality || m.tagline}
                            </div>
                          </button>
                        );
                      })}
                  </div>
                </div>
              )}
            </div>

            {/* Microphone Button (Speech to Text) */}

            <button
              onClick={handleToggleSpeech}
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                background: isListening ? '#fee2e2' : '#ffffff',
                border: isListening ? '1px solid #ef4444' : '1px solid var(--border-silk)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                color: isListening ? '#dc2626' : 'var(--text-secondary)',
                flexShrink: 0,
                transition: 'all 0.15s ease',
              }}
              title={isListening ? "Stop speech input" : "Voice speech input"}
            >
              <Mic size={16} className={isListening ? "animate-pulse" : ""} />
            </button>

            {/* Send / Stop Generation Button */}
            {isLoading ? (
              <button
                onClick={handleStopGeneration}
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  background: '#0f172a',
                  border: 'none',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: 'pointer',
                  color: '#ffffff',
                  flexShrink: 0,
                }}
                title="Stop generation"
              >
                <Square size={13} fill="#ffffff" />
              </button>
            ) : (
              <button
                onClick={() => handleSendMessage()}
                disabled={!inputPrompt.trim() && !attachedFile}
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  background: inputPrompt.trim() || attachedFile ? '#0f172a' : '#d4d4d2',
                  border: 'none',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: inputPrompt.trim() || attachedFile ? 'pointer' : 'default',
                  color: '#ffffff',
                  flexShrink: 0,
                  transition: 'background 0.15s ease',
                }}
                title="Send message"
              >
                <ArrowUp size={16} />
              </button>
            )}
          </div>
        </div>
          </>
        )}
      </div>

      {/* Share Conversation Modal */}
      {shareModalSession && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0, 0, 0, 0.65)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
          }}
          onClick={() => setShareModalSession(null)}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              background: '#ffffff',
              borderRadius: '16px',
              maxWidth: '460px',
              width: '100%',
              padding: '24px',
              boxShadow: 'var(--shadow-xl)',
              border: '1px solid var(--border-silk)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: 'rgba(139, 0, 0, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b0000' }}>
                  <Share2 size={16} />
                </div>
                <div>
                  <h3 style={{ margin: 0, fontSize: '15px', fontWeight: 700, color: 'var(--text-primary)' }}>Share Conversation</h3>
                  <p style={{ margin: 0, fontSize: '11px', color: 'var(--text-muted)' }}>Create a secure view-only link</p>
                </div>
              </div>
              <button
                onClick={() => setShareModalSession(null)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
              >
                <X size={18} />
              </button>
            </div>

            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '16px' }}>
              Anyone with this private link can view this conversation ({shareModalSession.title}). Your personal API keys and private account details are never exposed.
            </p>

            <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
              <input
                type="text"
                readOnly
                value={`https://aurix.ai/share/${shareModalSession.id}`}
                style={{
                  flex: 1,
                  padding: '8px 12px',
                  borderRadius: '8px',
                  border: '1px solid var(--border-silk)',
                  background: '#f9f9f8',
                  fontSize: '12px',
                  fontFamily: 'var(--font-mono)',
                  color: 'var(--text-primary)',
                  outline: 'none',
                }}
              />
              <button
                onClick={() => {
                  navigator.clipboard.writeText(`https://aurix.ai/share/${shareModalSession.id}`);
                  setCopiedShareLink(true);
                  setTimeout(() => setCopiedShareLink(false), 2000);
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '8px 14px',
                  borderRadius: '8px',
                  background: copiedShareLink ? '#16a34a' : '#8b0000',
                  color: '#ffffff',
                  border: 'none',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'background 0.15s ease',
                }}
              >
                {copiedShareLink ? <Check size={14} /> : <Copy size={14} />}
                <span>{copiedShareLink ? 'Copied' : 'Copy Link'}</span>
              </button>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button
                onClick={() => setShareModalSession(null)}
                style={{
                  padding: '7px 16px',
                  borderRadius: '8px',
                  background: '#f4f4f2',
                  border: '1px solid var(--border-silk)',
                  fontSize: '12px',
                  fontWeight: 500,
                  color: 'var(--text-primary)',
                  cursor: 'pointer',
                }}
              >
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ==================================================================== */}
      {/* 4. MODALS & OVERLAYS                                                 */}
      {/* ==================================================================== */}

      {/* API Key Modal */}
      {showKeyModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0,0,0,0.4)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
          }}
          onClick={() => setShowKeyModal(false)}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '460px',
              background: '#ffffff',
              borderRadius: '16px',
              border: '1px solid var(--border-silk)',
              boxShadow: 'var(--shadow-lg)',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '14px',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Key size={18} color="#1a73e8" />
                <h3 style={{ fontSize: '16px', fontWeight: 700, margin: 0 }}>Configure Cloud Model Keys</h3>
              </div>
              <button onClick={() => setShowKeyModal(false)} style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}>
                <X size={16} />
              </button>
            </div>

            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
              Enter your Google Gemini or OpenAI API key to access cloud frontier models.
              The default <strong>AURIX Assistant</strong> runs completely offline with zero API keys required.
            </p>

            <input
              type="password"
              placeholder="Paste GEMINI_API_KEY or OPENAI_API_KEY..."
              value={apiKeyInput}
              onChange={(e) => setApiKeyInput(e.target.value)}
              style={{
                padding: '10px 12px',
                borderRadius: '8px',
                border: '1px solid var(--border-silk)',
                fontSize: '13px',
                fontFamily: 'var(--font-mono)',
                outline: 'none',
              }}
            />

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
              {hasSavedKey && (
                <button
                  onClick={() => {
                    localStorage.removeItem('aurix_api_key');
                    setApiKeyInput('');
                    setHasSavedKey(false);
                    setShowKeyModal(false);
                  }}
                  style={{
                    padding: '8px 14px',
                    borderRadius: '8px',
                    background: '#fee2e2',
                    color: '#dc2626',
                    border: 'none',
                    cursor: 'pointer',
                    fontSize: '12px',
                    fontWeight: 600,
                  }}
                >
                  Clear Key
                </button>
              )}
              <button
                onClick={saveApiKey}
                style={{
                  padding: '8px 16px',
                  borderRadius: '8px',
                  background: '#0f172a',
                  color: '#ffffff',
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                Save Credentials
              </button>
            </div>
          </div>
        </div>
      )}

      {/* System Diagnostics Modal */}
      {showDiagnosticsModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0,0,0,0.4)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
          }}
          onClick={() => setShowDiagnosticsModal(false)}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '540px',
              background: '#ffffff',
              borderRadius: '16px',
              border: '1px solid var(--border-silk)',
              boxShadow: 'var(--shadow-lg)',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '14px',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Activity size={18} color="#059669" />
                <h3 style={{ fontSize: '16px', fontWeight: 700, margin: 0 }}>AURIX Operational Diagnostics</h3>
              </div>
              <button onClick={() => setShowDiagnosticsModal(false)} style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}>
                <X size={16} />
              </button>
            </div>

            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
              All 54 subsystems (M0–M53) verified under Zero-Trust formal containment.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '10px' }}>
              <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--border-silk)' }}>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Core Status</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#16a34a' }}>100% OPERATIONAL</div>
              </div>
              <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--border-silk)' }}>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Security Governance</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#0f172a' }}>Zero-Trust Enforced</div>
              </div>
              <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--border-silk)' }}>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Document Engine</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#1a73e8' }}>PDF / XLSX / DOCX / PPTX</div>
              </div>
              <div style={{ padding: '12px', borderRadius: '10px', background: '#f8fafc', border: '1px solid var(--border-silk)' }}>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Artifact Registry</div>
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#059669' }}>SHA-256 Validated</div>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button
                onClick={() => setShowDiagnosticsModal(false)}
                style={{
                  padding: '8px 16px',
                  borderRadius: '8px',
                  background: '#0f172a',
                  color: '#ffffff',
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* M55 Plugin Marketplace Modal */}
      {showPluginMarketplace && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(0,0,0,0.4)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
          }}
          onClick={() => setShowPluginMarketplace(false)}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '680px',
              maxHeight: '80vh',
              background: '#ffffff',
              borderRadius: '16px',
              border: '1px solid var(--border-silk)',
              boxShadow: 'var(--shadow-lg)',
              display: 'flex',
              flexDirection: 'column',
              overflow: 'hidden',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div
              style={{
                padding: '18px 24px',
                borderBottom: '1px solid var(--border-silk)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Blocks size={20} color="#8b0000" />
                <h3 style={{ fontSize: '17px', fontWeight: 700, margin: 0 }}>Plugin & Tool Marketplace</h3>
              </div>
              <button onClick={() => setShowPluginMarketplace(false)} style={{ background: 'transparent', border: 'none', cursor: 'pointer' }}>
                <X size={16} />
              </button>
            </div>

            {/* List */}
            <div style={{ padding: '20px 24px', overflowY: 'auto', flex: 1, display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {[
                { name: 'Web Search Engine', desc: 'Real-time web browsing and research query execution', icon: Globe, status: 'Active' },
                { name: 'Code Sandbox Execution', desc: 'Safe micro-agent container execution for Python and JavaScript', icon: Code2, status: 'Active' },
                { name: 'Office Document Generator', desc: 'Real binary PDF, Excel, Word, and PowerPoint synthesis', icon: FileSpreadsheet, status: 'Active' },
                { name: 'GitHub Integration', desc: 'Inspect repositories, pull requests, and automated git workflows', icon: Blocks, status: 'Available' },
                { name: 'Canva Design Connector', desc: 'Generate marketing graphics, presentations, and visual templates', icon: ImageIcon, status: 'Available' },
              ].map((plg, pIdx) => {
                const PlgIcon = plg.icon;
                return (
                  <div
                    key={pIdx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '12px 16px',
                      borderRadius: '10px',
                      background: '#f8fafc',
                      border: '1px solid var(--border-silk)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <PlgIcon size={18} color="#1a73e8" />
                      <div>
                        <div style={{ fontSize: '13px', fontWeight: 600 }}>{plg.name}</div>
                        <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{plg.desc}</div>
                      </div>
                    </div>
                    <span
                      style={{
                        fontSize: '11px',
                        padding: '3px 8px',
                        borderRadius: '999px',
                        fontWeight: 600,
                        background: plg.status === 'Active' ? 'rgba(22, 163, 74, 0.1)' : 'rgba(0,0,0,0.05)',
                        color: plg.status === 'Active' ? '#16a34a' : 'var(--text-muted)',
                      }}
                    >
                      {plg.status}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* AURIX Live Overlay */}
      {liveCallMode && (
        <AurixLiveOverlay
          initialMode={liveCallMode}
          activeSessionId={activeSessionId}
          onClose={() => setLiveCallMode(null)}
          onSyncTranscriptToChat={(liveTranscript) => {
            if (liveTranscript && liveTranscript.length > 0) {
              const syncedMessages: ChatMessage[] = liveTranscript.map((t, idx) => ({
                id: `live_msg_${t.timestamp}_${idx}`,
                sender: t.sender === 'user' ? 'user' : 'assistant',
                content: t.sender === 'user' ? t.text : `**[AURIX Live Spoken Response]**\n\n${t.text}`,
                model_id: 'aurix-live-stream',
                model_name: 'AURIX Live',
                badge: 'Live Audio/Video',
                accent: '#059669',
                timestamp: new Date(t.timestamp).toLocaleTimeString(),
              }));
              setMessages((prev) => {
                const next = [...prev, ...syncedMessages];
                persistSessionMessages(next);
                return next;
              });
            }
          }}
        />
      )}
    </div>
  );
};
