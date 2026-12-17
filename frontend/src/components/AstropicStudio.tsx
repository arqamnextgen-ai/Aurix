import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  Bot,
  Terminal,
  Play,
  Copy,
  Check,
  Plus,
  Trash2,
  Save,
  Download,
  Share2,
  RefreshCw,
  Sliders,
  Layers,
  Code2,
  Database,
  CheckCircle2,
  AlertCircle,
  FileText,
  Upload,
  Cpu,
  Eye,
  Volume2,
  Video,
  Image as ImageIcon,
  Shield,
  Clock,
  Compass,
  ArrowRight,
  ExternalLink,
  ChevronRight,
  CheckSquare,
  GitBranch,
  Search,
  Filter,
  DollarSign,
  Maximize2,
  FolderPlus,
  Folder,
  X,
  PlayCircle,
  Info,
  Server,
  Settings as SettingsIcon,
  HelpCircle,
  BarChart3,
  Globe,
  Radio,
} from 'lucide-react';

interface AstropicStudioProps {
  onExitToPortal?: () => void;
  initialTab?: string;
}

export const AstropicStudio: React.FC<AstropicStudioProps> = ({
  onExitToPortal,
  initialTab = 'playground',
}) => {
  // Navigation & Project State
  const [activeTab, setActiveTab] = useState<string>(initialTab);
  const [projects, setProjects] = useState<any[]>([]);
  const [currentProject, setCurrentProject] = useState<any>(null);
  const [saveStatus, setSaveStatus] = useState<string>('All changes saved');
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [selectedEnv, setSelectedEnv] = useState<string>('Development');
  const [copiedId, setCopiedId] = useState<string | null>(null);

  // Model Registry State
  const [models, setModels] = useState<any[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('aurix-origin');
  const [modelFilter, setModelFilter] = useState<string>('all');

  // Playground State
  const [systemInstruction, setSystemInstruction] = useState<string>(
    'You are an editorial, type-safe AI systems architect for Astropic AI Studio.'
  );
  const [userPrompt, setUserPrompt] = useState<string>(
    'Explain the design patterns for building resilient, zero-retention AI agent systems with human-in-the-loop validation.'
  );
  const [temperature, setTemperature] = useState<number>(0.7);
  const [maxTokens, setMaxTokens] = useState<number>(2048);
  const [topP, setTopP] = useState<number>(0.95);
  const [structuredOutput, setStructuredOutput] = useState<boolean>(false);
  const [playgroundLoading, setPlaygroundLoading] = useState<boolean>(false);
  const [playgroundOutput, setPlaygroundOutput] = useState<string | null>(null);
  const [playgroundTokens, setPlaygroundTokens] = useState<any>(null);
  const [playgroundLatency, setPlaygroundLatency] = useState<number | null>(null);
  const [playgroundError, setPlaygroundError] = useState<string | null>(null);

  // Prompt Lab State
  const [promptLabTemplate, setPromptLabTemplate] = useState<string>(
    'Summarize {{topic}} for {{audience}} in {{format}} format.'
  );
  const [promptVariables, setPromptVariables] = useState<{ [key: string]: string }>({
    topic: 'Causal Reasoning & Symbolic AI',
    audience: 'Senior Enterprise Architects',
    format: 'Executive Bullet Points',
  });
  const [promptVersions, setPromptVersions] = useState<any[]>([
    {
      id: 'v1',
      version: 1,
      timestamp: 'Today, 11:20 PM',
      template: 'Explain {{topic}} to {{audience}}.',
      author: 'Lead Architect',
    },
    {
      id: 'v2',
      version: 2,
      timestamp: 'Today, 11:34 PM',
      template: 'Summarize {{topic}} for {{audience}} in {{format}} format.',
      author: 'Lead Architect',
    },
  ]);
  const [activeVersionId, setActiveVersionId] = useState<string>('v2');
  const [promptLabOutput, setPromptLabOutput] = useState<string | null>(null);
  const [promptLabLoading, setPromptLabLoading] = useState<boolean>(false);

  // Model Comparison State
  const [comparePrompt, setComparePrompt] = useState<string>(
    'Implement a thread-safe LRU cache in Python with TTL expiration.'
  );
  const [compareSelectedModels, setCompareSelectedModels] = useState<string[]>([
    'aurix-origin',
    'aurix-nova',
    'aurix-quanta',
    'aurix-apex',
  ]);
  const [compareResults, setCompareResults] = useState<any[]>([]);
  const [compareLoading, setCompareLoading] = useState<boolean>(false);

  // Chatbot Builder State
  const [botName, setBotName] = useState<string>('Astropic Support Guide');
  const [botInstructions, setBotInstructions] = useState<string>(
    'Assist users with Astropic AI Studio API keys, models, and project deployment.'
  );
  const [botWelcome, setBotWelcome] = useState<string>(
    'Hello! How can I accelerate your AI workflows today?'
  );
  const [botModel, setBotModel] = useState<string>('aurix-origin');
  const [botTools, setBotTools] = useState<string[]>(['calculator', 'knowledge_search']);
  const [botMessages, setBotMessages] = useState<any[]>([
    { role: 'assistant', content: 'Hello! How can I accelerate your AI workflows today?' },
  ]);
  const [botInput, setBotInput] = useState<string>('');
  const [botLoading, setBotLoading] = useState<boolean>(false);

  // Agent Builder DAG State
  const [workflowNodes, setWorkflowNodes] = useState<any[]>([
    { id: 'n1', type: 'input', title: 'User Input', config: {}, position: { x: 50, y: 150 } },
    { id: 'n2', type: 'model', title: 'Task Decomposer', config: { model_id: 'aurix-apex' }, position: { x: 260, y: 150 } },
    { id: 'n3', type: 'tool', title: 'Python Sandbox Tool', config: { tool_name: 'python_runner' }, position: { x: 490, y: 150 } },
    { id: 'n4', type: 'verification', title: 'Output Guard', config: { assertion: 'no_exceptions' }, position: { x: 720, y: 150 } },
    { id: 'n5', type: 'output', title: 'Deliverable', config: {}, position: { x: 930, y: 150 } },
  ]);
  const [workflowInput, setWorkflowInput] = useState<string>(
    'Analyze server telemetry and calculate peak concurrent user capacity.'
  );
  const [agentTrace, setAgentTrace] = useState<any[]>([]);
  const [agentRunning, setAgentRunning] = useState<boolean>(false);
  const [agentStatus, setAgentStatus] = useState<string>('IDLE');

  // Multimodal Studio State
  const [activeMediaModality, setActiveMediaModality] = useState<string>('image');
  const [mediaPrompt, setMediaPrompt] = useState<string>(
    'A high-tech research facility with optical quantum computers and warm ivory marble tables'
  );
  const [ttsText, setTtsText] = useState<string>(
    'Welcome to Astropic AI Studio. Frontier intelligence built for real applications.'
  );
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [multimodalResult, setMultimodalResult] = useState<any>(null);

  // App Builder State
  const [appPrompt, setAppPrompt] = useState<string>(
    'Create a student support chatbot with FAQ search and admin telemetry dashboard.'
  );
  const [appGenerating, setAppGenerating] = useState<boolean>(false);
  const [generatedApp, setGeneratedApp] = useState<any>(null);
  const [selectedAppFile, setSelectedAppFile] = useState<string>('index.html');

  // Dataset Lab State
  const [datasetRaw, setDatasetRaw] = useState<string>(
    '{"input": "What is reinforcement learning?", "category": "AI", "split": "train"}\n' +
    '{"input": "Explain backpropagation in deep neural nets", "category": "AI", "split": "train"}\n' +
    '{"input": "What is reinforcement learning?", "category": "AI", "split": "train"}\n' +
    '{"input": "Solve 2x + 5 = 15", "category": "Math", "split": "test"}\n' +
    '{"input": "Define topological sort", "category": "CS", "split": "train"}'
  );
  const [datasetAnalysis, setDatasetAnalysis] = useState<any>(null);
  const [datasetAnalyzing, setDatasetAnalyzing] = useState<boolean>(false);

  // Evaluation Lab State
  const [evalCases, setEvalCases] = useState<any[]>([
    { id: 'tc1', input: 'What is 15 * 8?', expected: '120', criteria: 'contains' },
    { id: 'tc2', input: 'Write Python print statement', expected: 'print(', criteria: 'contains' },
    { id: 'tc3', input: 'Name the flagship Aurix model', expected: 'aurix-apex', criteria: 'contains' },
  ]);
  const [evalRunning, setEvalRunning] = useState<boolean>(false);
  const [evalResults, setEvalResults] = useState<any>(null);

  // API Explorer State
  const [apiMethod, setApiMethod] = useState<string>('POST');
  const [apiEndpoint, setApiEndpoint] = useState<string>('/v1/chat/completions');
  const [apiPayload, setApiPayload] = useState<string>(
    JSON.stringify(
      {
        model: 'aurix-origin',
        messages: [{ role: 'user', content: 'Say hello from the Astropic API Explorer' }],
        temperature: 0.7,
      },
      null,
      2
    )
  );
  const [apiResponse, setApiResponse] = useState<any>(null);
  const [apiLoading, setApiLoading] = useState<boolean>(false);
  const [apiSnippetLang, setApiSnippetLang] = useState<string>('curl');

  // Deployments State
  const [deployments, setDeployments] = useState<any[]>([
    {
      id: 'dep_01',
      name: 'Production Edge Mesh',
      target: 'ASTROPIC Cloud',
      env: 'Production',
      endpoint: 'https://api.astropic.ai/v1/apps/production',
      status: 'HEALTHY',
      uptime: '99.99%',
      updated: '10 mins ago',
    },
    {
      id: 'dep_02',
      name: 'Staging Sandbox Container',
      target: 'Docker',
      env: 'Staging',
      endpoint: 'https://staging.astropic.ai/v1/apps/sandbox',
      status: 'HEALTHY',
      uptime: '99.95%',
      updated: '1 hour ago',
    },
  ]);
  const [deployLoading, setDeployLoading] = useState<boolean>(false);

  // Load Initial Data from Backend
  useEffect(() => {
    fetchModels();
    fetchProjects();
  }, []);

  const fetchModels = async () => {
    try {
      const res = await fetch('/v1/models');
      if (res.ok) {
        const data = await res.json();
        setModels(data.data || []);
      }
    } catch (e) {
      console.warn('Using local model catalog fallback:', e);
      setModels([
        { id: 'aurix-origin', display_name: 'AURIX ORIGIN', description: 'General intelligence & balanced foundation', pricing_tier: 'Free / Pro' },
        { id: 'aurix-nova', display_name: 'AURIX NOVA', description: 'Sub-15ms ultra-fast inference', pricing_tier: 'Developer / Pro' },
        { id: 'aurix-quanta', display_name: 'AURIX QUANTA', description: 'Formal mathematics, logic & deductive proofs', pricing_tier: 'Pro / Ultra' },
        { id: 'aurix-spectra', display_name: 'AURIX SPECTRA', description: 'Multimodal UI coordinate grounding & vision', pricing_tier: 'Pro / Ultra' },
        { id: 'aurix-vector', display_name: 'AURIX VECTOR', description: 'Autonomous software engineering & debugging', pricing_tier: 'Pro / Ultra' },
        { id: 'aurix-genesis', display_name: 'AURIX GENESIS', description: 'Dynamic agent factory & workflow synthesis', pricing_tier: 'Pro / Ultra' },
        { id: 'aurix-synapse', display_name: 'AURIX SYNAPSE', description: 'Planetary swarm consensus & network routing', pricing_tier: 'Ultra / Enterprise' },
        { id: 'aurix-entropy', display_name: 'AURIX ENTROPY', description: 'Complex scientific hypothesis formulation', pricing_tier: 'Ultra / Research' },
        { id: 'aurix-epoch', display_name: 'AURIX EPOCH', description: '1M+ token context recall & history', pricing_tier: 'Ultra / Enterprise' },
        { id: 'aurix-apex', display_name: 'AURIX APEX', description: 'Flagship cognitive master & frontier orchestration', pricing_tier: 'Ultra / Enterprise' },
        { id: 'aurix-neurolearn', display_name: 'AURIX NEUROLEARN', description: 'Data-efficient offline meta-learning engine', pricing_tier: 'Enterprise' },
      ]);
    }
  };

  const fetchProjects = async () => {
    try {
      const res = await fetch('/api/studio/projects');
      if (res.ok) {
        const list = await res.json();
        setProjects(list);
        if (list.length > 0 && !currentProject) {
          setCurrentProject(list[0]);
        }
      }
    } catch (e) {
      console.warn('Projects fallback:', e);
    }
  };

  const handleCopy = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleCreateNewProject = async () => {
    const name = prompt('Enter project name:', 'New Astropic Project');
    if (!name) return;
    try {
      const res = await fetch('/api/studio/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, description: 'Workspace created in Astropic AI Studio' }),
      });
      if (res.ok) {
        const created = await res.json();
        setProjects([created, ...projects]);
        setCurrentProject(created);
        setSaveStatus('Project created & saved');
      }
    } catch (e) {
      alert('Error creating project: ' + e);
    }
  };

  // Run Playground Execution
  const handleRunPlayground = async () => {
    if (!userPrompt.trim()) return;
    setPlaygroundLoading(true);
    setPlaygroundError(null);
    const startMs = performance.now();

    try {
      const res = await fetch('/api/studio/prompt/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model_id: selectedModel,
          system_instruction: systemInstruction,
          user_prompt: userPrompt,
          temperature,
          max_output_tokens: maxTokens,
          top_p: topP,
          structured_json_schema: structuredOutput ? { type: 'object' } : null,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        setPlaygroundOutput(data.response);
        setPlaygroundTokens(data.tokens);
        setPlaygroundLatency(data.latency_ms || Math.round(performance.now() - startMs));
      } else {
        const err = await res.json();
        setPlaygroundError(err.detail || 'Execution error');
      }
    } catch (e: any) {
      setPlaygroundError(e.message || 'Network error');
    } finally {
      setPlaygroundLoading(false);
    }
  };

  // Run Prompt Lab Test
  const handleRunPromptLab = async () => {
    setPromptLabLoading(true);
    try {
      const res = await fetch('/api/studio/prompt/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model_id: selectedModel,
          user_prompt: promptLabTemplate,
          variables: promptVariables,
          temperature,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setPromptLabOutput(data.response);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setPromptLabLoading(false);
    }
  };

  // Run Model Comparison
  const handleRunCompare = async () => {
    if (compareSelectedModels.length === 0) return;
    setCompareLoading(true);
    try {
      const res = await fetch('/api/studio/compare', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: comparePrompt,
          model_ids: compareSelectedModels,
          temperature,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setCompareResults(data.results || []);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setCompareLoading(false);
    }
  };

  // Chatbot Send Message
  const handleSendBotMessage = async () => {
    if (!botInput.trim()) return;
    const userMsg = botInput.trim();
    setBotMessages((prev) => [...prev, { role: 'user', content: userMsg }]);
    setBotInput('');
    setBotLoading(true);

    try {
      const res = await fetch('/api/studio/chatbot/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          bot_config: {
            name: botName,
            system_instructions: botInstructions,
            welcome_message: botWelcome,
            model_id: botModel,
            allowed_tools: botTools,
            knowledge_sources: [
              { content: 'Astropic AI Studio provides prompt engineering, model comparison, and app generation.' },
            ],
          },
          message: userMsg,
          history: botMessages,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setBotMessages((prev) => [...prev, { role: 'assistant', content: data.response }]);
      }
    } catch (e) {
      setBotMessages((prev) => [...prev, { role: 'assistant', content: 'Connection error with bot engine.' }]);
    } finally {
      setBotLoading(false);
    }
  };

  // Agent DAG Runner
  const handleRunAgentWorkflow = async () => {
    setAgentRunning(true);
    setAgentStatus('RUNNING');
    try {
      const res = await fetch('/api/studio/agent/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow: {
            workflow_id: 'wf_visual_dag',
            name: 'Autonomous Reasoning DAG',
            model_id: selectedModel,
            nodes: workflowNodes,
            edges: [],
            allowed_tools: ['calculator', 'python_runner', 'web_search'],
          },
          input_text: workflowInput,
          user_approved: true,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setAgentTrace(data.execution_trace || []);
        setAgentStatus(data.status);
      }
    } catch (e) {
      setAgentStatus('FAILED');
    } finally {
      setAgentRunning(false);
    }
  };

  // Speech Output (Web Speech API)
  const handleSpeak = (text: string) => {
    if (!window.speechSynthesis) return;
    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);
    setIsSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  // App Builder Generation
  const handleGenerateApp = async () => {
    setAppGenerating(true);
    try {
      const res = await fetch('/api/studio/app/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: appPrompt }),
      });
      if (res.ok) {
        const data = await res.json();
        setGeneratedApp(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setAppGenerating(false);
    }
  };

  // Dataset Analysis
  const handleAnalyzeDataset = async () => {
    setDatasetAnalyzing(true);
    try {
      const res = await fetch('/api/studio/dataset/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          raw_content: datasetRaw,
          filename: 'dataset_v1.jsonl',
          file_format: 'jsonl',
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setDatasetAnalysis(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setDatasetAnalyzing(false);
    }
  };

  // Run Evaluation Suite
  const handleRunEvaluation = async () => {
    setEvalRunning(true);
    try {
      const res = await fetch('/api/studio/eval/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          eval_suite: {
            eval_id: 'eval_suite_01',
            name: 'Standard Accuracy Suite',
            test_cases: evalCases.map((tc) => ({
              id: tc.id,
              input_text: tc.input,
              expected_output: tc.expected,
              match_criteria: tc.criteria,
            })),
          },
          model_id: selectedModel,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setEvalResults(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setEvalRunning(false);
    }
  };

  // Send API Explorer Request
  const handleSendApiRequest = async () => {
    setApiLoading(true);
    setApiResponse(null);
    const start = performance.now();
    try {
      let parsedBody = null;
      if (apiMethod !== 'GET') {
        parsedBody = JSON.parse(apiPayload);
      }
      const res = await fetch(apiEndpoint, {
        method: apiMethod,
        headers: { 'Content-Type': 'application/json' },
        body: parsedBody ? JSON.stringify(parsedBody) : undefined,
      });
      const data = await res.json();
      const duration = Math.round(performance.now() - start);
      setApiResponse({
        status: res.status,
        statusText: res.statusText,
        duration_ms: duration,
        data,
      });
    } catch (e: any) {
      setApiResponse({
        status: 500,
        statusText: 'Client Error',
        error: e.message,
      });
    } finally {
      setApiLoading(false);
    }
  };

  // Navigation Items
  const sidebarNav = [
    { id: 'playground', label: 'Playground', icon: PlayCircle },
    { id: 'prompt_lab', label: 'Prompt Lab', icon: FileText },
    { id: 'model_compare', label: 'Model Comparison', icon: BarChart3 },
    { id: 'model_explorer', label: 'Model Explorer', icon: Cpu },
    { id: 'chatbot_builder', label: 'Chatbot Builder', icon: Bot },
    { id: 'agent_builder', label: 'Agent Builder', icon: Layers },
    { id: 'multimodal_studio', label: 'Multimodal Studio', icon: Eye },
    { id: 'app_builder', label: 'App Builder', icon: Code2 },
    { id: 'dataset_lab', label: 'Dataset Lab', icon: Database },
    { id: 'evaluation_lab', label: 'Evaluation Lab', icon: CheckSquare },
    { id: 'api_explorer', label: 'API Explorer', icon: Terminal },
    { id: 'deployments', label: 'Deployments', icon: Server },
    { id: 'documentation', label: 'Documentation', icon: Info },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
  ];

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        background: '#fbfbf9',
        color: '#0f172a',
        overflow: 'hidden',
        fontFamily: 'var(--font-sans, system-ui, sans-serif)',
      }}
    >
      {/* =========================================================================
          TOP BAR: Brand, Project Name, Save Status, Model Selector, Env, User Menu
          ========================================================================= */}
      <header
        style={{
          height: '56px',
          background: 'rgba(251, 251, 249, 0.94)',
          backdropFilter: 'blur(20px)',
          WebkitBackdropFilter: 'blur(20px)',
          borderBottom: '1px solid rgba(15, 23, 42, 0.07)',
          padding: '0 20px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexShrink: 0,
          zIndex: 40,
        }}
      >
        {/* Left: Branding & Project Title */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          {/* Monogram */}
          <div
            style={{
              width: '32px',
              height: '32px',
              borderRadius: '8px',
              background: 'linear-gradient(135deg, #8b0000 0%, #002147 60%, #0284c7 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#ffffff',
              fontWeight: 800,
              fontSize: '14px',
              fontFamily: 'var(--font-didot, Georgia, serif)',
              boxShadow: '0 2px 8px rgba(139, 0, 0, 0.18)',
            }}
          >
            A·S
          </div>

          <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px' }}>
            <span
              style={{
                fontFamily: 'var(--font-editorial, Georgia, serif)',
                fontSize: '17px',
                fontWeight: 800,
                letterSpacing: '0.02em',
                color: '#0f172a',
              }}
            >
              ASTROPIC AI STUDIO
            </span>
            <span
              style={{
                fontSize: '10px',
                fontWeight: 700,
                color: '#0284c7',
                background: 'rgba(2, 132, 199, 0.08)',
                padding: '2px 5px',
                borderRadius: '4px',
                letterSpacing: '0.06em',
              }}
            >
              STUDIO
            </span>
          </div>

          <span style={{ color: 'rgba(15, 23, 42, 0.15)' }}>/</span>

          {/* Project Name Selector */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Folder size={14} color="#8b0000" />
            <span
              style={{
                fontSize: '13.5px',
                fontWeight: 600,
                color: '#0f172a',
              }}
            >
              {currentProject?.name || 'Astropic AI Studio Starter'}
            </span>
          </div>

          {/* Save Status Badge */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '5px',
              padding: '2px 8px',
              borderRadius: '999px',
              background: 'rgba(5, 150, 105, 0.08)',
              color: '#059669',
              fontSize: '11px',
              fontWeight: 600,
            }}
          >
            <CheckCircle2 size={11} />
            <span>{saveStatus}</span>
          </div>
        </div>

        {/* Right: Model Selector, Environment, Usage, Portal Switch */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          {/* Model Selector Dropdown */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Cpu size={14} color="#0284c7" />
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              style={{
                height: '32px',
                padding: '0 10px',
                borderRadius: '6px',
                fontSize: '12.5px',
                fontWeight: 600,
                fontFamily: 'var(--font-sans)',
                background: '#ffffff',
                border: '1px solid rgba(15, 23, 42, 0.12)',
                color: '#0f172a',
                cursor: 'pointer',
                outline: 'none',
              }}
            >
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.display_name || m.id.toUpperCase()} ({m.pricing_tier || 'Pro'})
                </option>
              ))}
            </select>
          </div>

          {/* Environment Badge */}
          <select
            value={selectedEnv}
            onChange={(e) => setSelectedEnv(e.target.value)}
            style={{
              height: '32px',
              padding: '0 8px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
              background: 'rgba(15, 23, 42, 0.04)',
              border: '1px solid rgba(15, 23, 42, 0.08)',
              color: '#475569',
              cursor: 'pointer',
            }}
          >
            <option value="Development">Dev</option>
            <option value="Staging">Staging</option>
            <option value="Production">Prod</option>
          </select>

          {/* Documentation Access */}
          <button
            onClick={() => setActiveTab('documentation')}
            style={{
              height: '32px',
              padding: '0 10px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
              background: '#ffffff',
              border: '1px solid rgba(15, 23, 42, 0.1)',
              color: '#475569',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '5px',
            }}
          >
            <HelpCircle size={13} />
            <span>Docs</span>
          </button>

          {/* Return to Public Portal */}
          {onExitToPortal && (
            <button
              onClick={onExitToPortal}
              style={{
                height: '32px',
                padding: '0 12px',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 600,
                background: '#8b0000',
                color: '#ffffff',
                border: 'none',
                cursor: 'pointer',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '5px',
                boxShadow: '0 2px 6px rgba(139, 0, 0, 0.2)',
              }}
            >
              <Compass size={13} />
              <span>Astropic Home</span>
            </button>

          )}
        </div>
      </header>

      {/* =========================================================================
          MAIN WORKSPACE LAYOUT: Left Sidebar + Central Dynamic Stage
          ========================================================================= */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* =======================================================================
            LEFT SIDEBAR: Projects + Modules Navigation
            ======================================================================= */}
        <aside
          style={{
            width: '260px',
            background: '#f6f5ee',
            borderRight: '1px solid rgba(15, 23, 42, 0.07)',
            display: 'flex',
            flexDirection: 'column',
            flexShrink: 0,
            overflowY: 'auto',
          }}
        >
          {/* New Project Action */}
          <div style={{ padding: '16px 14px 10px' }}>
            <button
              onClick={handleCreateNewProject}
              style={{
                width: '100%',
                height: '36px',
                borderRadius: '7px',
                background: '#ffffff',
                border: '1px dashed rgba(15, 23, 42, 0.2)',
                color: '#0f172a',
                fontSize: '13px',
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                cursor: 'pointer',
                transition: 'all 0.15s ease',
              }}
            >
              <Plus size={15} color="#8b0000" />
              <span>New Project</span>
            </button>
          </div>

          {/* Navigation Section */}
          <div style={{ padding: '0 8px 16px', display: 'flex', flexDirection: 'column', gap: '2px' }}>
            <div
              style={{
                fontSize: '10.5px',
                fontWeight: 700,
                letterSpacing: '0.08em',
                color: '#64748b',
                textTransform: 'uppercase',
                padding: '8px 12px 4px',
              }}
            >
              Core Workflows
            </div>

            {sidebarNav.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '10px',
                    height: '36px',
                    padding: '0 12px',
                    borderRadius: '7px',
                    fontSize: '13px',
                    fontWeight: isActive ? 600 : 500,
                    color: isActive ? '#8b0000' : '#475569',
                    background: isActive ? '#ffffff' : 'transparent',
                    border: isActive ? '1px solid rgba(15, 23, 42, 0.08)' : '1px solid transparent',
                    boxShadow: isActive ? '0 1px 3px rgba(15, 23, 42, 0.03)' : 'none',
                    cursor: 'pointer',
                    textAlign: 'left',
                    transition: 'all 0.15s ease',
                  }}
                >
                  <Icon size={15} color={isActive ? '#8b0000' : 'currentColor'} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>

          {/* Recent Projects Footer */}
          <div
            style={{
              marginTop: 'auto',
              padding: '14px',
              borderTop: '1px solid rgba(15, 23, 42, 0.07)',
              background: 'rgba(255, 255, 255, 0.4)',
            }}
          >
            <div style={{ fontSize: '11px', fontWeight: 700, color: '#64748b', marginBottom: '8px' }}>
              SAVED PROJECTS ({projects.length})
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', maxHeight: '110px', overflowY: 'auto' }}>
              {projects.map((p) => (
                <div
                  key={p.id}
                  onClick={() => setCurrentProject(p)}
                  style={{
                    fontSize: '12px',
                    fontWeight: currentProject?.id === p.id ? 600 : 400,
                    color: currentProject?.id === p.id ? '#0f172a' : '#64748b',
                    padding: '4px 6px',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    background: currentProject?.id === p.id ? '#ffffff' : 'transparent',
                    whiteSpace: 'nowrap',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                  }}
                >
                  📁 {p.name}
                </div>
              ))}
            </div>
          </div>
        </aside>

        {/* =======================================================================
            CENTRAL STAGE: Selected Workflow Interface
            ======================================================================= */}
        <main
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '24px 32px',
            display: 'flex',
            flexDirection: 'column',
            gap: '20px',
          }}
        >
          {/* ===================================================================
              MODULE 1: AI PLAYGROUND
              =================================================================== */}
          {activeTab === 'playground' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              {/* Module Header */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                    AI Playground
                  </h2>
                  <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                    Experiment with live foundation models, configure sampling parameters, and inspect token outputs.
                  </p>
                </div>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <button
                    onClick={() => {
                      setUserPrompt('Write an optimized Python rate limiter with token bucket algorithm.');
                      setSystemInstruction('You are a senior systems engineer.');
                    }}
                    style={{
                      padding: '0 14px',
                      height: '34px',
                      borderRadius: '7px',
                      fontSize: '12.5px',
                      fontWeight: 600,
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.1)',
                      color: '#475569',
                      cursor: 'pointer',
                    }}
                  >
                    Load Sample
                  </button>
                  <button
                    onClick={handleRunPlayground}
                    disabled={playgroundLoading}
                    style={{
                      padding: '0 18px',
                      height: '34px',
                      borderRadius: '7px',
                      fontSize: '13px',
                      fontWeight: 700,
                      background: playgroundLoading ? '#94a3b8' : 'linear-gradient(135deg, #8b0000 0%, #a00000 100%)',
                      color: '#ffffff',
                      border: 'none',
                      cursor: playgroundLoading ? 'not-allowed' : 'pointer',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      boxShadow: '0 2px 8px rgba(139, 0, 0, 0.25)',
                    }}
                  >
                    {playgroundLoading ? <RefreshCw size={14} className="animate-spin" /> : <Play size={14} />}
                    <span>{playgroundLoading ? 'Running...' : 'Run Request'}</span>
                  </button>
                </div>
              </div>

              {/* Workspace Grid: Left Editor + Right Output & Parameters */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 0.8fr', gap: '20px' }}>
                {/* Left Column: System Instructions + User Prompt */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  {/* System Instruction Panel */}
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '16px',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                      <span style={{ fontSize: '12px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em', color: '#64748b' }}>
                        System Instruction
                      </span>
                      <span style={{ fontSize: '11px', color: '#0284c7', background: 'rgba(2, 132, 199, 0.08)', padding: '2px 6px', borderRadius: '4px' }}>
                        Autonomous Persona
                      </span>
                    </div>
                    <textarea
                      value={systemInstruction}
                      onChange={(e) => setSystemInstruction(e.target.value)}
                      rows={3}
                      style={{
                        width: '100%',
                        padding: '10px 12px',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.1)',
                        fontSize: '13.5px',
                        fontFamily: 'var(--font-sans)',
                        color: '#0f172a',
                        resize: 'vertical',
                        outline: 'none',
                        boxSizing: 'border-box',
                      }}
                    />
                  </div>

                  {/* User Prompt Editor */}
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '16px',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                      flex: 1,
                      display: 'flex',
                      flexDirection: 'column',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                      <span style={{ fontSize: '12px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em', color: '#64748b' }}>
                        User Prompt
                      </span>
                      <span style={{ fontSize: '11px', color: '#475569' }}>
                        {userPrompt.length} chars
                      </span>
                    </div>
                    <textarea
                      value={userPrompt}
                      onChange={(e) => setUserPrompt(e.target.value)}
                      rows={9}
                      placeholder="Enter your prompt here..."
                      style={{
                        width: '100%',
                        padding: '12px',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.1)',
                        fontSize: '14px',
                        fontFamily: 'var(--font-sans)',
                        lineHeight: 1.6,
                        color: '#0f172a',
                        resize: 'vertical',
                        outline: 'none',
                        boxSizing: 'border-box',
                        flex: 1,
                      }}
                    />
                  </div>
                </div>

                {/* Right Column: Parameters & Model Output */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  {/* Parameter Controls Panel */}
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '16px',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                    }}
                  >
                    <div style={{ fontSize: '12px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em', color: '#64748b', marginBottom: '14px' }}>
                      Model Parameters
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                      {/* Temperature */}
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                          <span style={{ fontWeight: 600, color: '#0f172a' }}>Temperature</span>
                          <span style={{ color: '#0284c7', fontWeight: 700 }}>{temperature}</span>
                        </div>
                        <input
                          type="range"
                          min="0.0"
                          max="2.0"
                          step="0.05"
                          value={temperature}
                          onChange={(e) => setTemperature(parseFloat(e.target.value))}
                          style={{ width: '100%', accentColor: '#8b0000' }}
                        />
                      </div>

                      {/* Max Tokens */}
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                          <span style={{ fontWeight: 600, color: '#0f172a' }}>Max Output Tokens</span>
                          <span style={{ color: '#0284c7', fontWeight: 700 }}>{maxTokens}</span>
                        </div>
                        <input
                          type="range"
                          min="128"
                          max="8192"
                          step="128"
                          value={maxTokens}
                          onChange={(e) => setMaxTokens(parseInt(e.target.value))}
                          style={{ width: '100%', accentColor: '#8b0000' }}
                        />
                      </div>

                      {/* Top P */}
                      <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '4px' }}>
                          <span style={{ fontWeight: 600, color: '#0f172a' }}>Top-P (Nucleus Sampling)</span>
                          <span style={{ color: '#0284c7', fontWeight: 700 }}>{topP}</span>
                        </div>
                        <input
                          type="range"
                          min="0.1"
                          max="1.0"
                          step="0.05"
                          value={topP}
                          onChange={(e) => setTopP(parseFloat(e.target.value))}
                          style={{ width: '100%', accentColor: '#8b0000' }}
                        />
                      </div>

                      {/* Structured Output Toggle */}
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '6px', borderTop: '1px solid rgba(15, 23, 42, 0.06)' }}>
                        <span style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a' }}>Structured JSON Output</span>
                        <input
                          type="checkbox"
                          checked={structuredOutput}
                          onChange={(e) => setStructuredOutput(e.target.checked)}
                          style={{ width: '16px', height: '16px', accentColor: '#0284c7' }}
                        />
                      </div>
                    </div>
                  </div>

                  {/* Model Output Panel */}
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '16px',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                      flex: 1,
                      display: 'flex',
                      flexDirection: 'column',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                      <span style={{ fontSize: '12px', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em', color: '#64748b' }}>
                        Response Output
                      </span>
                      {playgroundLatency && (
                        <span style={{ fontSize: '11px', color: '#059669', fontWeight: 600 }}>
                          ⏱️ {playgroundLatency}ms | {playgroundTokens?.total_tokens || 0} tokens
                        </span>
                      )}
                    </div>

                    {playgroundError && (
                      <div style={{ padding: '10px', borderRadius: '6px', background: 'rgba(239, 68, 68, 0.08)', color: '#dc2626', fontSize: '12.5px', marginBottom: '10px' }}>
                        ⚠️ {playgroundError}
                      </div>
                    )}

                    <div
                      style={{
                        flex: 1,
                        padding: '12px',
                        background: '#fbfbf9',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.06)',
                        fontFamily: structuredOutput ? 'var(--font-mono, monospace)' : 'var(--font-sans)',
                        fontSize: '13px',
                        lineHeight: 1.6,
                        color: '#0f172a',
                        overflowY: 'auto',
                        whiteSpace: 'pre-wrap',
                        minHeight: '160px',
                      }}
                    >
                      {playgroundOutput || (
                        <span style={{ color: '#94a3b8', fontStyle: 'italic' }}>
                          Model response will appear here once you click 'Run Request'...
                        </span>
                      )}
                    </div>

                    {playgroundOutput && (
                      <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '10px' }}>
                        <button
                          onClick={() => handleCopy(playgroundOutput, 'pg_out')}
                          style={{
                            padding: '4px 10px',
                            borderRadius: '6px',
                            background: '#ffffff',
                            border: '1px solid rgba(15, 23, 42, 0.1)',
                            fontSize: '12px',
                            fontWeight: 600,
                            color: '#475569',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px',
                          }}
                        >
                          {copiedId === 'pg_out' ? <Check size={12} color="#059669" /> : <Copy size={12} />}
                          <span>{copiedId === 'pg_out' ? 'Copied' : 'Copy'}</span>
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 2: PROMPT LAB
              =================================================================== */}
          {activeTab === 'prompt_lab' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Prompt Lab
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Template prompt variables (<code>&#123;&#123;variable&#125;&#125;</code>), manage version history, and validate test matrices.
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 0.8fr', gap: '20px' }}>
                {/* Left: Template Editor + Variables Table */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '8px' }}>
                      Prompt Template
                    </div>
                    <textarea
                      value={promptLabTemplate}
                      onChange={(e) => setPromptLabTemplate(e.target.value)}
                      rows={4}
                      style={{
                        width: '100%',
                        padding: '10px',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.1)',
                        fontSize: '14px',
                        fontFamily: 'var(--font-mono, monospace)',
                        color: '#0f172a',
                        boxSizing: 'border-box',
                      }}
                    />
                  </div>

                  {/* Variables Configuration */}
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '12px' }}>
                      Template Variables
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                      {Object.entries(promptVariables).map(([key, val]) => (
                        <div key={key} style={{ display: 'grid', gridTemplateColumns: '120px 1fr', gap: '10px', alignItems: 'center' }}>
                          <span style={{ fontSize: '12.5px', fontWeight: 700, color: '#0284c7', fontFamily: 'var(--font-mono, monospace)' }}>
                            &#123;&#123;{key}&#125;&#125;
                          </span>
                          <input
                            type="text"
                            value={val}
                            onChange={(e) =>
                              setPromptVariables({ ...promptVariables, [key]: e.target.value })
                            }
                            style={{
                              padding: '8px 10px',
                              borderRadius: '6px',
                              border: '1px solid rgba(15, 23, 42, 0.1)',
                              fontSize: '13px',
                              color: '#0f172a',
                            }}
                          />
                        </div>
                      ))}
                    </div>
                    <button
                      onClick={handleRunPromptLab}
                      disabled={promptLabLoading}
                      style={{
                        marginTop: '16px',
                        width: '100%',
                        height: '38px',
                        borderRadius: '8px',
                        background: '#8b0000',
                        color: '#ffffff',
                        fontSize: '13px',
                        fontWeight: 700,
                        border: 'none',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '6px',
                      }}
                    >
                      {promptLabLoading ? <RefreshCw size={14} className="animate-spin" /> : <Play size={14} />}
                      <span>Execute Interpolated Prompt</span>
                    </button>
                  </div>
                </div>

                {/* Right: Versions & Output */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  {/* Versions History */}
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '10px' }}>
                      Version Snapshots
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      {promptVersions.map((v) => (
                        <div
                          key={v.id}
                          onClick={() => {
                            setActiveVersionId(v.id);
                            setPromptLabTemplate(v.template);
                          }}
                          style={{
                            padding: '10px 12px',
                            borderRadius: '8px',
                            border: activeVersionId === v.id ? '1px solid #8b0000' : '1px solid rgba(15, 23, 42, 0.08)',
                            background: activeVersionId === v.id ? 'rgba(139, 0, 0, 0.03)' : '#ffffff',
                            cursor: 'pointer',
                          }}
                        >
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', fontWeight: 600 }}>
                            <span>Version {v.version}</span>
                            <span style={{ color: '#94a3b8' }}>{v.timestamp}</span>
                          </div>
                          <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {v.template}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Output Preview */}
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px', flex: 1 }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '8px' }}>
                      Rendered Output
                    </div>
                    <div
                      style={{
                        padding: '12px',
                        background: '#fbfbf9',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.06)',
                        fontSize: '13px',
                        lineHeight: 1.6,
                        color: '#0f172a',
                        minHeight: '160px',
                        whiteSpace: 'pre-wrap',
                      }}
                    >
                      {promptLabOutput || 'Output will appear here after execution...'}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 3: MODEL COMPARISON LAB
              =================================================================== */}
          {activeTab === 'model_compare' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Model Comparison Lab
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Run identical prompts simultaneously across multiple models to evaluate latency, cost, and quality diffs.
                </p>
              </div>

              {/* Comparison Input Bar */}
              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                <textarea
                  value={comparePrompt}
                  onChange={(e) => setComparePrompt(e.target.value)}
                  rows={2}
                  style={{
                    width: '100%',
                    padding: '10px',
                    borderRadius: '8px',
                    border: '1px solid rgba(15, 23, 42, 0.1)',
                    fontSize: '13.5px',
                    color: '#0f172a',
                    boxSizing: 'border-box',
                    marginBottom: '12px',
                  }}
                />

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
                  {/* Model Checkboxes */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '14px', flexWrap: 'wrap' }}>
                    {['aurix-origin', 'aurix-nova', 'aurix-quanta', 'aurix-vector', 'aurix-apex'].map((mId) => (
                      <label key={mId} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12.5px', fontWeight: 600, cursor: 'pointer' }}>
                        <input
                          type="checkbox"
                          checked={compareSelectedModels.includes(mId)}
                          onChange={(e) => {
                            if (e.target.checked) setCompareSelectedModels([...compareSelectedModels, mId]);
                            else setCompareSelectedModels(compareSelectedModels.filter((id) => id !== mId));
                          }}
                          style={{ accentColor: '#8b0000' }}
                        />
                        <span>{mId.replace('aurix-', '').toUpperCase()}</span>
                      </label>
                    ))}
                  </div>

                  <button
                    onClick={handleRunCompare}
                    disabled={compareLoading}
                    style={{
                      height: '36px',
                      padding: '0 20px',
                      borderRadius: '8px',
                      background: '#8b0000',
                      color: '#ffffff',
                      fontSize: '13px',
                      fontWeight: 700,
                      border: 'none',
                      cursor: 'pointer',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                    }}
                  >
                    {compareLoading ? <RefreshCw size={14} className="animate-spin" /> : <Play size={14} />}
                    <span>Run Multi-Model Comparison</span>
                  </button>
                </div>
              </div>

              {/* Side-by-Side Results Grid */}
              <div style={{ display: 'grid', gridTemplateColumns: `repeat(${Math.max(compareResults.length, 1)}, 1fr)`, gap: '16px' }}>
                {compareResults.map((r, i) => (
                  <div
                    key={i}
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '16px',
                      display: 'flex',
                      flexDirection: 'column',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                      <span style={{ fontSize: '13.5px', fontWeight: 800, color: '#0f172a' }}>{r.model_name}</span>
                      <span style={{ fontSize: '11px', fontWeight: 700, color: '#0284c7', background: 'rgba(2, 132, 199, 0.08)', padding: '2px 6px', borderRadius: '4px' }}>
                        ⏱️ {r.latency_ms}ms
                      </span>
                    </div>

                    <div style={{ fontSize: '11px', color: '#64748b', marginBottom: '12px' }}>
                      Tokens: {r.completion_tokens} | Cost: ${r.cost_usd}
                    </div>

                    <div
                      style={{
                        padding: '12px',
                        background: '#fbfbf9',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.06)',
                        fontSize: '12.5px',
                        lineHeight: 1.6,
                        color: '#0f172a',
                        flex: 1,
                        whiteSpace: 'pre-wrap',
                      }}
                    >
                      {r.response}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 4: MODEL EXPLORER
              =================================================================== */}
          {activeTab === 'model_explorer' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Model Explorer
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Explore verified foundation model architectures across the Astropic & Aurix registries.
                </p>
              </div>

              {/* Models Grid */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '16px' }}>
                {models.map((m) => (
                  <div
                    key={m.id}
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '18px',
                      display: 'flex',
                      flexDirection: 'column',
                      justifyContent: 'space-between',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.02)',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                        <span style={{ fontSize: '15px', fontWeight: 800, color: '#0f172a' }}>{m.display_name || m.id}</span>
                        <span style={{ fontSize: '10.5px', fontWeight: 700, color: '#8b0000', background: 'rgba(139, 0, 0, 0.06)', padding: '2px 6px', borderRadius: '4px' }}>
                          {m.pricing_tier || 'Pro'}
                        </span>
                      </div>
                      <p style={{ fontSize: '13px', color: '#475569', lineHeight: 1.5, marginBottom: '14px' }}>
                        {m.description || 'Specialized foundation model for enterprise reasoning.'}
                      </p>
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '12px', borderTop: '1px solid rgba(15, 23, 42, 0.06)' }}>
                      <span style={{ fontSize: '11px', color: '#64748b', fontFamily: 'var(--font-mono, monospace)' }}>
                        {m.id}
                      </span>
                      <button
                        onClick={() => {
                          setSelectedModel(m.id);
                          setActiveTab('playground');
                        }}
                        style={{
                          padding: '4px 10px',
                          borderRadius: '6px',
                          background: '#f6f5ee',
                          border: '1px solid rgba(15, 23, 42, 0.08)',
                          fontSize: '11.5px',
                          fontWeight: 600,
                          color: '#0f172a',
                          cursor: 'pointer',
                        }}
                      >
                        Open in Playground →
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 5: CHATBOT BUILDER
              =================================================================== */}
          {activeTab === 'chatbot_builder' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Chatbot Builder
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Design custom conversational bots, attach RAG documents, and generate embeddable widget snippets.
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                {/* Configuration Panel */}
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase' }}>
                    Bot Configuration
                  </div>

                  <div>
                    <label style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a' }}>Bot Name</label>
                    <input
                      type="text"
                      value={botName}
                      onChange={(e) => setBotName(e.target.value)}
                      style={{ width: '100%', padding: '8px 10px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px' }}
                    />
                  </div>

                  <div>
                    <label style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a' }}>System Instructions</label>
                    <textarea
                      value={botInstructions}
                      onChange={(e) => setBotInstructions(e.target.value)}
                      rows={3}
                      style={{ width: '100%', padding: '8px 10px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px' }}
                    />
                  </div>

                  <div>
                    <label style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a' }}>Welcome Message</label>
                    <input
                      type="text"
                      value={botWelcome}
                      onChange={(e) => setBotWelcome(e.target.value)}
                      style={{ width: '100%', padding: '8px 10px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px' }}
                    />
                  </div>

                  <div>
                    <label style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a' }}>Foundation Model</label>
                    <select
                      value={botModel}
                      onChange={(e) => setBotModel(e.target.value)}
                      style={{ width: '100%', padding: '8px 10px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px' }}
                    >
                      {models.map((m) => (
                        <option key={m.id} value={m.id}>{m.display_name || m.id}</option>
                      ))}
                    </select>
                  </div>

                  {/* Embed Snippet */}
                  <div style={{ marginTop: '10px', padding: '12px', background: '#f6f5ee', borderRadius: '8px' }}>
                    <div style={{ fontSize: '11px', fontWeight: 700, color: '#64748b', marginBottom: '6px' }}>EMBED CODE SNIPPET</div>
                    <code style={{ fontSize: '11px', color: '#0f172a', wordBreak: 'break-all' }}>
                      {`<script src="https://cdn.astropic.ai/widget.js" data-bot-id="bot_astropic_01"></script>`}
                    </code>
                  </div>
                </div>

                {/* Live Sandbox Chat Preview */}
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px', display: 'flex', flexDirection: 'column', height: '480px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '12px' }}>
                    Interactive Sandbox Preview
                  </div>

                  {/* Messages Feed */}
                  <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px', paddingRight: '4px' }}>
                    {botMessages.map((m, idx) => (
                      <div
                        key={idx}
                        style={{
                          alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start',
                          maxWidth: '80%',
                          padding: '10px 14px',
                          borderRadius: '10px',
                          fontSize: '13px',
                          lineHeight: 1.5,
                          background: m.role === 'user' ? '#8b0000' : '#f6f5ee',
                          color: m.role === 'user' ? '#ffffff' : '#0f172a',
                        }}
                      >
                        {m.content}
                      </div>
                    ))}
                    {botLoading && (
                      <div style={{ alignSelf: 'flex-start', padding: '8px 12px', background: '#f6f5ee', borderRadius: '8px', fontSize: '12px', color: '#64748b' }}>
                        Thinking...
                      </div>
                    )}
                  </div>

                  {/* Message Input */}
                  <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
                    <input
                      type="text"
                      value={botInput}
                      onChange={(e) => setBotInput(e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && handleSendBotMessage()}
                      placeholder="Type a test message..."
                      style={{ flex: 1, padding: '10px', borderRadius: '8px', border: '1px solid rgba(15, 23, 42, 0.12)', fontSize: '13px' }}
                    />
                    <button
                      onClick={handleSendBotMessage}
                      style={{ padding: '0 16px', borderRadius: '8px', background: '#8b0000', color: '#ffffff', border: 'none', fontWeight: 600, cursor: 'pointer' }}
                    >
                      Send
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 6: AGENT BUILDER (VISUAL DAG WORKFLOW)
              =================================================================== */}
          {activeTab === 'agent_builder' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                    Visual Agent DAG Builder
                  </h2>
                  <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                    Construct multi-step autonomous workflows with tool execution, assertions, and human approval gates.
                  </p>
                </div>
                <button
                  onClick={handleRunAgentWorkflow}
                  disabled={agentRunning}
                  style={{
                    height: '36px',
                    padding: '0 20px',
                    borderRadius: '8px',
                    background: '#8b0000',
                    color: '#ffffff',
                    fontSize: '13px',
                    fontWeight: 700,
                    border: 'none',
                    cursor: 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                  }}
                >
                  {agentRunning ? <RefreshCw size={14} className="animate-spin" /> : <Play size={14} />}
                  <span>{agentRunning ? 'Executing Nodes...' : 'Execute DAG Workflow'}</span>
                </button>
              </div>

              {/* Node Sequence Visualizer */}
              <div
                style={{
                  background: '#ffffff',
                  border: '1px solid rgba(15, 23, 42, 0.08)',
                  borderRadius: '12px',
                  padding: '24px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  overflowX: 'auto',
                }}
              >
                {workflowNodes.map((node, i) => (
                  <React.Fragment key={node.id}>
                    <div
                      style={{
                        minWidth: '150px',
                        padding: '14px',
                        borderRadius: '10px',
                        background: '#fbfbf9',
                        border: '1px solid rgba(15, 23, 42, 0.1)',
                        boxShadow: '0 1px 3px rgba(15, 23, 42, 0.03)',
                      }}
                    >
                      <div style={{ fontSize: '10px', fontWeight: 700, textTransform: 'uppercase', color: '#0284c7', marginBottom: '4px' }}>
                        Step {i + 1}: {node.type}
                      </div>
                      <div style={{ fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
                        {node.title}
                      </div>
                    </div>
                    {i < workflowNodes.length - 1 && (
                      <ArrowRight size={18} color="#94a3b8" />
                    )}
                  </React.Fragment>
                ))}
              </div>

              {/* Execution Trace Feed */}
              {agentTrace.length > 0 && (
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '12px' }}>
                    Live Execution Trace (Status: {agentStatus})
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {agentTrace.map((step, idx) => (
                      <div
                        key={idx}
                        style={{
                          padding: '10px 14px',
                          borderRadius: '8px',
                          background: '#fbfbf9',
                          border: '1px solid rgba(15, 23, 42, 0.06)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                          <CheckCircle2 size={16} color="#059669" />
                          <span style={{ fontSize: '13px', fontWeight: 600, color: '#0f172a' }}>{step.node_title}</span>
                          <span style={{ fontSize: '12px', color: '#64748b' }}>— {step.output}</span>
                        </div>
                        <span style={{ fontSize: '11px', color: '#94a3b8' }}>{step.duration_ms}ms</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ===================================================================
              MODULE 7: MULTIMODAL STUDIO
              =================================================================== */}
          {activeTab === 'multimodal_studio' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Multimodal Studio
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Cross-modal experimentation: Image reasoning, document analysis, speech generation, and video generation.
                </p>
              </div>

              {/* Modality Tabs */}
              <div style={{ display: 'flex', gap: '8px' }}>
                {[
                  { id: 'image', label: 'Image Understanding', icon: ImageIcon },
                  { id: 'speech', label: 'Speech Generation (TTS)', icon: Volume2 },
                  { id: 'video', label: 'Video Clip Generator', icon: Video },
                ].map((t) => {
                  const Icon = t.icon;
                  const isActive = activeMediaModality === t.id;
                  return (
                    <button
                      key={t.id}
                      onClick={() => setActiveMediaModality(t.id)}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        padding: '0 16px',
                        height: '36px',
                        borderRadius: '8px',
                        fontSize: '13px',
                        fontWeight: isActive ? 600 : 500,
                        background: isActive ? '#ffffff' : '#f6f5ee',
                        color: isActive ? '#8b0000' : '#475569',
                        border: isActive ? '1px solid rgba(15, 23, 42, 0.12)' : 'none',
                        cursor: 'pointer',
                      }}
                    >
                      <Icon size={15} />
                      <span>{t.label}</span>
                    </button>
                  );
                })}
              </div>

              {/* Modality Content Stage */}
              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '24px' }}>
                {activeMediaModality === 'speech' && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                    <div style={{ fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
                      Text-to-Speech (TTS) Synthesis
                    </div>
                    <textarea
                      value={ttsText}
                      onChange={(e) => setTtsText(e.target.value)}
                      rows={3}
                      style={{ width: '100%', padding: '12px', borderRadius: '8px', border: '1px solid rgba(15, 23, 42, 0.1)', fontSize: '14px' }}
                    />
                    <div>
                      <button
                        onClick={() => handleSpeak(ttsText)}
                        style={{
                          height: '38px',
                          padding: '0 20px',
                          borderRadius: '8px',
                          background: isSpeaking ? '#0284c7' : '#8b0000',
                          color: '#ffffff',
                          fontWeight: 600,
                          fontSize: '13px',
                          border: 'none',
                          cursor: 'pointer',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                        }}
                      >
                        <Volume2 size={15} />
                        <span>{isSpeaking ? 'Stop Audio' : 'Synthesize & Play Speech'}</span>
                      </button>
                    </div>
                  </div>
                )}

                {activeMediaModality === 'image' && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                    <div style={{ fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
                      Image Reasoning & Coordinate Grounding
                    </div>
                    <div
                      style={{
                        padding: '32px',
                        border: '2px dashed rgba(15, 23, 42, 0.15)',
                        borderRadius: '10px',
                        textAlign: 'center',
                        color: '#64748b',
                        background: '#fbfbf9',
                      }}
                    >
                      <Upload size={28} style={{ margin: '0 auto 8px', color: '#8b0000' }} />
                      <div style={{ fontSize: '13.5px', fontWeight: 600, color: '#0f172a' }}>Drop an image, diagram, or UI screenshot</div>
                      <div style={{ fontSize: '12px' }}>Supported formats: PNG, JPEG, WEBP up to 25MB</div>
                    </div>
                  </div>
                )}

                {activeMediaModality === 'video' && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                    <div style={{ fontSize: '13px', fontWeight: 700, color: '#0f172a' }}>
                      Video Script & Visual Prompts Generator
                    </div>
                    <input
                      type="text"
                      value={mediaPrompt}
                      onChange={(e) => setMediaPrompt(e.target.value)}
                      style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid rgba(15, 23, 42, 0.1)', fontSize: '13.5px' }}
                    />
                    <button
                      onClick={() => setMultimodalResult('Video scenes generated: 1. Aerial establishing shot. 2. Interior quantum core. 3. Architect interface focus.')}
                      style={{ height: '36px', padding: '0 16px', borderRadius: '8px', background: '#8b0000', color: '#ffffff', fontWeight: 600, fontSize: '13px', border: 'none', cursor: 'pointer', width: 'fit-content' }}
                    >
                      Generate Video Breakdown
                    </button>
                    {multimodalResult && (
                      <div style={{ padding: '12px', background: '#fbfbf9', borderRadius: '8px', fontSize: '13px', color: '#0f172a' }}>
                        {multimodalResult}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 8: APP BUILDER
              =================================================================== */}
          {activeTab === 'app_builder' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Autonomous App Builder
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Transform natural language descriptions into full application prototypes with live sandboxed previews.
                </p>
              </div>

              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                <div style={{ display: 'flex', gap: '10px' }}>
                  <input
                    type="text"
                    value={appPrompt}
                    onChange={(e) => setAppPrompt(e.target.value)}
                    placeholder="Describe your application..."
                    style={{ flex: 1, padding: '10px 14px', borderRadius: '8px', border: '1px solid rgba(15, 23, 42, 0.12)', fontSize: '14px' }}
                  />
                  <button
                    onClick={handleGenerateApp}
                    disabled={appGenerating}
                    style={{
                      height: '42px',
                      padding: '0 24px',
                      borderRadius: '8px',
                      background: '#8b0000',
                      color: '#ffffff',
                      fontSize: '13.5px',
                      fontWeight: 700,
                      border: 'none',
                      cursor: 'pointer',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                    }}
                  >
                    {appGenerating ? <RefreshCw size={15} className="animate-spin" /> : <Sparkles size={15} />}
                    <span>{appGenerating ? 'Synthesizing App...' : 'Generate App'}</span>
                  </button>
                </div>
              </div>

              {generatedApp && (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                  {/* Code Editor */}
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px', display: 'flex', flexDirection: 'column' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                      <span style={{ fontSize: '12px', fontWeight: 700, color: '#64748b' }}>FILE: {selectedAppFile}</span>
                      <button
                        onClick={() => handleCopy(generatedApp.files[selectedAppFile], 'app_code')}
                        style={{ fontSize: '11px', fontWeight: 600, color: '#0284c7', background: 'none', border: 'none', cursor: 'pointer' }}
                      >
                        Copy File
                      </button>
                    </div>
                    <textarea
                      value={generatedApp.files[selectedAppFile] || ''}
                      readOnly
                      rows={14}
                      style={{
                        width: '100%',
                        padding: '12px',
                        background: '#0f172a',
                        color: '#f8fafc',
                        fontFamily: 'var(--font-mono, monospace)',
                        fontSize: '12px',
                        borderRadius: '8px',
                        border: 'none',
                        boxSizing: 'border-box',
                      }}
                    />
                  </div>

                  {/* Sandboxed Live Preview */}
                  <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px', display: 'flex', flexDirection: 'column' }}>
                    <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', marginBottom: '10px' }}>
                      SANDBOXED LIVE PREVIEW
                    </div>
                    <iframe
                      srcDoc={generatedApp.preview_html}
                      title="App Preview"
                      sandbox="allow-scripts"
                      style={{
                        flex: 1,
                        width: '100%',
                        minHeight: '280px',
                        border: '1px solid rgba(15, 23, 42, 0.08)',
                        borderRadius: '8px',
                        background: '#ffffff',
                      }}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ===================================================================
              MODULE 9: DATASET LAB
              =================================================================== */}
          {activeTab === 'dataset_lab' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Dataset Lab
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Ingest JSONL/CSV datasets, analyze schema distributions, detect duplicate records, and generate train/test splits.
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', gap: '20px' }}>
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '8px' }}>
                    Raw Dataset (JSONL or CSV)
                  </div>
                  <textarea
                    value={datasetRaw}
                    onChange={(e) => setDatasetRaw(e.target.value)}
                    rows={8}
                    style={{
                      width: '100%',
                      padding: '10px',
                      borderRadius: '8px',
                      border: '1px solid rgba(15, 23, 42, 0.1)',
                      fontFamily: 'var(--font-mono, monospace)',
                      fontSize: '12.5px',
                      boxSizing: 'border-box',
                    }}
                  />
                  <button
                    onClick={handleAnalyzeDataset}
                    disabled={datasetAnalyzing}
                    style={{
                      marginTop: '12px',
                      height: '36px',
                      padding: '0 20px',
                      borderRadius: '8px',
                      background: '#8b0000',
                      color: '#ffffff',
                      fontWeight: 700,
                      fontSize: '13px',
                      border: 'none',
                      cursor: 'pointer',
                    }}
                  >
                    {datasetAnalyzing ? 'Analyzing Records...' : 'Analyze Dataset'}
                  </button>
                </div>

                {/* Analysis Report */}
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '12px' }}>
                    Dataset Statistics & Health
                  </div>
                  {datasetAnalysis ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 10px', background: '#fbfbf9', borderRadius: '6px', fontSize: '13px' }}>
                        <span>Total Records:</span>
                        <strong>{datasetAnalysis.row_count}</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 10px', background: '#fbfbf9', borderRadius: '6px', fontSize: '13px' }}>
                        <span>Duplicate Records:</span>
                        <strong style={{ color: datasetAnalysis.duplicate_count > 0 ? '#dc2626' : '#059669' }}>
                          {datasetAnalysis.duplicate_count}
                        </strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 10px', background: '#fbfbf9', borderRadius: '6px', fontSize: '13px' }}>
                        <span>80/20 Train/Test Split:</span>
                        <strong>{datasetAnalysis.splits.train} train / {datasetAnalysis.splits.test} test</strong>
                      </div>
                      <div style={{ padding: '8px 10px', background: '#fbfbf9', borderRadius: '6px', fontSize: '12px' }}>
                        <span>Detected Schema Columns: </span>
                        <strong>{datasetAnalysis.columns?.join(', ')}</strong>
                      </div>
                    </div>
                  ) : (
                    <span style={{ fontSize: '13px', color: '#94a3b8' }}>Run analysis to inspect schema and record metrics...</span>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 10: EVALUATION LAB
              =================================================================== */}
          {activeTab === 'evaluation_lab' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                    Evaluation Lab
                  </h2>
                  <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                    Automate model regression benchmarks, assertion criteria, and accuracy reporting.
                  </p>
                </div>
                <button
                  onClick={handleRunEvaluation}
                  disabled={evalRunning}
                  style={{
                    height: '36px',
                    padding: '0 20px',
                    borderRadius: '8px',
                    background: '#8b0000',
                    color: '#ffffff',
                    fontWeight: 700,
                    fontSize: '13px',
                    border: 'none',
                    cursor: 'pointer',
                  }}
                >
                  {evalRunning ? 'Evaluating...' : 'Run Benchmark Suite'}
                </button>
              </div>

              {/* Test Cases Table */}
              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', textTransform: 'uppercase', marginBottom: '12px' }}>
                  Test Cases ({evalCases.length})
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {evalCases.map((tc) => (
                    <div
                      key={tc.id}
                      style={{
                        padding: '10px 14px',
                        background: '#fbfbf9',
                        borderRadius: '8px',
                        border: '1px solid rgba(15, 23, 42, 0.06)',
                        display: 'grid',
                        gridTemplateColumns: '1.2fr 1fr 100px',
                        alignItems: 'center',
                        fontSize: '13px',
                      }}
                    >
                      <div><strong>Input:</strong> {tc.input}</div>
                      <div><strong>Expected:</strong> {tc.expected}</div>
                      <div style={{ textAlign: 'right', color: '#0284c7', fontWeight: 600 }}>{tc.criteria}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Evaluation Results */}
              {evalResults && (
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
                    <span style={{ fontSize: '13px', fontWeight: 700, textTransform: 'uppercase', color: '#64748b' }}>
                      Benchmark Scorecard
                    </span>
                    <span style={{ fontSize: '18px', fontWeight: 800, color: '#059669' }}>
                      {evalResults.overall_score}% Accuracy ({evalResults.passed_count}/{evalResults.total_count} Passed)
                    </span>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    {evalResults.test_cases?.map((t: any) => (
                      <div key={t.id} style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: '#0f172a' }}>
                        <CheckCircle2 size={14} color="#059669" />
                        <span><strong>{t.input_text}:</strong> {t.actual_output}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* ===================================================================
              MODULE 11: API EXPLORER
              =================================================================== */}
          {activeTab === 'api_explorer' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  API Explorer
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Interactive REST playground for OpenAI-compatible and native Astropic API endpoints.
                </p>
              </div>

              {/* Endpoint Request Bar */}
              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
                  <select
                    value={apiMethod}
                    onChange={(e) => setApiMethod(e.target.value)}
                    style={{ width: '90px', padding: '8px', borderRadius: '6px', fontWeight: 700, border: '1px solid rgba(15, 23, 42, 0.12)' }}
                  >
                    <option value="POST">POST</option>
                    <option value="GET">GET</option>
                  </select>
                  <input
                    type="text"
                    value={apiEndpoint}
                    onChange={(e) => setApiEndpoint(e.target.value)}
                    style={{ flex: 1, padding: '8px 12px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.12)', fontFamily: 'var(--font-mono, monospace)', fontSize: '13px' }}
                  />
                  <button
                    onClick={handleSendApiRequest}
                    disabled={apiLoading}
                    style={{ padding: '0 20px', borderRadius: '6px', background: '#8b0000', color: '#ffffff', fontWeight: 700, border: 'none', cursor: 'pointer' }}
                  >
                    {apiLoading ? 'Sending...' : 'Send Request'}
                  </button>
                </div>

                <div style={{ fontSize: '12px', fontWeight: 700, color: '#64748b', marginBottom: '6px' }}>JSON Request Body:</div>
                <textarea
                  value={apiPayload}
                  onChange={(e) => setApiPayload(e.target.value)}
                  rows={4}
                  style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', fontFamily: 'var(--font-mono, monospace)', fontSize: '12px', boxSizing: 'border-box' }}
                />
              </div>

              {/* Response Panel */}
              {apiResponse && (
                <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                    <span style={{ fontSize: '12px', fontWeight: 700, color: '#059669' }}>
                      STATUS: {apiResponse.status} {apiResponse.statusText} ({apiResponse.duration_ms}ms)
                    </span>
                    <button
                      onClick={() => handleCopy(JSON.stringify(apiResponse.data, null, 2), 'api_res')}
                      style={{ fontSize: '11px', color: '#0284c7', background: 'none', border: 'none', cursor: 'pointer' }}
                    >
                      Copy JSON
                    </button>
                  </div>
                  <pre style={{ margin: 0, padding: '12px', background: '#0f172a', color: '#f8fafc', borderRadius: '8px', fontSize: '12px', overflowX: 'auto' }}>
                    {JSON.stringify(apiResponse.data || apiResponse.error, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}

          {/* ===================================================================
              MODULE 12: DEPLOYMENTS
              =================================================================== */}
          {activeTab === 'deployments' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Deployments & Cloud Instances
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Manage deployed application endpoints, monitor health metrics, and configure environment rollbacks.
                </p>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {deployments.map((d) => (
                  <div
                    key={d.id}
                    style={{
                      background: '#ffffff',
                      border: '1px solid rgba(15, 23, 42, 0.08)',
                      borderRadius: '12px',
                      padding: '18px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      boxShadow: '0 1px 3px rgba(15, 23, 42, 0.02)',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontSize: '15px', fontWeight: 700, color: '#0f172a' }}>{d.name}</span>
                        <span style={{ fontSize: '11px', fontWeight: 700, color: '#059669', background: 'rgba(5, 150, 105, 0.08)', padding: '2px 6px', borderRadius: '4px' }}>
                          {d.status}
                        </span>
                        <span style={{ fontSize: '11px', fontWeight: 600, color: '#64748b' }}>• {d.target}</span>
                      </div>
                      <div style={{ fontSize: '12.5px', color: '#0284c7', marginTop: '4px', fontFamily: 'var(--font-mono, monospace)' }}>
                        {d.endpoint}
                      </div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                      <span style={{ fontSize: '12px', color: '#64748b' }}>Uptime: {d.uptime}</span>
                      <button
                        onClick={() => alert(`Triggered rolling health check for ${d.name}`)}
                        style={{ padding: '6px 12px', borderRadius: '6px', background: '#f6f5ee', border: '1px solid rgba(15, 23, 42, 0.08)', fontSize: '12px', fontWeight: 600, cursor: 'pointer' }}
                      >
                        Health Check
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 13: DOCUMENTATION
              =================================================================== */}
          {activeTab === 'documentation' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Platform Documentation
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Architecture specifications, engineering roadmaps, capabilities matrix, and security policies.
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '16px' }}>
                {[
                  { title: 'System Architecture', file: 'docs/ASTROPIC_AI_STUDIO_ARCHITECTURE.md', desc: 'Unified developer workspace architecture, runtime layers, and router interfaces.' },
                  { title: 'Milestone Roadmap', file: 'docs/ASTROPIC_AI_STUDIO_ROADMAP.md', desc: 'Engineering milestones M59 and evolutionary expansion plan.' },
                  { title: 'Capabilities Matrix', file: 'docs/ASTROPIC_AI_STUDIO_CAPABILITIES.md', desc: 'Registered model modalities, context limits, and tool-use certifications.' },
                  { title: 'Security & Privacy', file: 'docs/ASTROPIC_AI_STUDIO_SECURITY.md', desc: 'Sandboxed code execution, zero-retention policies, and credential vault.' },
                  { title: 'Test Plan', file: 'docs/ASTROPIC_AI_STUDIO_TEST_PLAN.md', desc: 'End-to-end verification harness and acceptance criteria matrix.' },
                ].map((doc, idx) => (
                  <div key={idx} style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '18px' }}>
                    <div style={{ fontSize: '14.5px', fontWeight: 700, color: '#0f172a', marginBottom: '6px' }}>{doc.title}</div>
                    <div style={{ fontSize: '11px', color: '#0284c7', fontFamily: 'var(--font-mono, monospace)', marginBottom: '8px' }}>{doc.file}</div>
                    <p style={{ fontSize: '12.5px', color: '#475569', lineHeight: 1.5 }}>{doc.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ===================================================================
              MODULE 14: SETTINGS
              =================================================================== */}
          {activeTab === 'settings' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <h2 style={{ fontSize: '24px', fontWeight: 800, fontFamily: 'var(--font-editorial, Georgia, serif)', color: '#0f172a' }}>
                  Workspace Settings
                </h2>
                <p style={{ fontSize: '13.5px', color: '#64748b' }}>
                  Configure credential vaults, authorized external providers, and quota allocations.
                </p>
              </div>

              <div style={{ background: '#ffffff', border: '1px solid rgba(15, 23, 42, 0.08)', borderRadius: '12px', padding: '20px', maxWidth: '640px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div>
                  <label style={{ fontSize: '12.5px', fontWeight: 600, color: '#0f172a' }}>Project Workspace Name</label>
                  <input
                    type="text"
                    value={currentProject?.name || ''}
                    onChange={(e) => setCurrentProject({ ...currentProject, name: e.target.value })}
                    style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px' }}
                  />
                </div>

                <div>
                  <label style={{ fontSize: '12.5px', fontWeight: 600, color: '#0f172a' }}>Environment</label>
                  <input
                    type="text"
                    value={selectedEnv}
                    readOnly
                    style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid rgba(15, 23, 42, 0.1)', marginTop: '4px', background: '#f6f5ee' }}
                  />
                </div>

                <div style={{ paddingTop: '10px', borderTop: '1px solid rgba(15, 23, 42, 0.06)' }}>
                  <button
                    onClick={() => {
                      setSaveStatus('Settings updated');
                      setTimeout(() => setSaveStatus('All changes saved'), 2000);
                    }}
                    style={{ padding: '0 20px', height: '36px', borderRadius: '8px', background: '#8b0000', color: '#ffffff', fontWeight: 700, border: 'none', cursor: 'pointer' }}
                  >
                    Save Changes
                  </button>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};
