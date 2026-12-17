import React, { useState, useEffect } from 'react';
import {
  Terminal,
  Key,
  Copy,
  Check,
  Play,
  RefreshCw,
  ShieldCheck,
  Layers,
  BookOpen,
  Sliders,
  Database,
  Trash2,
  User,
  LogOut,
  LogIn,
  X,
  ArrowRight,
  UserPlus,
} from 'lucide-react';
import { SubscriptionPricingSection } from './SubscriptionPricingSection';

interface ApiKeyItem {
  key_id: string;
  name: string;
  key_prefix: string;
  scopes: string[];
  rate_limit_rpm: number;
  status: string;
  created_at: string;
  expires_at?: string;
  last_used_at?: string;
}

interface ModelItem {
  id: string;
  display_name: string;
  description: string;
  capabilities: string[];
  availability: string;
  pricing_tier: string;
  version?: string;
  access_requirements?: string;
}

interface CapabilityItem {
  id: string;
  name: string;
  category: string;
  description: string;
  status: 'AVAILABLE' | 'PREVIEW' | 'COMING SOON' | 'NOT CONFIGURED';
  supported_models: string[];
  provider_status: string;
}

interface UsageData {
  user_id: string;
  tier: string;
  tokens_prompt: number;
  tokens_completion: number;
  requests_today: number;
  daily_quota: number;
  rate_limit_rpm: number;
  period_start: string;
  period_end: string;
}

interface UserProfile {
  user_id: string;
  email: string;
  name: string;
  tier: string;
}

const DEFAULT_AURIX_MODELS: ModelItem[] = [
  { id: 'aurix-origin', display_name: 'AURIX ORIGIN', description: 'Foundational master reasoning, conversational turn-taking, and systems architecture.', capabilities: ['chat', 'reasoning', 'document_generation'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-nova', display_name: 'AURIX NOVA', description: 'Ultra-fast low-latency real-time inference optimized for autocomplete and edge agents.', capabilities: ['chat', 'fast_inference'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-quanta', display_name: 'AURIX QUANTA', description: 'Mathematical logic, formal verification, constraint solving, and deductive causal proofs.', capabilities: ['chat', 'reasoning', 'math_logic'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-spectra', display_name: 'AURIX SPECTRA', description: 'Multimodal perception, UI coordinate grounding, screen analysis, and architectural diagrams.', capabilities: ['chat', 'vision', 'reasoning'], availability: 'PREVIEW', pricing_tier: 'Developer Tier' },
  { id: 'aurix-vector', display_name: 'AURIX VECTOR', description: 'Software engineering, AST transformations, automated test suites, and bug remediation.', capabilities: ['chat', 'code_generation', 'code_debugging'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-genesis', display_name: 'AURIX GENESIS', description: 'Dynamic agent factory, role prompt compilation, and multi-step task DAG synthesis.', capabilities: ['chat', 'dynamic_agents'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-synapse', display_name: 'AURIX SYNAPSE', description: 'Multi-agent swarm consensus, coordination protocol, and p2p network routing.', capabilities: ['chat', 'swarm_consensus'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-entropy', display_name: 'AURIX ENTROPY', description: 'Complex-system analysis, scientific discovery, hypothesis exploration, and simulation synthesis.', capabilities: ['chat', 'scientific_research'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-epoch', display_name: 'AURIX EPOCH', description: 'Long-context episodic memory, 1M+ token context recall, and deep historical synthesis.', capabilities: ['chat', 'long_context'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-apex', display_name: 'AURIX APEX', description: 'Frontier orchestrator, general cognitive master, and civilizational multi-domain synthesis.', capabilities: ['chat', 'reasoning', 'frontier_orchestration'], availability: 'AVAILABLE', pricing_tier: 'Developer Tier' },
  { id: 'aurix-neurolearn', display_name: 'AURIX NEUROLEARN', description: 'Data-efficient meta-learning, offline adaptation, and continuous alignment tuning.', capabilities: ['chat', 'offline_adaptation'], availability: 'PREVIEW', pricing_tier: 'Developer Tier' },
];

export const ApiPlatform: React.FC = () => {
  // Navigation View: 'showcase' (Public Landing Showcase), 'console' (Developer Console), or 'docs' (Dedicated Documentation)
  const [viewMode, setViewMode] = useState<'showcase' | 'console' | 'docs'>('showcase');
  const [consoleTab, setConsoleTab] = useState<'keys' | 'models' | 'usage' | 'playground'>('keys');

  // Authentication State
  const [sessionToken, setSessionToken] = useState<string | null>(() => {
    return localStorage.getItem('aurix_dev_session_token') || null;
  });
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [authEmail, setAuthEmail] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [authName, setAuthName] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);
  const [authLoading, setAuthLoading] = useState(false);

  // Code sample language tab
  const [codeLang, setCodeLang] = useState<'python' | 'node' | 'curl'>('python');
  const [copiedCode, setCopiedCode] = useState(false);

  // API Key Management State
  const [apiKeys, setApiKeys] = useState<ApiKeyItem[]>([]);
  const [newlyCreatedKey, setNewlyCreatedKey] = useState<string | null>(null);
  const [keyNameInput, setKeyNameInput] = useState('');
  const [keyScopesInput, setKeyScopesInput] = useState<string[]>(['model:chat', 'model:reasoning']);
  const [isGeneratingKey, setIsGeneratingKey] = useState(false);
  const [copiedSecret, setCopiedSecret] = useState(false);

  // Models & Capabilities State
  const [models, setModels] = useState<ModelItem[]>(DEFAULT_AURIX_MODELS);
  const [capabilities, setCapabilities] = useState<CapabilityItem[]>([]);
  const [usage, setUsage] = useState<UsageData | null>(null);
  const [loadingData, setLoadingData] = useState(false);

  // Playground State
  const [playgroundModel, setPlaygroundModel] = useState('aurix-origin');
  const [playgroundPrompt, setPlaygroundPrompt] = useState('Explain artificial intelligence and its architectural foundations.');
  const [playgroundTemperature, setPlaygroundTemperature] = useState(0.7);
  const [playgroundLoading, setPlaygroundLoading] = useState(false);
  const [playgroundResponse, setPlaygroundResponse] = useState<any>(null);
  const [playgroundLatency, setPlaygroundLatency] = useState<number | null>(null);

  // Load User Profile on mount or sessionToken change
  useEffect(() => {
    if (!sessionToken) {
      setUserProfile(null);
      setApiKeys([]);
      setUsage(null);
      return;
    }

    const fetchProfile = async () => {
      try {
        const resp = await fetch('http://localhost:8000/v1/auth/me', {
          headers: { Authorization: `Bearer ${sessionToken}` },
        });
        if (resp.ok) {
          const profile = await resp.json();
          setUserProfile(profile);
        } else if (resp.status === 401) {
          // Token expired or invalid
          handleLogout();
        }
      } catch (err) {
        console.warn('Failed to verify session:', err);
      }
    };

    fetchProfile();
  }, [sessionToken]);

  // Fetch Public & Authenticated Backend Data
  const fetchBackendData = async () => {
    setLoadingData(true);
    try {
      // 1. Fetch capabilities (public)
      const capResp = await fetch('http://localhost:8000/v1/capabilities');
      if (capResp.ok) {
        const capData = await capResp.json();
        setCapabilities(capData.data || []);
      }

      // 2. Fetch models (public)
      const modelsResp = await fetch('http://localhost:8000/v1/models');
      if (modelsResp.ok) {
        const mData = await modelsResp.json();
        setModels(mData.data || []);
      }

      // 3. Fetch API keys (strictly authenticated)
      if (sessionToken) {
        const keysResp = await fetch('http://localhost:8000/v1/api-keys', {
          headers: { Authorization: `Bearer ${sessionToken}` },
        });
        if (keysResp.status === 401) {
          setSessionToken(null);
          setUserProfile(null);
          localStorage.removeItem('aurix_dev_session_token');
        } else if (keysResp.ok) {
          const kData = await keysResp.json();
          setApiKeys(kData || []);
        }

        // 4. Fetch usage telemetry
        const uResp = await fetch('http://localhost:8000/v1/usage', {
          headers: { Authorization: `Bearer ${sessionToken}` },
        });
        if (uResp.ok) {
          const uData = await uResp.json();
          setUsage(uData);
        }
      }
    } catch (e) {
      console.warn('Backend API connection note:', e);
    } finally {
      setLoadingData(false);
    }
  };

  useEffect(() => {
    fetchBackendData();
  }, [sessionToken]);

  // Handle Login / Registration
  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    setAuthLoading(true);

    const endpoint = authMode === 'login' ? '/v1/auth/login' : '/v1/auth/register';
    const payload = authMode === 'login'
      ? { email: authEmail, password: authPassword }
      : { email: authEmail, password: authPassword, name: authName || authEmail.split('@')[0] };

    try {
      const resp = await fetch(`http://localhost:8000${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      const data = await resp.json();
      if (resp.ok) {
        const token = data.session_token;
        setSessionToken(token);
        localStorage.setItem('aurix_dev_session_token', token);
        setUserProfile({
          user_id: data.user_id,
          email: data.email,
          name: data.name,
          tier: data.tier,
        });
        setShowAuthModal(false);
        setAuthEmail('');
        setAuthPassword('');
        setAuthName('');
        setViewMode('console');
        setConsoleTab('keys');
      } else {
        setAuthError(data.detail?.error?.message || data.detail || 'Authentication failed. Please verify credentials.');
      }
    } catch (err) {
      setAuthError('Unable to connect to AURIX API Gateway at http://localhost:8000.');
    } finally {
      setAuthLoading(false);
    }
  };

  // Handle Logout
  const handleLogout = async () => {
    if (sessionToken) {
      try {
        await fetch('http://localhost:8000/v1/auth/logout', {
          method: 'POST',
          headers: { Authorization: `Bearer ${sessionToken}` },
        });
      } catch (e) {
        // Ignored
      }
    }
    setSessionToken(null);
    setUserProfile(null);
    setApiKeys([]);
    setUsage(null);
    setNewlyCreatedKey(null);
    localStorage.removeItem('aurix_dev_session_token');
    setViewMode('showcase');
  };

  // Handle Generating a New Real API Key (Authenticated)
  const handleCreateApiKey = async () => {
    if (!sessionToken) {
      setAuthMode('login');
      setShowAuthModal(true);
      return;
    }

    setIsGeneratingKey(true);
    try {
      const resp = await fetch('http://localhost:8000/v1/api-keys', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${sessionToken}`,
        },
        body: JSON.stringify({
          name: keyNameInput.trim() || 'Default Developer Key',
          scopes: keyScopesInput,
          rate_limit_rpm: 60,
        }),
      });

      if (resp.status === 401) {
        setSessionToken(null);
        setUserProfile(null);
        localStorage.removeItem('aurix_dev_session_token');
        setAuthMode('login');
        setShowAuthModal(true);
        alert('Authentication required or session expired. Please sign in to create an API key.');
        return;
      }

      if (resp.ok) {
        const data = await resp.json();
        setNewlyCreatedKey(data.api_key);
        setKeyNameInput('');
        fetchBackendData();
      } else {
        const err = await resp.json();
        alert(err.detail?.error?.message || 'Failed to generate key.');
      }
    } catch (e) {
      alert('Network error while generating API key.');
    } finally {
      setIsGeneratingKey(false);
    }
  };

  // Handle Revoking an API Key (Authenticated)
  const handleRevokeApiKey = async (keyId: string) => {
    if (!sessionToken) return;
    if (!confirm('Are you sure you want to revoke this API key? Applications using this credential will immediately receive HTTP 401 Unauthorized.')) {
      return;
    }
    try {
      const resp = await fetch(`http://localhost:8000/v1/api-keys/${keyId}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${sessionToken}` },
      });
      if (resp.ok) {
        fetchBackendData();
      } else {
        alert('Could not revoke key. Verify your session.');
      }
    } catch (e) {
      alert('Network error while revoking key.');
    }
  };

  // Execute Playground Call
  const handleRunPlayground = async () => {
    setPlaygroundLoading(true);
    setPlaygroundResponse(null);
    setPlaygroundLatency(null);
    const start = performance.now();

    // Use session token or active key
    const authHeader = newlyCreatedKey
      ? `Bearer ${newlyCreatedKey}`
      : sessionToken
      ? `Bearer ${sessionToken}`
      : 'Bearer aurix_sk_live_unauthenticated';

    try {
      const resp = await fetch('http://localhost:8000/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: authHeader,
        },
        body: JSON.stringify({
          model: playgroundModel,
          messages: [{ role: 'user', content: playgroundPrompt }],
          temperature: playgroundTemperature,
        }),
      });

      const elapsed = Math.round(performance.now() - start);
      setPlaygroundLatency(elapsed);

      const data = await resp.json();
      setPlaygroundResponse(data);
      if (sessionToken) {
        fetchBackendData();
      }
    } catch (e: any) {
      setPlaygroundResponse({
        error: {
          message: 'Failed to communicate with AURIX V1 API at http://localhost:8000/v1/chat/completions.',
        },
      });
    } finally {
      setPlaygroundLoading(false);
    }
  };

  // Canonical Code Snippets using illustrative placeholders (Section 11)
  const pythonSnippet = `from openai import OpenAI

# Initialize client using OpenAI SDK compatibility
client = OpenAI(
    base_url="https://api.aurix.ai/v1",
    api_key="YOUR_AURIX_API_KEY"
)

# Execute reasoning completion with verified model
response = client.chat.completions.create(
    model="aurix-origin",
    messages=[
        {"role": "system", "content": "You are AURIX, a frontier cognitive intelligence."},
        {"role": "user", "content": "Explain artificial intelligence."}
    ],
    temperature=0.7
)

print(response.choices[0].message.content)`;

  const nodeSnippet = `import OpenAI from 'openai';

// Standard OpenAI SDK integration with AURIX V1 Gateway
const client = new OpenAI({
  baseURL: 'https://api.aurix.ai/v1',
  apiKey: 'YOUR_AURIX_API_KEY',
});

async function main() {
  const completion = await client.chat.completions.create({
    model: 'aurix-origin',
    messages: [
      { role: 'user', content: 'Explain artificial intelligence.' }
    ],
  });

  console.log(completion.choices[0].message.content);
}

main();`;

  const curlSnippet = `curl https://api.aurix.ai/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_AURIX_API_KEY" \\
  -d '{
    "model": "aurix-origin",
    "messages": [
      {
        "role": "user",
        "content": "Explain artificial intelligence."
      }
    ]
  }'`;

  // Status badge helper
  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'AVAILABLE':
        return (
          <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 8px', borderRadius: '4px', background: 'rgba(5, 150, 105, 0.1)', color: '#059669', border: '1px solid rgba(5, 150, 105, 0.25)', fontFamily: 'var(--font-mono)' }}>
            AVAILABLE
          </span>
        );
      case 'PREVIEW':
        return (
          <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 8px', borderRadius: '4px', background: 'rgba(2, 132, 199, 0.1)', color: '#0284c7', border: '1px solid rgba(2, 132, 199, 0.25)', fontFamily: 'var(--font-mono)' }}>
            PREVIEW
          </span>
        );
      case 'COMING SOON':
        return (
          <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 8px', borderRadius: '4px', background: 'rgba(197, 155, 39, 0.1)', color: '#c59b27', border: '1px solid rgba(197, 155, 39, 0.25)', fontFamily: 'var(--font-mono)' }}>
            COMING SOON
          </span>
        );
      default:
        return (
          <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 8px', borderRadius: '4px', background: 'rgba(100, 116, 139, 0.1)', color: '#64748b', border: '1px solid rgba(100, 116, 139, 0.2)', fontFamily: 'var(--font-mono)' }}>
            NOT CONFIGURED
          </span>
        );
    }
  };

  return (
    <div id="api" style={{ minHeight: '100vh', background: 'var(--bg-primary, #fbfbf9)', color: 'var(--text-primary, #0f172a)' }}>
      {/* Sub-Header & Console Mode Switcher */}
      <div
        style={{
          borderBottom: '1px solid var(--border-silk)',
          background: 'rgba(251, 251, 249, 0.95)',
          backdropFilter: 'blur(16px)',
          padding: '10px 32px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          position: 'sticky',
          top: 64,
          zIndex: 70,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Terminal size={15} color="#0284c7" />
            <span style={{ fontSize: '13px', fontWeight: 700, fontFamily: 'var(--font-mono, monospace)', letterSpacing: '0.04em' }}>
              AURIX API & PRICING PLATFORM
            </span>
          </div>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>/</span>
          <span style={{ fontSize: '12px', color: '#059669', fontFamily: 'var(--font-mono, monospace)', fontWeight: 600 }}>
            v1 Sovereign Gateway
          </span>
        </div>

        {/* View Switcher & Auth State */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ display: 'flex', gap: '4px', background: 'rgba(15, 23, 42, 0.04)', padding: '3px', borderRadius: '8px', border: '1px solid var(--border-silk)', flexWrap: 'wrap' }}>
            <button
              onClick={() => {
                setViewMode('showcase');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: 'none',
                background: viewMode === 'showcase' ? '#ffffff' : 'transparent',
                color: viewMode === 'showcase' ? 'var(--text-primary)' : 'var(--text-secondary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: viewMode === 'showcase' ? 'var(--shadow-sm)' : 'none',
                transition: 'all 0.15s ease',
              }}
            >
              Overview
            </button>
            <button
              onClick={() => {
                setViewMode('showcase');
                const el = document.getElementById('subscription-pricing');
                if (el) el.scrollIntoView({ behavior: 'smooth' });
              }}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: 'none',
                background: 'transparent',
                color: 'var(--text-secondary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                transition: 'all 0.15s ease',
              }}
            >
              Plans & Pricing
            </button>
            <button
              onClick={() => {
                setViewMode('showcase');
                const el = document.getElementById('plan-comparison-table');
                if (el) el.scrollIntoView({ behavior: 'smooth' });
              }}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: 'none',
                background: 'transparent',
                color: 'var(--text-secondary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                transition: 'all 0.15s ease',
              }}
            >
              Compare Plans
            </button>
            <button
              onClick={() => {
                setViewMode('docs');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: 'none',
                background: viewMode === 'docs' ? '#ffffff' : 'transparent',
                color: viewMode === 'docs' ? 'var(--text-primary)' : 'var(--text-secondary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: viewMode === 'docs' ? 'var(--shadow-sm)' : 'none',
                transition: 'all 0.15s ease',
              }}
            >
              Documentation
            </button>
            <button
              onClick={() => {
                if (!sessionToken) {
                  setAuthMode('login');
                  setShowAuthModal(true);
                } else {
                  setViewMode('console');
                  setConsoleTab('keys');
                }
              }}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                border: 'none',
                background: viewMode === 'console' ? 'var(--accent-crimson)' : 'transparent',
                color: viewMode === 'console' ? '#ffffff' : 'var(--text-secondary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                transition: 'all 0.15s ease',
              }}
            >
              <Sliders size={12} />
              <span>Developer Console</span>
            </button>
          </div>

          {/* User Profile / Auth Button */}
          {userProfile ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  background: 'rgba(5, 150, 105, 0.08)',
                  border: '1px solid rgba(5, 150, 105, 0.2)',
                  fontSize: '12px',
                  fontFamily: 'var(--font-mono)',
                  color: '#059669',
                }}
              >
                <User size={12} />
                <span>{userProfile.email}</span>
              </div>
              <button
                onClick={handleLogout}
                title="Log out"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                  padding: '6px 10px',
                  borderRadius: '6px',
                  background: 'transparent',
                  border: '1px solid var(--border-silk)',
                  color: 'var(--text-muted)',
                  fontSize: '12px',
                  cursor: 'pointer',
                }}
              >
                <LogOut size={12} />
                <span>Exit</span>
              </button>
            </div>
          ) : (
            <button
              onClick={() => {
                setAuthMode('login');
                setShowAuthModal(true);
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '6px 14px',
                borderRadius: '6px',
                background: '#ffffff',
                border: '1px solid var(--border-silk)',
                color: 'var(--text-primary)',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: 'var(--shadow-sm)',
              }}
            >
              <LogIn size={13} color="var(--accent-astra)" />
              <span>Developer Sign In</span>
            </button>
          )}
        </div>
      </div>

      {/* ========================================================================= */}
      {/* 1. PUBLIC API LANDING PAGE SHOWCASE (Warm Ivory Luxury Aesthetic)        */}
      {/* ========================================================================= */}
      {viewMode === 'showcase' && (
        <div style={{ maxWidth: '1440px', margin: '0 auto', padding: '64px 32px 120px' }}>
          {/* API HERO (Section 10) */}
          <div
            style={{
              textAlign: 'center',
              maxWidth: '860px',
              margin: '0 auto 64px',
              position: 'relative',
            }}
          >
            {/* Subtle radial aura */}
            <div
              style={{
                position: 'absolute',
                top: '-40px',
                left: '50%',
                transform: 'translateX(-50%)',
                width: '600px',
                height: '300px',
                background: 'radial-gradient(circle, rgba(2, 132, 199, 0.08) 0%, rgba(139, 0, 0, 0.05) 50%, transparent 80%)',
                pointerEvents: 'none',
                zIndex: 0,
              }}
            />

            <div style={{ position: 'relative', zIndex: 1 }}>

              <h1
                className="font-bodoni"
                style={{
                  fontSize: '52px',
                  fontWeight: 800,
                  lineHeight: 1.15,
                  letterSpacing: '-0.02em',
                  marginBottom: '20px',
                  color: 'var(--text-primary)',
                }}
              >
                Build with the AURIX API.
              </h1>

              <p
                className="font-tenor"
                style={{
                  fontSize: '18px',
                  lineHeight: 1.6,
                  color: 'var(--text-secondary)',
                  marginBottom: '32px',
                }}
              >
                Build intelligent applications with AURIX models, multimodal capabilities, and autonomous agent workflows.
              </p>

              {/* Action CTAs */}
              <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', flexWrap: 'wrap' }}>
                <button
                  onClick={() => {
                    const el = document.getElementById('subscription-pricing');
                    if (el) el.scrollIntoView({ behavior: 'smooth' });
                  }}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '8px',
                    height: '44px',
                    padding: '0 24px',
                    borderRadius: '8px',
                    background: 'var(--accent-crimson)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: 'none',
                    cursor: 'pointer',
                    boxShadow: '0 4px 14px rgba(139, 0, 0, 0.22)',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <span>Explore Plans</span>
                  <ArrowRight size={15} />
                </button>

                <button
                  onClick={() => {
                    setViewMode('docs');
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                  }}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '8px',
                    height: '44px',
                    padding: '0 22px',
                    borderRadius: '8px',
                    background: '#ffffff',
                    color: 'var(--text-primary)',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: '1px solid var(--border-silk)',
                    boxShadow: 'var(--shadow-sm)',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <BookOpen size={15} />
                  <span>Developer Documentation</span>
                </button>

                <button
                  onClick={() => {
                    if (sessionToken) {
                      setViewMode('console');
                      setConsoleTab('keys');
                    } else {
                      setAuthMode('login');
                      setShowAuthModal(true);
                    }
                  }}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '8px',
                    height: '44px',
                    padding: '0 20px',
                    borderRadius: '8px',
                    background: 'transparent',
                    color: 'var(--text-secondary)',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: '1px solid var(--border-silk)',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <LogIn size={15} />
                  <span>Developer Sign In</span>
                </button>
              </div>
            </div>
          </div>

          {/* COMPLETE 9-PLAN SUBSCRIPTION PRICING & DETAILED COMPARISON EXPERIENCE */}
          <SubscriptionPricingSection
            sessionToken={sessionToken}
            userProfile={userProfile}
            onOpenAuth={(mode) => {
              setAuthMode(mode);
              setShowAuthModal(true);
            }}
            onNavigateToConsole={(tab) => {
              if (tab === 'docs') {
                setViewMode('docs');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              } else {
                setViewMode('console');
                if (tab) setConsoleTab(tab as any);
              }
            }}
          />

          {/* CAPABILITIES REGISTRY (12 Registered Capabilities with Honest Statuses) */}
          <div style={{ marginBottom: '96px' }}>
            <div style={{ textAlign: 'center', maxWidth: '720px', margin: '0 auto 40px' }}>
              <h2
                className="font-bodoni"
                style={{ fontSize: '36px', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '12px' }}
              >
                Platform Capabilities
              </h2>
              <p style={{ fontSize: '15px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                Every capability is mapped directly to actual backend execution runtimes. Statuses accurately reflect platform availability.
              </p>
            </div>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
                gap: '20px',
              }}
            >
              {capabilities.length > 0 ? (
                capabilities.map((cap) => (
                  <div
                    key={cap.id}
                    className="glass-card"
                    style={{
                      padding: '24px',
                      borderRadius: '16px',
                      display: 'flex',
                      flexDirection: 'column',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                        <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                          {cap.category}
                        </span>
                        {getStatusBadge(cap.status)}
                      </div>

                      <h4 style={{ fontSize: '17px', fontWeight: 700, margin: '0 0 8px', color: 'var(--text-primary)' }}>
                        {cap.name}
                      </h4>

                      <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, margin: '0 0 16px' }}>
                        {cap.description}
                      </p>
                    </div>

                    <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '12px', fontSize: '11px', color: 'var(--text-muted)' }}>
                      <strong>Runtime:</strong> {cap.provider_status}
                    </div>
                  </div>
                ))
              ) : (
                <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)', gridColumn: '1 / -1' }}>
                  Loading capability registry...
                </div>
              )}
            </div>
          </div>

          {/* ALL 11 AURIX MODEL FAMILIES (Section 6 - Clean Model Names) */}
          <div style={{ marginBottom: '96px' }}>
            <div style={{ textAlign: 'center', maxWidth: '750px', margin: '0 auto 40px' }}>
              <h2
                className="font-bodoni"
                style={{ fontSize: '36px', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '12px' }}
              >
                AURIX Model Families
              </h2>
              <p style={{ fontSize: '15px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                Eleven planned and operational cognitive architectures available through the unified developer gateway.
              </p>
            </div>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
                gap: '20px',
              }}
            >
              {models.length > 0 ? (
                models.slice(0, 11).map((m) => (
                  <div
                    key={m.id}
                    className="glass-card"
                    style={{
                      padding: '24px',
                      borderRadius: '16px',
                      display: 'flex',
                      flexDirection: 'column',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                        <code style={{ fontSize: '12px', color: 'var(--accent-astra)', fontFamily: 'var(--font-mono, monospace)', fontWeight: 600 }}>
                          {m.id}
                        </code>
                        {getStatusBadge(m.availability)}
                      </div>

                      <h4 style={{ fontSize: '18px', fontWeight: 800, margin: '0 0 8px', color: 'var(--text-primary)' }}>
                        {m.display_name}
                      </h4>

                      <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, margin: '0 0 16px' }}>
                        {m.description}
                      </p>

                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: '16px' }}>
                        {m.capabilities.map((cap, ci) => (
                          <span
                            key={ci}
                            style={{
                              fontSize: '10px',
                              padding: '2px 8px',
                              borderRadius: '4px',
                              background: 'rgba(15, 23, 42, 0.05)',
                              color: 'var(--text-secondary)',
                              fontFamily: 'var(--font-mono, monospace)',
                            }}
                          >
                            {cap}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '11px', color: 'var(--text-muted)' }}>
                      <span>Version: {m.version || '1.0.0'}</span>
                      <span>Access: {m.pricing_tier || 'Developer Tier'}</span>
                    </div>
                  </div>
                ))
              ) : (
                <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)', gridColumn: '1 / -1' }}>
                  Loading model catalog...
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* 2. DEDICATED DEVELOPER DOCUMENTATION (Pure Documentation View)              */}
      {/* ========================================================================= */}
      {viewMode === 'docs' && (
        <div style={{ maxWidth: '1320px', margin: '0 auto', padding: '48px 32px 120px' }}>
          {/* Docs Header */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              marginBottom: '40px',
              borderBottom: '1px solid var(--border-silk)',
              paddingBottom: '28px',
              flexWrap: 'wrap',
              gap: '20px',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                <BookOpen size={16} color="var(--accent-crimson)" />
                <span
                  style={{
                    fontSize: '11px',
                    fontFamily: 'var(--font-mono, monospace)',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                    letterSpacing: '0.08em',
                    color: 'var(--accent-crimson)',
                  }}
                >
                  Developer Documentation & API Specification
                </span>
              </div>
              <h1
                className="font-bodoni"
                style={{ fontSize: '38px', fontWeight: 800, margin: '0 0 10px', color: 'var(--text-primary)' }}
              >
                AURIX API Reference
              </h1>
              <p
                style={{
                  fontSize: '15px',
                  color: 'var(--text-secondary)',
                  margin: 0,
                  maxWidth: '720px',
                  lineHeight: 1.6,
                }}
              >
                Comprehensive HTTP REST specification, OpenAI SDK client compatibility, server-sent streaming reference, and operational guidelines for the AURIX Sovereign Gateway.
              </p>
            </div>

            <div style={{ display: 'flex', gap: '10px', alignItems: 'center', flexWrap: 'wrap' }}>
              <button
                onClick={() => {
                  setViewMode('showcase');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
                style={{
                  padding: '9px 18px',
                  borderRadius: '8px',
                  background: '#ffffff',
                  border: '1px solid var(--border-silk)',
                  color: 'var(--text-primary)',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  boxShadow: 'var(--shadow-sm)',
                }}
              >
                ← Back to Overview
              </button>
              <button
                onClick={() => {
                  if (sessionToken) {
                    setViewMode('console');
                    setConsoleTab('keys');
                  } else {
                    setAuthMode('login');
                    setShowAuthModal(true);
                  }
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '9px 18px',
                  borderRadius: '8px',
                  background: 'var(--accent-astra)',
                  color: '#ffffff',
                  fontSize: '13px',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                  boxShadow: '0 4px 12px rgba(2, 132, 199, 0.25)',
                }}
              >
                <Key size={14} />
                <span>{sessionToken ? 'Manage API Keys' : 'Create API Key'}</span>
              </button>
            </div>
          </div>

          {/* Quick Doc Navigation Anchor Pills */}
          <div
            style={{
              display: 'flex',
              gap: '8px',
              marginBottom: '36px',
              overflowX: 'auto',
              paddingBottom: '4px',
            }}
          >
            {[
              { id: 'gateway-overview', label: '1. Gateway & Base URL' },
              { id: 'auth-reference', label: '2. Authentication' },
              { id: 'endpoints-reference', label: '3. API Endpoints' },
              { id: 'sdk-examples', label: '4. SDK Integration' },
              { id: 'streaming-reference', label: '5. Real-Time Streaming' },
              { id: 'error-codes', label: '6. Status & Errors' },
            ].map((section) => (
              <a
                key={section.id}
                href={`#${section.id}`}
                onClick={(e) => {
                  e.preventDefault();
                  const target = document.getElementById(section.id);
                  if (target) target.scrollIntoView({ behavior: 'smooth' });
                }}
                style={{
                  fontSize: '12px',
                  fontWeight: 600,
                  padding: '6px 14px',
                  borderRadius: '20px',
                  background: '#ffffff',
                  border: '1px solid var(--border-silk)',
                  color: 'var(--text-secondary)',
                  textDecoration: 'none',
                  whiteSpace: 'nowrap',
                  boxShadow: 'var(--shadow-sm)',
                }}
              >
                {section.label}
              </a>
            ))}
          </div>

          {/* SECTION 1: Base URL & Architecture */}
          <div id="gateway-overview" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '28px' }}>
            <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: '0 0 12px', color: 'var(--text-primary)' }}>
              1. Gateway & Base URL
            </h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '20px' }}>
              All AURIX API requests are dispatched against sovereign endpoints. The service conforms to OpenAI API specifications, allowing standard OpenAI SDK clients in any language to interact with AURIX models simply by updating the <code>baseURL</code> and supplying your AURIX API key.
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
              <div style={{ padding: '16px 20px', borderRadius: '10px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#059669', textTransform: 'uppercase' }}>Production Gateway</span>
                <div style={{ fontSize: '14px', fontWeight: 600, fontFamily: 'var(--font-mono)', color: 'var(--text-primary)', marginTop: '4px' }}>
                  https://api.aurix.ai/v1
                </div>
              </div>
              <div style={{ padding: '16px 20px', borderRadius: '10px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#0284c7', textTransform: 'uppercase' }}>Local Development Gateway</span>
                <div style={{ fontSize: '14px', fontWeight: 600, fontFamily: 'var(--font-mono)', color: 'var(--text-primary)', marginTop: '4px' }}>
                  http://localhost:8000/v1
                </div>
              </div>
            </div>
          </div>

          {/* SECTION 2: Authentication */}
          <div id="auth-reference" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '28px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', flexWrap: 'wrap', gap: '12px' }}>
              <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: 0, color: 'var(--text-primary)' }}>
                2. Authentication & API Keys
              </h3>
              <button
                onClick={() => {
                  if (sessionToken) {
                    setViewMode('console');
                    setConsoleTab('keys');
                  } else {
                    setAuthMode('login');
                    setShowAuthModal(true);
                  }
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '6px 14px',
                  borderRadius: '6px',
                  background: 'var(--accent-crimson)',
                  color: '#ffffff',
                  fontSize: '12px',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                }}
              >
                <Key size={13} />
                <span>Create API Key</span>
              </button>
            </div>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '20px' }}>
              Authenticate all requests to the AURIX V1 Gateway using standard HTTP Bearer token headers. Secret API keys begin with the prefix <code>aurix_live_</code>. Never share your secret keys in public client applications or unencrypted client-side code repositories.
            </p>

            <div
              style={{
                background: '#090d13',
                borderRadius: '10px',
                padding: '16px 20px',
                fontFamily: 'var(--font-mono)',
                fontSize: '13px',
                color: '#e6edf3',
                marginBottom: '16px',
              }}
            >
              Authorization: Bearer aurix_live_your_secret_key_here
            </div>

            <div style={{ padding: '16px 20px', borderRadius: '10px', background: 'rgba(2, 132, 199, 0.05)', border: '1px solid rgba(2, 132, 199, 0.2)', display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
              <ShieldCheck size={20} color="#0284c7" style={{ flexShrink: 0, marginTop: '2px' }} />
              <div style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                <strong style={{ color: 'var(--text-primary)' }}>Cryptographic Zero-Knowledge Storage:</strong> Plaintext secret keys are revealed strictly once upon creation. AURIX hashes all active keys using SHA-256 before committing them to persistent ledger storage.
              </div>
            </div>
          </div>

          {/* SECTION 3: Endpoints Specification */}
          <div id="endpoints-reference" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '28px' }}>
            <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: '0 0 12px', color: 'var(--text-primary)' }}>
              3. API Endpoints Specification
            </h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '24px' }}>
              The following endpoints are served by the AURIX Sovereign API Gateway:
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* Endpoint 1 */}
              <div style={{ padding: '20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: '#0284c7', color: '#fff' }}>POST</span>
                    <code style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)' }}>/v1/chat/completions</code>
                  </div>
                  <span style={{ fontSize: '12px', color: '#059669', fontWeight: 600, fontFamily: 'var(--font-mono)' }}>Authenticated (Bearer Token)</span>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: '0 0 12px', lineHeight: 1.5 }}>
                  Executes structured chat completions, multi-turn reasoning, and multimodal token generation. Fully compatible with OpenAI chat completion request payloads. Supports real-time Server-Sent Events (SSE) when <code>stream: true</code>.
                </p>
                <div style={{ background: 'rgba(15, 23, 42, 0.02)', padding: '12px 16px', borderRadius: '8px', border: '1px solid var(--border-silk)', fontSize: '12px', fontFamily: 'var(--font-mono)' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Key Parameters: </span>
                  <code>model</code> (string, required), <code>messages</code> (array, required), <code>temperature</code> (float, default 0.7), <code>stream</code> (bool, default false), <code>max_tokens</code> (int)
                </div>
              </div>

              {/* Endpoint 2 */}
              <div style={{ padding: '20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: '#059669', color: '#fff' }}>GET</span>
                    <code style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)' }}>/v1/models</code>
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Public / Authenticated</span>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
                  Returns a list of all deployed foundation models (<code>aurix-origin</code>, <code>aurix-deepcore</code>, <code>aurix-nexus</code>, <code>aurix-vision</code>, <code>aurix-apex</code>, <code>aurix-neurolearn</code>) alongside capability flags, latency metrics, and availability statuses.
                </p>
              </div>

              {/* Endpoint 3 */}
              <div style={{ padding: '20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: '#059669', color: '#fff' }}>GET</span>
                    <code style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)' }}>/v1/plans</code>
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Public</span>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
                  Returns real-time pricing plans, token limits, concurrency rules, overage pricing, and model access tiers directly from the backend pricing engine.
                </p>
              </div>

              {/* Endpoint 4 */}
              <div style={{ padding: '20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: '#059669', color: '#fff' }}>GET</span>
                    <code style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)' }}>/v1/capabilities</code>
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Public</span>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
                  Lists all registered system capabilities across Code Synthesis, Tool Calling, Vision Processing, Long Context Ingestion, and Multimodal Reasoning.
                </p>
              </div>

              {/* Endpoint 5 */}
              <div style={{ padding: '20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: '#0284c7', color: '#fff' }}>POST</span>
                    <code style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)' }}>/v1/api-keys</code>
                  </div>
                  <span style={{ fontSize: '12px', color: '#059669', fontWeight: 600, fontFamily: 'var(--font-mono)' }}>Strictly Authenticated</span>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
                  Generates a new production API key for the authenticated developer account. Returns the plaintext secret key once with assigned permission scopes and rate limit configs.
                </p>
              </div>
            </div>
          </div>

          {/* SECTION 4: SDK Integration Examples */}
          <div id="sdk-examples" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '28px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', flexWrap: 'wrap', gap: '12px' }}>
              <div>
                <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
                  4. SDK Client Integration Examples
                </h3>
                <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
                  Drop-in replacement for OpenAI SDK in Python, TypeScript / Node.js, and raw cURL.
                </p>
              </div>
              <div style={{ display: 'flex', gap: '6px' }}>
                <button
                  onClick={() => setCodeLang('python')}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '6px',
                    border: 'none',
                    background: codeLang === 'python' ? 'var(--accent-crimson)' : 'rgba(15, 23, 42, 0.05)',
                    color: codeLang === 'python' ? '#ffffff' : 'var(--text-secondary)',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Python
                </button>
                <button
                  onClick={() => setCodeLang('node')}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '6px',
                    border: 'none',
                    background: codeLang === 'node' ? 'var(--accent-crimson)' : 'rgba(15, 23, 42, 0.05)',
                    color: codeLang === 'node' ? '#ffffff' : 'var(--text-secondary)',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  TypeScript / Node
                </button>
                <button
                  onClick={() => setCodeLang('curl')}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '6px',
                    border: 'none',
                    background: codeLang === 'curl' ? 'var(--accent-crimson)' : 'rgba(15, 23, 42, 0.05)',
                    color: codeLang === 'curl' ? '#ffffff' : 'var(--text-secondary)',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  cURL
                </button>
                <button
                  onClick={() => {
                    const text = codeLang === 'python' ? pythonSnippet : codeLang === 'node' ? nodeSnippet : curlSnippet;
                    navigator.clipboard.writeText(text);
                    setCopiedCode(true);
                    setTimeout(() => setCopiedCode(false), 2000);
                  }}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    padding: '6px 14px',
                    borderRadius: '6px',
                    background: '#ffffff',
                    border: '1px solid var(--border-silk)',
                    color: copiedCode ? '#059669' : 'var(--text-primary)',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  {copiedCode ? <Check size={12} /> : <Copy size={12} />}
                  <span>{copiedCode ? 'Copied' : 'Copy Code'}</span>
                </button>
              </div>
            </div>

            <div
              style={{
                background: '#090d13',
                borderRadius: '12px',
                padding: '24px',
                overflowX: 'auto',
                fontFamily: 'var(--font-mono, monospace)',
                fontSize: '13px',
                lineHeight: 1.6,
                color: '#e6edf3',
              }}
            >
              <pre style={{ margin: 0 }}>
                <code>{codeLang === 'python' ? pythonSnippet : codeLang === 'node' ? nodeSnippet : curlSnippet}</code>
              </pre>
            </div>
          </div>

          {/* SECTION 5: Real-Time Streaming */}
          <div id="streaming-reference" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '28px' }}>
            <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: '0 0 12px', color: 'var(--text-primary)' }}>
              5. Real-Time Streaming (Server-Sent Events)
            </h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '20px' }}>
              AURIX streams tokens dynamically as inference takes place. When setting <code>stream: true</code> on <code>/v1/chat/completions</code>, chunks are formatted as SSE data frames and terminated with <code>data: [DONE]</code>:
            </p>
            <div
              style={{
                background: '#090d13',
                borderRadius: '10px',
                padding: '16px 20px',
                fontFamily: 'var(--font-mono)',
                fontSize: '12px',
                lineHeight: 1.6,
                color: '#94a3b8',
                overflowX: 'auto',
              }}
            >
              <div>data: {"{"}"id":"chatcmpl-101","object":"chat.completion.chunk","choices":[{"{"}"index":0,"delta":{"{"}"content":"Artificial"{"}"}{"}"}]{"}"}</div>
              <div>data: {"{"}"id":"chatcmpl-101","object":"chat.completion.chunk","choices":[{"{"}"index":0,"delta":{"{"}"content":" intelligence"{"}"}{"}"}]{"}"}</div>
              <div style={{ color: '#059669' }}>data: [DONE]</div>
            </div>
          </div>

          {/* SECTION 6: Error Codes & Rate Limits */}
          <div id="error-codes" className="glass-card" style={{ padding: '32px', borderRadius: '16px', marginBottom: '40px' }}>
            <h3 className="font-bodoni" style={{ fontSize: '22px', fontWeight: 800, margin: '0 0 12px', color: 'var(--text-primary)' }}>
              6. Status Codes & Error Handling
            </h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '20px' }}>
              AURIX returns standard HTTP status codes along with descriptive JSON error envelopes:
            </p>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '13px' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)', color: 'var(--text-muted)', fontSize: '11px', fontFamily: 'var(--font-mono)' }}>
                    <th style={{ padding: '10px 16px' }}>CODE</th>
                    <th style={{ padding: '10px 16px' }}>MEANING</th>
                    <th style={{ padding: '10px 16px' }}>DESCRIPTION</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)' }}>
                    <td style={{ padding: '12px 16px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#059669' }}>200 OK</td>
                    <td style={{ padding: '12px 16px', fontWeight: 600 }}>Success</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-secondary)' }}>The request was processed successfully.</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)' }}>
                    <td style={{ padding: '12px 16px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#c59b27' }}>400 Bad Request</td>
                    <td style={{ padding: '12px 16px', fontWeight: 600 }}>Invalid Input</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-secondary)' }}>Malformed request body, missing model identifier, or schema validation error.</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)' }}>
                    <td style={{ padding: '12px 16px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent-crimson)' }}>401 Unauthorized</td>
                    <td style={{ padding: '12px 16px', fontWeight: 600 }}>Auth Missing</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-secondary)' }}>No API key supplied or invalid Bearer token provided in header.</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)' }}>
                    <td style={{ padding: '12px 16px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent-crimson)' }}>403 Forbidden</td>
                    <td style={{ padding: '12px 16px', fontWeight: 600 }}>Scope Insufficient</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-secondary)' }}>The API key does not have required scope entitlements for this endpoint or tier.</td>
                  </tr>
                  <tr style={{ borderBottom: '1px solid var(--border-silk)' }}>
                    <td style={{ padding: '12px 16px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: '#0284c7' }}>429 Too Many Requests</td>
                    <td style={{ padding: '12px 16px', fontWeight: 600 }}>Rate Limit Exceeded</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-secondary)' }}>RPM (Requests Per Minute) or monthly token quota exhausted for the current subscription plan.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* Bottom Action Card */}
          <div
            className="glass-card"
            style={{
              padding: '40px 32px',
              borderRadius: '20px',
              textAlign: 'center',
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(247, 245, 240, 0.95))',
              border: '1px solid var(--border-silk)',
              boxShadow: 'var(--shadow-md)',
            }}
          >
            <h3 className="font-bodoni" style={{ fontSize: '26px', fontWeight: 800, margin: '0 0 10px', color: 'var(--text-primary)' }}>
              Ready to Integrate AURIX API?
            </h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', maxWidth: '560px', margin: '0 auto 24px', lineHeight: 1.6 }}>
              Sign in with your developer account to generate API keys, configure custom rate quotas, and test inferences in the live playground.
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', flexWrap: 'wrap' }}>
              <button
                onClick={() => {
                  if (sessionToken) {
                    setViewMode('console');
                    setConsoleTab('keys');
                  } else {
                    setAuthMode('login');
                    setShowAuthModal(true);
                  }
                }}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  height: '42px',
                  padding: '0 24px',
                  borderRadius: '8px',
                  background: 'var(--accent-crimson)',
                  color: '#ffffff',
                  fontWeight: 600,
                  fontSize: '14px',
                  border: 'none',
                  cursor: 'pointer',
                  boxShadow: '0 4px 14px rgba(139, 0, 0, 0.22)',
                }}
              >
                <Key size={15} />
                <span>{sessionToken ? 'Access Developer Console' : 'Sign In to Create API Key'}</span>
              </button>
              <button
                onClick={() => {
                  setViewMode('showcase');
                  const el = document.getElementById('subscription-pricing');
                  if (el) el.scrollIntoView({ behavior: 'smooth' });
                }}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  height: '42px',
                  padding: '0 20px',
                  borderRadius: '8px',
                  background: '#ffffff',
                  color: 'var(--text-primary)',
                  fontWeight: 600,
                  fontSize: '14px',
                  border: '1px solid var(--border-silk)',
                  cursor: 'pointer',
                }}
              >
                <span>Explore Plans & Pricing</span>
                <ArrowRight size={15} />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* 3. AUTHENTICATED DEVELOPER CONSOLE (Guarded Dashboard)                    */}
      {/* ========================================================================= */}
      {viewMode === 'console' && (
        <div style={{ maxWidth: '1440px', margin: '0 auto', padding: '40px 32px 100px' }}>
          {/* Header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px', flexWrap: 'wrap', gap: '16px' }}>
            <div>
              <h1 className="font-bodoni" style={{ fontSize: '32px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
                Developer Console
              </h1>
              <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
                Manage API keys, inspect eligible foundation models, monitor token quotas, and test live completions.
              </p>
            </div>

            <div style={{ display: 'flex', gap: '10px' }}>
              <button
                onClick={fetchBackendData}
                disabled={loadingData}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '8px 16px',
                  borderRadius: '8px',
                  background: '#ffffff',
                  border: '1px solid var(--border-silk)',
                  color: 'var(--text-primary)',
                  fontSize: '12px',
                  cursor: loadingData ? 'not-allowed' : 'pointer',
                  boxShadow: 'var(--shadow-sm)',
                }}
              >
                <RefreshCw size={13} className={loadingData ? 'animate-spin' : ''} />
                <span>{loadingData ? 'Syncing...' : 'Sync Data'}</span>
              </button>
            </div>
          </div>

          {/* Console Sub-Navigation Tabs */}
          <div
            style={{
              display: 'flex',
              gap: '8px',
              borderBottom: '1px solid var(--border-silk)',
              paddingBottom: '12px',
              marginBottom: '32px',
              overflowX: 'auto',
            }}
          >
            {[
              { id: 'keys', label: 'API Keys', icon: Key },
              { id: 'models', label: 'Model Catalog', icon: Layers },
              { id: 'usage', label: 'Usage & Quotas', icon: Database },
              { id: 'playground', label: 'Live Playground', icon: Play },
            ].map((tab) => {
              const Icon = tab.icon;
              const isActive = consoleTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setConsoleTab(tab.id as any)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    padding: '8px 18px',
                    borderRadius: '8px',
                    border: 'none',
                    background: isActive ? 'var(--accent-astra)' : 'transparent',
                    color: isActive ? '#ffffff' : 'var(--text-secondary)',
                    fontSize: '13px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.15s ease',
                  }}
                >
                  <Icon size={14} />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          {/* TAB 1: API KEYS (Strictly Authenticated Key Management) */}
          {consoleTab === 'keys' && (
            <div>
              {!sessionToken ? (
                <div
                  className="glass-card"
                  style={{
                    padding: '48px 32px',
                    borderRadius: '20px',
                    textAlign: 'center',
                    maxWidth: '560px',
                    margin: '20px auto 40px',
                    boxShadow: 'var(--shadow-md)',
                  }}
                >
                  <div
                    style={{
                      width: '64px',
                      height: '64px',
                      borderRadius: '50%',
                      background: 'rgba(139, 0, 0, 0.08)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      margin: '0 auto 20px',
                    }}
                  >
                    <Key size={28} color="var(--accent-crimson)" />
                  </div>
                  <h3
                    className="font-bodoni"
                    style={{ fontSize: '24px', fontWeight: 800, margin: '0 0 10px', color: 'var(--text-primary)' }}
                  >
                    Developer Sign In Required
                  </h3>
                  <p
                    style={{
                      fontSize: '14px',
                      color: 'var(--text-secondary)',
                      lineHeight: 1.6,
                      margin: '0 0 28px',
                    }}
                  >
                    To generate, inspect, and revoke production API keys, you must be signed in with your verified AURIX developer account.
                  </p>
                  <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', flexWrap: 'wrap' }}>
                    <button
                      onClick={() => {
                        setAuthMode('login');
                        setShowAuthModal(true);
                      }}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '8px',
                        height: '42px',
                        padding: '0 24px',
                        borderRadius: '8px',
                        background: 'var(--accent-crimson)',
                        color: '#ffffff',
                        fontWeight: 600,
                        fontSize: '14px',
                        border: 'none',
                        cursor: 'pointer',
                        boxShadow: '0 4px 14px rgba(139, 0, 0, 0.22)',
                        transition: 'all 0.15s ease',
                      }}
                    >
                      <LogIn size={15} />
                      <span>Sign In to Create API Key</span>
                    </button>
                    <button
                      onClick={() => {
                        setAuthMode('register');
                        setShowAuthModal(true);
                      }}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '8px',
                        height: '42px',
                        padding: '0 20px',
                        borderRadius: '8px',
                        background: '#ffffff',
                        color: 'var(--text-primary)',
                        fontWeight: 600,
                        fontSize: '14px',
                        border: '1px solid var(--border-silk)',
                        cursor: 'pointer',
                        transition: 'all 0.15s ease',
                      }}
                    >
                      <UserPlus size={15} />
                      <span>Create Account</span>
                    </button>
                  </div>
                </div>
              ) : (
                <>
                  {/* Newly Created Secret Key Banner (Shown Strictly Once) */}
              {newlyCreatedKey && (
                <div
                  style={{
                    background: 'rgba(5, 150, 105, 0.08)',
                    border: '1px solid rgba(5, 150, 105, 0.3)',
                    borderRadius: '16px',
                    padding: '24px',
                    marginBottom: '32px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                    <ShieldCheck size={18} color="#059669" />
                    <strong style={{ fontSize: '15px', color: '#059669' }}>
                      API Key Successfully Generated
                    </strong>
                  </div>
                  <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: '0 0 16px', lineHeight: 1.5 }}>
                    Please copy this secret key now. For your security, the plaintext secret is <strong>never stored at rest</strong> and will not be displayed again.
                  </p>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                    <code
                      style={{
                        padding: '10px 16px',
                        background: '#ffffff',
                        border: '1px solid rgba(5, 150, 105, 0.3)',
                        borderRadius: '8px',
                        fontSize: '13px',
                        fontFamily: 'var(--font-mono, monospace)',
                        color: 'var(--text-primary)',
                        flex: '1 1 300px',
                        wordBreak: 'break-all',
                      }}
                    >
                      {newlyCreatedKey}
                    </code>

                    <button
                      onClick={() => {
                        navigator.clipboard.writeText(newlyCreatedKey);
                        setCopiedSecret(true);
                        setTimeout(() => setCopiedSecret(false), 2000);
                      }}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px',
                        padding: '10px 18px',
                        borderRadius: '8px',
                        background: '#059669',
                        color: '#ffffff',
                        fontWeight: 600,
                        fontSize: '13px',
                        border: 'none',
                        cursor: 'pointer',
                      }}
                    >
                      {copiedSecret ? <Check size={14} /> : <Copy size={14} />}
                      <span>{copiedSecret ? 'Copied' : 'Copy Key'}</span>
                    </button>

                    <button
                      onClick={() => setNewlyCreatedKey(null)}
                      style={{
                        padding: '10px 16px',
                        borderRadius: '8px',
                        background: 'transparent',
                        border: '1px solid var(--border-silk)',
                        color: 'var(--text-secondary)',
                        fontSize: '13px',
                        cursor: 'pointer',
                      }}
                    >
                      Dismiss
                    </button>
                  </div>
                </div>
              )}

              {/* Create Key Card */}
              <div
                className="glass-card"
                style={{
                  padding: '28px',
                  borderRadius: '16px',
                  marginBottom: '32px',
                }}
              >
                <h3 style={{ fontSize: '18px', fontWeight: 700, margin: '0 0 8px', color: 'var(--text-primary)' }}>
                  Create New API Key
                </h3>
                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: '0 0 20px' }}>
                  Generate a cryptographically secure key to authenticate requests from your backend services or client applications.
                </p>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '16px', marginBottom: '20px' }}>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px', color: 'var(--text-primary)' }}>
                      Key Name
                    </label>
                    <input
                      type="text"
                      placeholder="e.g. Production Webhook Backend"
                      value={keyNameInput}
                      onChange={(e) => setKeyNameInput(e.target.value)}
                      style={{
                        width: '100%',
                        height: '40px',
                        padding: '0 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        background: '#ffffff',
                        fontSize: '13px',
                        color: 'var(--text-primary)',
                      }}
                    />
                  </div>

                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px', color: 'var(--text-primary)' }}>
                      Permission Scopes
                    </label>
                    <div style={{ display: 'flex', gap: '8px', height: '40px', alignItems: 'center' }}>
                      {['model:chat', 'model:reasoning', 'model:vision'].map((scope) => {
                        const isSelected = keyScopesInput.includes(scope);
                        return (
                          <button
                            type="button"
                            key={scope}
                            onClick={() => {
                              if (isSelected) {
                                setKeyScopesInput(keyScopesInput.filter((s) => s !== scope));
                              } else {
                                setKeyScopesInput([...keyScopesInput, scope]);
                              }
                            }}
                            style={{
                              fontSize: '11px',
                              fontFamily: 'var(--font-mono)',
                              padding: '4px 8px',
                              borderRadius: '4px',
                              background: isSelected ? 'rgba(2, 132, 199, 0.15)' : 'rgba(15, 23, 42, 0.04)',
                              color: isSelected ? '#0284c7' : 'var(--text-muted)',
                              border: isSelected ? '1px solid rgba(2, 132, 199, 0.35)' : '1px solid var(--border-silk)',
                              cursor: 'pointer',
                            }}
                          >
                            {scope}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </div>

                <button
                  onClick={handleCreateApiKey}
                  disabled={isGeneratingKey}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '8px',
                    height: '38px',
                    padding: '0 18px',
                    borderRadius: '8px',
                    background: 'var(--accent-astra)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '13px',
                    border: 'none',
                    cursor: isGeneratingKey ? 'not-allowed' : 'pointer',
                  }}
                >
                  <Key size={14} />
                  <span>{isGeneratingKey ? 'Generating Key...' : 'Create API Key'}</span>
                </button>
              </div>

              {/* Active API Keys Table */}
              <div
                className="glass-card"
                style={{
                  borderRadius: '16px',
                  overflow: 'hidden',
                }}
              >
                <div style={{ padding: '20px 24px', borderBottom: '1px solid var(--border-silk)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h4 style={{ fontSize: '16px', fontWeight: 700, margin: 0, color: 'var(--text-primary)' }}>
                    Your API Keys ({apiKeys.length})
                  </h4>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                    Plaintext keys are hashed at rest with SHA-256
                  </span>
                </div>

                {apiKeys.length > 0 ? (
                  <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '13px' }}>
                      <thead>
                        <tr style={{ background: 'rgba(15, 23, 42, 0.02)', borderBottom: '1px solid var(--border-silk)', color: 'var(--text-muted)', fontSize: '11px', fontFamily: 'var(--font-mono)' }}>
                          <th style={{ padding: '12px 24px' }}>NAME</th>
                          <th style={{ padding: '12px 16px' }}>KEY PREFIX</th>
                          <th style={{ padding: '12px 16px' }}>RATE LIMIT</th>
                          <th style={{ padding: '12px 16px' }}>CREATED</th>
                          <th style={{ padding: '12px 16px' }}>STATUS</th>
                          <th style={{ padding: '12px 24px', textAlign: 'right' }}>ACTION</th>
                        </tr>
                      </thead>
                      <tbody>
                        {apiKeys.map((key) => (
                          <tr key={key.key_id} style={{ borderBottom: '1px solid var(--border-silk)' }}>
                            <td style={{ padding: '16px 24px', fontWeight: 600, color: 'var(--text-primary)' }}>
                              {key.name}
                            </td>
                            <td style={{ padding: '16px 16px' }}>
                              <code style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--accent-astra)' }}>
                                {key.key_prefix}...
                              </code>
                            </td>
                            <td style={{ padding: '16px 16px', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>
                              {key.rate_limit_rpm} RPM
                            </td>
                            <td style={{ padding: '16px 16px', color: 'var(--text-secondary)', fontSize: '12px' }}>
                              {new Date(key.created_at).toLocaleDateString()}
                            </td>
                            <td style={{ padding: '16px 16px' }}>
                              <span
                                style={{
                                  fontSize: '10px',
                                  fontFamily: 'var(--font-mono)',
                                  fontWeight: 700,
                                  padding: '2px 8px',
                                  borderRadius: '4px',
                                  background: key.status === 'active' ? 'rgba(5, 150, 105, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                                  color: key.status === 'active' ? '#059669' : '#ef4444',
                                }}
                              >
                                {key.status.toUpperCase()}
                              </span>
                            </td>
                            <td style={{ padding: '16px 24px', textAlign: 'right' }}>
                              {key.status === 'active' && (
                                <button
                                  onClick={() => handleRevokeApiKey(key.key_id)}
                                  title="Revoke Key"
                                  style={{
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    gap: '4px',
                                    padding: '5px 10px',
                                    borderRadius: '6px',
                                    background: 'rgba(239, 68, 68, 0.08)',
                                    color: '#ef4444',
                                    border: '1px solid rgba(239, 68, 68, 0.2)',
                                    fontSize: '11px',
                                    fontWeight: 600,
                                    cursor: 'pointer',
                                  }}
                                >
                                  <Trash2 size={12} />
                                  <span>Revoke</span>
                                </button>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: '48px 24px', color: 'var(--text-muted)' }}>
                    <Key size={32} style={{ margin: '0 auto 12px', opacity: 0.3 }} />
                    <p style={{ margin: '0 0 6px', fontWeight: 600 }}>No API keys created yet</p>
                    <p style={{ fontSize: '13px', margin: 0 }}>Create your first API key above to start integrating.</p>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}

          {/* TAB 2: MODEL CATALOG */}
          {consoleTab === 'models' && (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
                gap: '20px',
              }}
            >
              {models.map((m) => (
                <div key={m.id} className="glass-card" style={{ padding: '24px', borderRadius: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                    <code style={{ fontSize: '12px', color: 'var(--accent-astra)', fontFamily: 'var(--font-mono)' }}>
                      {m.id}
                    </code>
                    {getStatusBadge(m.availability)}
                  </div>
                  <h4 style={{ fontSize: '18px', fontWeight: 800, margin: '0 0 8px', color: 'var(--text-primary)' }}>
                    {m.display_name}
                  </h4>
                  <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, margin: '0 0 16px' }}>
                    {m.description}
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                    {m.capabilities.map((c, i) => (
                      <span key={i} style={{ fontSize: '10px', padding: '2px 8px', borderRadius: '4px', background: 'rgba(15, 23, 42, 0.05)', color: 'var(--text-secondary)' }}>
                        {c}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* TAB 3: USAGE & TELEMETRY */}
          {consoleTab === 'usage' && (
            <div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '20px', marginBottom: '32px' }}>
                <div className="glass-card" style={{ padding: '24px', borderRadius: '16px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-muted)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>PROMPT TOKENS</span>
                  <div style={{ fontSize: '28px', fontWeight: 800, color: 'var(--text-primary)', margin: '8px 0 4px', fontFamily: 'var(--font-mono)' }}>
                    {usage ? usage.tokens_prompt.toLocaleString() : '0'}
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Recorded in active period</span>
                </div>

                <div className="glass-card" style={{ padding: '24px', borderRadius: '16px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-muted)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>COMPLETION TOKENS</span>
                  <div style={{ fontSize: '28px', fontWeight: 800, color: 'var(--accent-astra)', margin: '8px 0 4px', fontFamily: 'var(--font-mono)' }}>
                    {usage ? usage.tokens_completion.toLocaleString() : '0'}
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Synthesized output</span>
                </div>

                <div className="glass-card" style={{ padding: '24px', borderRadius: '16px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-muted)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>RATE LIMIT</span>
                  <div style={{ fontSize: '28px', fontWeight: 800, color: 'var(--accent-crimson)', margin: '8px 0 4px', fontFamily: 'var(--font-mono)' }}>
                    {usage ? usage.rate_limit_rpm : 60} RPM
                  </div>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Sliding window capacity</span>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: LIVE PLAYGROUND */}
          {consoleTab === 'playground' && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '24px' }}>
              <div className="glass-card" style={{ padding: '24px', borderRadius: '16px' }}>
                <h4 style={{ fontSize: '16px', fontWeight: 700, margin: '0 0 16px', color: 'var(--text-primary)' }}>
                  Request Parameters
                </h4>

                <div style={{ marginBottom: '16px' }}>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>Model</label>
                  <select
                    value={playgroundModel}
                    onChange={(e) => setPlaygroundModel(e.target.value)}
                    style={{
                      width: '100%',
                      height: '38px',
                      padding: '0 12px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      background: '#ffffff',
                      fontSize: '13px',
                    }}
                  >
                    <option value="aurix-origin">AURIX ORIGIN (Master Reasoning)</option>
                    <option value="aurix-nova">AURIX NOVA (Fast Inference)</option>
                    <option value="aurix-quanta">AURIX QUANTA (Math Logic)</option>
                    <option value="aurix-vector">AURIX VECTOR (Coding)</option>
                    <option value="aurix-apex">AURIX APEX (Frontier Cognition)</option>
                  </select>
                </div>

                <div style={{ marginBottom: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                    <label style={{ fontSize: '12px', fontWeight: 600 }}>Temperature</label>
                    <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)' }}>{playgroundTemperature}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.05"
                    value={playgroundTemperature}
                    onChange={(e) => setPlaygroundTemperature(parseFloat(e.target.value))}
                    style={{ width: '100%' }}
                  />
                </div>

                <div style={{ marginBottom: '16px' }}>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>User Prompt</label>
                  <textarea
                    rows={6}
                    value={playgroundPrompt}
                    onChange={(e) => setPlaygroundPrompt(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '12px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      background: '#ffffff',
                      fontSize: '13px',
                      fontFamily: 'var(--font-sans)',
                      lineHeight: 1.5,
                    }}
                  />
                </div>

                <button
                  onClick={handleRunPlayground}
                  disabled={playgroundLoading}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    height: '40px',
                    padding: '0 20px',
                    borderRadius: '8px',
                    background: 'var(--accent-crimson)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '13px',
                    border: 'none',
                    cursor: playgroundLoading ? 'not-allowed' : 'pointer',
                  }}
                >
                  <Play size={14} />
                  <span>{playgroundLoading ? 'Executing Inference...' : 'Send Request'}</span>
                </button>
              </div>

              <div
                style={{
                  background: '#090d13',
                  borderRadius: '16px',
                  padding: '24px',
                  border: '1px solid rgba(255, 255, 255, 0.08)',
                  color: '#e6edf3',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', borderBottom: '1px solid rgba(255, 255, 255, 0.08)', paddingBottom: '12px' }}>
                    <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'rgba(255, 255, 255, 0.6)' }}>
                      RESPONSE PAYLOAD
                    </span>
                    {playgroundLatency && (
                      <span style={{ fontSize: '11px', fontFamily: 'var(--font-mono)', color: '#38bdf8' }}>
                        Latency: {playgroundLatency}ms
                      </span>
                    )}
                  </div>

                  <pre style={{ margin: 0, fontSize: '12px', lineHeight: 1.6, overflowX: 'auto', fontFamily: 'var(--font-mono)' }}>
                    <code>
                      {playgroundLoading
                        ? 'Executing inference via AURIX Cognitive Engine...'
                        : playgroundResponse
                        ? JSON.stringify(playgroundResponse, null, 2)
                        : '// Click Send Request to inspect response'}
                    </code>
                  </pre>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ========================================================================= */}
      {/* 3. DEVELOPER AUTHENTICATION MODAL (Login & Registration)                  */}
      {/* ========================================================================= */}
      {showAuthModal && (
        <div
          onClick={(e) => {
            if (e.target === e.currentTarget) setShowAuthModal(false);
          }}
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(8px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 200,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '440px',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--border-silk)',
              boxShadow: '0 25px 50px -12px rgba(15, 23, 42, 0.25)',
              padding: '36px',
              position: 'relative',
            }}
          >
            <button
              onClick={() => setShowAuthModal(false)}
              style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'transparent',
                border: 'none',
                color: 'var(--text-muted)',
                cursor: 'pointer',
              }}
            >
              <X size={18} />
            </button>

            <div style={{ textAlign: 'center', marginBottom: '24px' }}>
              <div
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '12px',
                  background: 'linear-gradient(135deg, #8b0000 0%, #002147 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontWeight: 800,
                  fontSize: '18px',
                  fontFamily: 'var(--font-didot)',
                  margin: '0 auto 12px',
                }}
              >
                A
              </div>
              <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
                {authMode === 'login' ? 'Developer Sign In' : 'Create Developer Account'}
              </h3>
              <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0 }}>
                Authentication required to generate and manage AURIX API keys.
              </p>
            </div>

            {authError && (
              <div
                style={{
                  padding: '12px 14px',
                  borderRadius: '8px',
                  background: 'rgba(239, 68, 68, 0.08)',
                  border: '1px solid rgba(239, 68, 68, 0.25)',
                  color: '#b91c1c',
                  fontSize: '12px',
                  marginBottom: '20px',
                }}
              >
                {authError}
              </div>
            )}

            <form onSubmit={handleAuthSubmit}>
              {authMode === 'register' && (
                <div style={{ marginBottom: '16px' }}>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px', color: 'var(--text-primary)' }}>
                    Full Name
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="Ada Lovelace"
                    value={authName}
                    onChange={(e) => setAuthName(e.target.value)}
                    style={{
                      width: '100%',
                      height: '42px',
                      padding: '0 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      background: '#fbfbf9',
                      fontSize: '13px',
                      color: 'var(--text-primary)',
                    }}
                  />
                </div>
              )}

              <div style={{ marginBottom: '16px' }}>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px', color: 'var(--text-primary)' }}>
                  Work Email
                </label>
                <input
                  type="email"
                  required
                  placeholder="engineer@company.com"
                  value={authEmail}
                  onChange={(e) => setAuthEmail(e.target.value)}
                  style={{
                    width: '100%',
                    height: '42px',
                    padding: '0 14px',
                    borderRadius: '8px',
                    border: '1px solid var(--border-silk)',
                    background: '#fbfbf9',
                    fontSize: '13px',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              <div style={{ marginBottom: '24px' }}>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px', color: 'var(--text-primary)' }}>
                  Password
                </label>
                <input
                  type="password"
                  required
                  placeholder="••••••••"
                  value={authPassword}
                  onChange={(e) => setAuthPassword(e.target.value)}
                  style={{
                    width: '100%',
                    height: '42px',
                    padding: '0 14px',
                    borderRadius: '8px',
                    border: '1px solid var(--border-silk)',
                    background: '#fbfbf9',
                    fontSize: '13px',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              <button
                type="submit"
                disabled={authLoading}
                style={{
                  width: '100%',
                  height: '42px',
                  borderRadius: '8px',
                  background: 'var(--accent-crimson)',
                  color: '#ffffff',
                  fontWeight: 600,
                  fontSize: '14px',
                  border: 'none',
                  cursor: authLoading ? 'not-allowed' : 'pointer',
                  boxShadow: '0 4px 12px rgba(139, 0, 0, 0.2)',
                  marginBottom: '16px',
                }}
              >
                {authLoading ? 'Verifying...' : authMode === 'login' ? 'Sign In to Console' : 'Register Developer Account'}
              </button>

              <div style={{ textAlign: 'center', fontSize: '12px', color: 'var(--text-secondary)' }}>
                {authMode === 'login' ? (
                  <span>
                    Need an account?{' '}
                    <button
                      type="button"
                      onClick={() => { setAuthMode('register'); setAuthError(null); }}
                      style={{ background: 'transparent', border: 'none', color: 'var(--accent-astra)', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                    >
                      Create Developer Account
                    </button>
                  </span>
                ) : (
                  <span>
                    Already registered?{' '}
                    <button
                      type="button"
                      onClick={() => { setAuthMode('login'); setAuthError(null); }}
                      style={{ background: 'transparent', border: 'none', color: 'var(--accent-astra)', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                    >
                      Sign In
                    </button>
                  </span>
                )}
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
