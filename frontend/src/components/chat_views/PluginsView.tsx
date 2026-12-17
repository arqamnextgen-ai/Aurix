import React, { useState } from 'react';
import {
  Puzzle,
  ShieldCheck,
} from 'lucide-react';

interface PluginIntegration {
  id: string;
  name: string;
  category: string;
  description: string;
  iconBg: string;
  iconText: string;
  connected: boolean;
  scopes: string[];
  lastSync: string;
  authRequired: boolean;
}

interface PluginsViewProps {
  onBackToChat?: () => void;
}

export const PluginsView: React.FC<PluginsViewProps> = ({ onBackToChat }) => {
  const [plugins, setPlugins] = useState<PluginIntegration[]>([
    {
      id: 'github',
      name: 'GitHub Repository Bridge',
      category: 'Developer Tools',
      description: 'Enables AURIX agents to read repositories, inspect pull requests, and commit verified code changes.',
      iconBg: '#24292e',
      iconText: 'GH',
      connected: true,
      scopes: ['repo:read', 'repo:status', 'workflow:read'],
      lastSync: 'Synced 5m ago',
      authRequired: true,
    },
    {
      id: 'canva',
      name: 'Canva Design & Media Export',
      category: 'Creative Studio',
      description: 'Directly compiles generated video keyframes and corporate slide layouts into Canva workspaces.',
      iconBg: '#00c4cc',
      iconText: 'CV',
      connected: false,
      scopes: ['design:create', 'assets:read'],
      lastSync: 'Not connected',
      authRequired: true,
    },
    {
      id: 'google-workspace',
      name: 'Google Workspace & Drive',
      category: 'Enterprise Documents',
      description: 'Ingests Google Docs, Sheets, and Slides into ephemeral reasoning context with zero data retention.',
      iconBg: '#4285f4',
      iconText: 'GW',
      connected: true,
      scopes: ['drive.readonly', 'documents.readonly'],
      lastSync: 'Synced 1h ago',
      authRequired: true,
    },
    {
      id: 'openai-platform',
      name: 'OpenAI SDK Compatibility Gateway',
      category: 'Model Infrastructure',
      description: 'Allows using standard OpenAI SDK clients (Python, Node.js) with AURIX sovereign models.',
      iconBg: '#10a37f',
      iconText: 'OA',
      connected: true,
      scopes: ['v1/chat/completions', 'v1/models'],
      lastSync: 'Active Endpoint',
      authRequired: false,
    },
    {
      id: 'web-search',
      name: 'Live Web Grounding & Fact Engine',
      category: 'Research',
      description: 'Retrieves current factual intelligence from verified news, academic papers, and live web indices.',
      iconBg: '#8b0000',
      iconText: 'WS',
      connected: true,
      scopes: ['web:search', 'citations:verified'],
      lastSync: 'Live',
      authRequired: false,
    },
    {
      id: 'python-sandbox',
      name: 'Isolated Python & C Execution Sandbox',
      category: 'Runtime Sandbox',
      description: 'Containerized execution environment for validating math bounds, running ASTs, and testing scripts.',
      iconBg: '#3776ab',
      iconText: 'PY',
      connected: true,
      scopes: ['exec:ephemeral', 'memory:isolated'],
      lastSync: 'Online',
      authRequired: false,
    },
  ]);

  const toggleConnection = (id: string) => {
    setPlugins((prev) =>
      prev.map((p) =>
        p.id === id
          ? {
              ...p,
              connected: !p.connected,
              lastSync: !p.connected ? 'Just connected' : 'Disconnected',
            }
          : p
      )
    );
  };

  return (
    <div style={{ flex: 1, height: '100%', overflowY: 'auto', background: '#fbfbf9', padding: '32px 40px' }}>
      <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '28px' }}>
          <div>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '4px 10px', borderRadius: '6px', background: 'rgba(139, 0, 0, 0.08)', color: 'var(--accent-crimson)', fontSize: '12px', fontWeight: 700, fontFamily: 'var(--font-mono)', marginBottom: '8px' }}>
              <Puzzle size={14} />
              <span>CONNECTED APPS & PLUGINS</span>
            </div>
            <h1 className="font-bodoni" style={{ fontSize: '32px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
              Integrations & Plugins
            </h1>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Connect third-party developer platforms, creative tools, and enterprise workspaces securely with least-privilege OAuth scopes.
            </p>
          </div>

          {onBackToChat && (
            <button
              onClick={onBackToChat}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '9px 16px',
                borderRadius: '8px',
                background: '#ffffff',
                border: '1px solid var(--border-silk)',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              Back to Chat
            </button>
          )}
        </div>

        {/* Security Banner */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', padding: '16px 20px', borderRadius: '12px', background: '#ffffff', border: '1px solid var(--border-silk)', marginBottom: '28px', boxShadow: 'var(--shadow-sm)' }}>
          <ShieldCheck size={24} color="#16a34a" />
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '2px' }}>
              Zero-Trust Security & Privacy Guarantees
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
              AURIX will never store private authentication secrets in plaintext, train models on your connected files, or execute unauthorized external writes without your explicit approval.
            </div>
          </div>
        </div>

        {/* Plugins Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
          {plugins.map((plugin) => (
            <div
              key={plugin.id}
              className="glass-card"
              style={{
                padding: '24px',
                borderRadius: '16px',
                background: '#ffffff',
                border: '1px solid var(--border-silk)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: plugin.iconBg, color: '#ffffff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: '14px', fontFamily: 'var(--font-mono)' }}>
                      {plugin.iconText}
                    </div>
                    <div>
                      <h3 style={{ fontSize: '15px', fontWeight: 700, margin: 0, color: 'var(--text-primary)' }}>
                        {plugin.name}
                      </h3>
                      <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                        {plugin.category}
                      </span>
                    </div>
                  </div>

                  <span style={{ fontSize: '10px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: plugin.connected ? 'rgba(22, 163, 74, 0.08)' : 'rgba(100, 116, 139, 0.08)', color: plugin.connected ? '#16a34a' : 'var(--text-muted)' }}>
                    {plugin.connected ? 'CONNECTED' : 'DISCONNECTED'}
                  </span>
                </div>

                <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '16px' }}>
                  {plugin.description}
                </p>

                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: '16px' }}>
                  {plugin.scopes.map((scope, sidx) => (
                    <span key={sidx} style={{ fontSize: '10px', fontFamily: 'var(--font-mono)', padding: '2px 6px', borderRadius: '4px', background: '#f1f5f9', color: 'var(--text-secondary)' }}>
                      {scope}
                    </span>
                  ))}
                </div>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: '1px solid var(--border-silk)', paddingTop: '14px' }}>
                <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                  {plugin.lastSync}
                </span>

                <button
                  onClick={() => toggleConnection(plugin.id)}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '6px',
                    border: '1px solid var(--border-silk)',
                    background: plugin.connected ? '#fee2e2' : '#0f172a',
                    color: plugin.connected ? '#dc2626' : '#ffffff',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.15s ease',
                  }}
                >
                  {plugin.connected ? 'Disconnect' : 'Connect'}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
