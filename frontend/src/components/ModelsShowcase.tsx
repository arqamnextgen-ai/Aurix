import React, { useState } from 'react';
import {
  Sparkles,
  Zap,
  Code2,
  Compass,
  ArrowRight,
  CheckCircle2,
  Layers,
} from 'lucide-react';

interface ModelsShowcaseProps {
  onSelectModel: (modelId: string) => void;
}

export const ModelsShowcase: React.FC<ModelsShowcaseProps> = ({ onSelectModel }) => {
  const [selectedModelId, setSelectedModelId] = useState('aurix-apex');

  const models = [
    {
      id: 'aurix-apex',
      name: 'ASTROPIC APEX',
      tagline: 'Flagship Frontier Cognition & Systems Strategy',
      tier: 'APEX FAMILY',
      accent: '#8b0000',
      icon: Sparkles,
      status: 'AVAILABLE',
      capabilities: [
        { name: 'Reasoning & Multi-Step Logic', status: 'AVAILABLE' },
        { name: 'Civilizational System Architecture', status: 'AVAILABLE' },
        { name: 'Multi-Agent Swarm Orchestration', status: 'AVAILABLE' },
        { name: 'Structured Data Synthesis', status: 'AVAILABLE' },
      ],
      speciality:
        'Engineered for deep multi-step epistemological reasoning, enterprise architectural strategy, and zero-trust decision synthesis across complex domains.',
      idealFor: [
        'Complex cross-domain systems architecture & whitepapers',
        'Multi-file fullstack software engineering & refactoring',
        'Strategic enterprise foresight & risk-boundary analysis',
      ],
      sampleOutput:
        'Analyzed technical specifications across multi-tier distributed microservices. Synthesized optimal zero-debt migration strategy with complete architectural risk boundaries.',
    },
    {
      id: 'aurix-quanta',
      name: 'ASTROPIC QUANTA',
      tagline: 'Formal Mathematical Logic & Constraint Verification',
      tier: 'QUANTA FAMILY',
      accent: '#0284c7',
      icon: Zap,
      status: 'AVAILABLE',
      capabilities: [
        { name: 'Formal Deductive Logic', status: 'AVAILABLE' },
        { name: 'Constraint Satisfaction Solving', status: 'AVAILABLE' },
        { name: 'Quantitative Theorem Proving', status: 'AVAILABLE' },
        { name: 'Zero-Hallucination Boundaries', status: 'AVAILABLE' },
      ],
      speciality:
        'Specialized in formal mathematical logic, deductive proofs, constraint verification, and quantitative modeling with deterministic reasoning boundaries.',
      idealFor: [
        'Formal algorithmic correctness proofs and invariant checks',
        'Quantitative risk modeling and numerical simulations',
        'Complex statistical inference & academic verification',
      ],
      sampleOutput:
        'Inductive proof verified across state transitions. Invariants preserved with mathematical guarantees and formal convergence bounds.',
    },
    {
      id: 'aurix-spectra',
      name: 'ASTROPIC SPECTRA',
      tagline: 'Multimodal Perception & Screen Coordinate Grounding',
      tier: 'SPECTRA FAMILY',
      accent: '#002147',
      icon: Code2,
      status: 'PREVIEW',
      capabilities: [
        { name: 'Screen Coordinate Grounding', status: 'PREVIEW' },
        { name: 'UI Layout Inspection & Schematics', status: 'PREVIEW' },
        { name: 'Architectural Diagram Parsing', status: 'PREVIEW' },
        { name: 'Multimodal Spatial Reasoning', status: 'PREVIEW' },
      ],
      speciality:
        'Perception model calibrated for screen analysis, user interface coordinate grounding, architectural schematics, and vision-to-code workflows.',
      idealFor: [
        'Visual coordinate grounding for desktop & web agents',
        'Architectural diagram parsing and schema extraction',
        'Screen layout delta analysis and visual regression testing',
      ],
      sampleOutput:
        'Inspected target UI viewport. Identified 14 interactive components, validated spatial bounding boxes, and derived semantic DOM hierarchy.',
    },
    {
      id: 'aurix-vector',
      name: 'ASTROPIC VECTOR',
      tagline: 'Software Engineering & Automated AST Transformation',
      tier: 'VECTOR FAMILY',
      accent: '#c59b27',
      icon: Compass,
      status: 'AVAILABLE',
      capabilities: [
        { name: 'AST Code Transformation', status: 'AVAILABLE' },
        { name: 'Automated Test Generation', status: 'AVAILABLE' },
        { name: 'Dependency Graph Resolution', status: 'AVAILABLE' },
        { name: 'Bug Hunting & Security Remediation', status: 'AVAILABLE' },
      ],
      speciality:
        'Calibrated for software engineering tasks: structural code editing, dependency analysis, automated test suite synthesis, and bug hunting.',
      idealFor: [
        'Automated pull-request review and AST refactoring',
        'Unit and integration test suite generation',
        'Security vulnerability patch generation with zero regressions',
      ],
      sampleOutput:
        'Executed AST traversal on core routing module. Identified concurrency bottleneck, generated thread-safe patch, and verified 14 unit test assertions.',
    },
  ];

  const currentModel = models.find((m) => m.id === selectedModelId) || models[0];

  return (
    <section style={{ padding: '80px 32px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Section Header */}
      <div style={{ textAlign: 'center', maxWidth: '780px', margin: '0 auto 56px' }}>
        <h2
          className="font-bodoni"
          style={{
            fontSize: '44px',
            fontWeight: 800,
            lineHeight: 1.15,
            letterSpacing: '-0.02em',
            marginBottom: '16px',
            color: 'var(--text-primary)',
          }}
        >
          Specialized Cognitive Architectures.
        </h2>
        <p className="font-tenor" style={{ fontSize: '17px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          Each Astropic foundation model family is engineered for distinct computational paradigms: frontier reasoning, formal mathematical logic, multimodal perception, and software engineering.
        </p>
      </div>

      {/* Model Selection Tabs Bar */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'center',
          gap: '12px',
          marginBottom: '36px',
          flexWrap: 'wrap',
        }}
      >
        {models.map((mod) => {
          const isSelected = mod.id === selectedModelId;
          const ModIcon = mod.icon;
          return (
            <button
              key={mod.id}
              onClick={() => setSelectedModelId(mod.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 20px',
                borderRadius: '8px',
                fontSize: '13px',
                fontWeight: 600,
                fontFamily: 'var(--font-sans)',
                background: isSelected ? '#ffffff' : 'rgba(255, 255, 255, 0.65)',
                color: isSelected ? 'var(--text-primary)' : 'var(--text-secondary)',
                border: isSelected ? `2px solid ${mod.accent}` : '1px solid var(--border-silk)',
                boxShadow: isSelected ? 'var(--shadow-md)' : 'none',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
              }}
            >
              <ModIcon size={14} color={mod.accent} />
              <span>{mod.name}</span>
              <span
                style={{
                  fontSize: '9px',
                  fontFamily: 'var(--font-mono)',
                  color: mod.status === 'AVAILABLE' ? '#059669' : '#0284c7',
                  padding: '1px 6px',
                  borderRadius: '4px',
                  background: mod.status === 'AVAILABLE' ? 'rgba(5, 150, 105, 0.1)' : 'rgba(2, 132, 199, 0.1)',
                  fontWeight: 700,
                }}
              >
                {mod.status}
              </span>
            </button>
          );
        })}
      </div>

      {/* Detailed Spotlight Card */}
      <div
        className="glass-card"
        style={{
          padding: '40px 48px',
          borderRadius: '24px',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '48px',
          alignItems: 'center',
          boxShadow: 'var(--shadow-lg)',
          border: `1px solid ${currentModel.accent}24`,
          marginBottom: '56px',
        }}
      >
        {/* Left Column: Details */}
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
            <span
              style={{
                fontSize: '11px',
                fontWeight: 700,
                fontFamily: 'var(--font-mono)',
                color: currentModel.accent,
                textTransform: 'uppercase',
                letterSpacing: '0.08em',
              }}
            >
              {currentModel.tier}
            </span>
            <span style={{ color: 'var(--border-silk)' }}>•</span>
            <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
              Gateway ID: <code>{currentModel.id}</code>
            </span>
          </div>

          <h3
            className="font-bodoni"
            style={{
              fontSize: '34px',
              fontWeight: 800,
              color: 'var(--text-primary)',
              marginBottom: '14px',
            }}
          >
            {currentModel.name}
          </h3>

          <p style={{ fontSize: '15px', color: 'var(--text-secondary)', lineHeight: 1.65, marginBottom: '24px' }}>
            {currentModel.speciality}
          </p>

          <div style={{ marginBottom: '28px' }}>
            <h4
              style={{
                fontSize: '12px',
                fontFamily: 'var(--font-tenor)',
                textTransform: 'uppercase',
                letterSpacing: '0.08em',
                color: 'var(--text-muted)',
                marginBottom: '10px',
              }}
            >
              Target Workflows:
            </h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {currentModel.idealFor.map((item, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px' }}>
                  <CheckCircle2 size={14} color={currentModel.accent} />
                  <span>{item}</span>
                </div>
              ))}
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '14px', flexWrap: 'wrap' }}>
            <button
              className="btn-primary"
              onClick={() => onSelectModel(currentModel.id)}
              style={{ padding: '10px 24px', fontSize: '13px' }}
            >
              <span>Test in Playground</span>
              <ArrowRight size={13} />
            </button>
            <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
              Access: Account Registration Required
            </span>
          </div>
        </div>

        {/* Right Column: Honest Capabilities Panel (Section 7) */}
        <div
          style={{
            background: '#ffffff',
            borderRadius: '16px',
            padding: '28px',
            border: '1px solid var(--border-silk)',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
            <div>
              <span style={{ fontSize: '14px', fontWeight: 800, fontFamily: 'var(--font-sans)', color: 'var(--text-primary)', display: 'block' }}>
                Designed for complex workflows
              </span>
              <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                Registered capabilities & runtime execution status
              </span>
            </div>
            <span
              style={{
                fontSize: '10px',
                fontFamily: 'var(--font-mono)',
                fontWeight: 700,
                color: '#059669',
                background: 'rgba(5, 150, 105, 0.1)',
                padding: '2px 8px',
                borderRadius: '4px',
              }}
            >
              VERIFIED
            </span>
          </div>

          {/* Capabilities List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '24px' }}>
            {currentModel.capabilities.map((cap, ci) => (
              <div
                key={ci}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '10px 12px',
                  borderRadius: '8px',
                  background: 'rgba(246, 245, 238, 0.65)',
                  border: '1px solid var(--border-silk)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Layers size={13} color={currentModel.accent} />
                  <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-primary)' }}>
                    {cap.name}
                  </span>
                </div>
                <span
                  style={{
                    fontSize: '10px',
                    fontFamily: 'var(--font-mono)',
                    fontWeight: 700,
                    color: cap.status === 'AVAILABLE' ? '#059669' : '#0284c7',
                    padding: '2px 6px',
                    borderRadius: '4px',
                    background: cap.status === 'AVAILABLE' ? 'rgba(5, 150, 105, 0.12)' : 'rgba(2, 132, 199, 0.12)',
                  }}
                >
                  {cap.status}
                </span>
              </div>
            ))}
          </div>

          {/* Sample Output Verification Quote */}
          <div
            style={{
              padding: '14px 16px',
              borderRadius: '10px',
              background: 'rgba(246, 245, 238, 0.75)',
              border: '1px solid var(--border-silk)',
              fontSize: '12px',
              color: 'var(--text-secondary)',
              fontStyle: 'italic',
              lineHeight: 1.5,
            }}
          >
            "{currentModel.sampleOutput}"
          </div>
        </div>
      </div>
    </section>
  );
};
