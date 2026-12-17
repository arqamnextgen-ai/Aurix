import React, { useState } from 'react';
import {
  Folder,
  GitBranch,
  Plus,
  Code2,
  ChevronRight,
} from 'lucide-react';

export interface Project {
  id: string;
  name: string;
  description: string;
  branch: string;
  filesCount: number;
  runtime: string;
  status: 'ACTIVE' | 'BUILDING' | 'STABLE';
  lastUpdated: string;
  tags: string[];
}

interface ProjectsViewProps {
  onSelectProject?: (proj: Project) => void;
  onBackToChat?: () => void;
}

export const ProjectsView: React.FC<ProjectsViewProps> = ({ onSelectProject, onBackToChat }) => {
  const [projects, setProjects] = useState<Project[]>([
    {
      id: 'proj-1',
      name: 'AURIX Cognitive Core & Model Gateway',
      description: 'Unified model routing, multi-language code generation, and zero-trust firewall.',
      branch: 'main',
      filesCount: 142,
      runtime: 'Python 3.10 / FastAPI / Uvicorn',
      status: 'ACTIVE',
      lastUpdated: 'Just now',
      tags: ['FastAPI', 'Zero-Trust', 'Python', 'C'],
    },
    {
      id: 'proj-2',
      name: 'AURIX Professional Video Studio Pro',
      description: 'Cinematic timeline, multi-track audio/video composition, and diffusion rendering.',
      branch: 'feature/timeline-v2',
      filesCount: 86,
      runtime: 'React 18 / Vite / WebGL',
      status: 'STABLE',
      lastUpdated: '12m ago',
      tags: ['Vite', 'TypeScript', 'Video', 'Canvas'],
    },
    {
      id: 'proj-3',
      name: 'Autonomous Agent Swarm Mesh',
      description: 'Distributed p2p consensus, dynamic agent compiler, and autonomous task DAGs.',
      branch: 'swarm/consensus',
      filesCount: 64,
      runtime: 'C++ / Rust / Native Core',
      status: 'ACTIVE',
      lastUpdated: '1h ago',
      tags: ['Autonomous', 'Swarm', 'Rust', 'C++'],
    },
    {
      id: 'proj-4',
      name: 'Sovereign Enterprise Security VPC',
      description: 'Air-gapped deployment architecture, zero data retention, and SAML/OIDC auth.',
      branch: 'release/v1.0-sovereign',
      filesCount: 38,
      runtime: 'Docker / Kubernetes / Terraform',
      status: 'STABLE',
      lastUpdated: '2h ago',
      tags: ['SOC2', 'Enterprise', 'Docker'],
    },
  ]);

  const [showNewModal, setShowNewModal] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');

  const handleCreate = () => {
    if (!newTitle.trim()) return;
    const newProj: Project = {
      id: `proj-${Date.now()}`,
      name: newTitle.trim(),
      description: newDesc.trim() || 'Custom user workspace created in AURIX.',
      branch: 'main',
      filesCount: 1,
      runtime: 'Multi-Language Environment',
      status: 'ACTIVE',
      lastUpdated: 'Just now',
      tags: ['Custom Workspace'],
    };
    setProjects([newProj, ...projects]);
    setShowNewModal(false);
    setNewTitle('');
    setNewDesc('');
  };

  return (
    <div style={{ flex: 1, height: '100%', overflowY: 'auto', background: '#fbfbf9', padding: '32px 40px' }}>
      <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '28px' }}>
          <div>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '4px 10px', borderRadius: '6px', background: 'rgba(139, 0, 0, 0.08)', color: 'var(--accent-crimson)', fontSize: '12px', fontWeight: 700, fontFamily: 'var(--font-mono)', marginBottom: '8px' }}>
              <Folder size={14} />
              <span>PROJECTS & WORKSPACES</span>
            </div>
            <h1 className="font-bodoni" style={{ fontSize: '32px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
              Project Workspaces
            </h1>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Manage active software engineering repositories, agent pipelines, and deployment projects.
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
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
            <button
              onClick={() => setShowNewModal(true)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '10px 18px',
                borderRadius: '8px',
                background: 'var(--accent-crimson)',
                color: '#ffffff',
                border: 'none',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: '0 4px 12px rgba(139, 0, 0, 0.2)',
              }}
            >
              <Plus size={16} />
              <span>New Workspace</span>
            </button>
          </div>
        </div>

        {/* Project Cards */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {projects.map((proj) => (
            <div
              key={proj.id}
              className="glass-card"
              style={{
                padding: '24px',
                borderRadius: '16px',
                background: '#ffffff',
                border: '1px solid var(--border-silk)',
                display: 'flex',
                flexDirection: 'column',
                gap: '16px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '42px', height: '42px', borderRadius: '10px', background: 'rgba(139, 0, 0, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--accent-crimson)' }}>
                    <Code2 size={20} />
                  </div>
                  <div>
                    <h3 style={{ fontSize: '17px', fontWeight: 700, margin: '0 0 4px', color: 'var(--text-primary)' }}>
                      {proj.name}
                    </h3>
                    <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0 }}>
                      {proj.description}
                    </p>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', fontSize: '11px', fontFamily: 'var(--font-mono)', padding: '3px 8px', borderRadius: '4px', background: '#f1f5f9', color: 'var(--text-secondary)' }}>
                    <GitBranch size={12} />
                    {proj.branch}
                  </span>
                  <span style={{ fontSize: '10px', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: 'rgba(22, 163, 74, 0.08)', color: '#16a34a' }}>
                    {proj.status}
                  </span>
                </div>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: '1px solid var(--border-silk)', paddingTop: '14px', flexWrap: 'wrap', gap: '12px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  {proj.tags.map((tag, tidx) => (
                    <span key={tidx} style={{ fontSize: '11px', padding: '2px 8px', borderRadius: '4px', background: 'rgba(15, 23, 42, 0.04)', color: 'var(--text-secondary)' }}>
                      {tag}
                    </span>
                  ))}
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>• {proj.filesCount} files</span>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>• {proj.runtime}</span>
                </div>

                <button
                  onClick={() => onSelectProject && onSelectProject(proj)}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    padding: '6px 14px',
                    borderRadius: '6px',
                    background: '#0f172a',
                    color: '#ffffff',
                    border: 'none',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  <span>Open in Workspace</span>
                  <ChevronRight size={13} />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* New Project Modal */}
      {showNewModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0, 0, 0, 0.45)', backdropFilter: 'blur(8px)', zIndex: 100, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
          <div style={{ width: '100%', maxWidth: '520px', background: '#ffffff', borderRadius: '16px', padding: '28px', boxShadow: 'var(--shadow-lg)' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 800, margin: '0 0 8px' }}>Create New Workspace</h3>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: '0 0 20px' }}>
              Initialize a dedicated autonomous workspace for complex coding or agent multi-tasking.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '24px' }}>
              <div>
                <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Project Name</label>
                <input
                  type="text"
                  placeholder="e.g. Distributed C++ Telemetry Pipeline"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  style={{ width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid var(--border-silk)', outline: 'none', fontSize: '13px' }}
                />
              </div>

              <div>
                <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Description</label>
                <textarea
                  placeholder="Describe the objective, architecture, and required tools..."
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  rows={3}
                  style={{ width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid var(--border-silk)', outline: 'none', fontSize: '13px', resize: 'none' }}
                />
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button onClick={() => setShowNewModal(false)} style={{ padding: '8px 16px', borderRadius: '8px', border: '1px solid var(--border-silk)', background: '#ffffff', cursor: 'pointer', fontSize: '13px' }}>
                Cancel
              </button>
              <button onClick={handleCreate} style={{ padding: '8px 20px', borderRadius: '8px', background: 'var(--accent-crimson)', color: '#ffffff', border: 'none', fontWeight: 600, cursor: 'pointer', fontSize: '13px' }}>
                Create Workspace
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
