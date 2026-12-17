import React from 'react';
import {
  PlayCircle,
  FileText,
  BarChart3,
  Bot,
  Layers,
  Eye,
  Code2,
  Database,
  CheckSquare,
  Terminal,
  ArrowRight,
  Sparkles,
  Cpu,
  ShieldCheck,
} from 'lucide-react';

interface StudioFeaturesShowcaseProps {
  onNavigateTab: (tab: string, initialPrompt?: string) => void;
}

export const StudioFeaturesShowcase: React.FC<StudioFeaturesShowcaseProps> = ({
  onNavigateTab,
}) => {
  const features = [
    {
      id: 'playground',
      title: 'AI Playground',
      category: 'Inference & Sampling',
      description:
        'Experiment with live foundation models. Tune temperature, top-p, stop sequences, and enforce structured JSON schemas with live token accounting.',
      icon: PlayCircle,
      accent: '#8b0000',
      badge: 'Core Workflow',
    },
    {
      id: 'prompt_lab',
      title: 'Prompt Lab',
      category: 'Prompt Engineering',
      description:
        'Parameterize prompts with {{variables}}, maintain version snapshots (v1, v2, v3) with diff rollbacks, and export directly to Python, TypeScript, or cURL.',
      icon: FileText,
      accent: '#0284c7',
      badge: 'Versioned',
    },
    {
      id: 'model_compare',
      title: 'Model Comparison Lab',
      category: 'Benchmarking',
      description:
        'Dispatch identical prompts simultaneously across 2 to 4 models. Measure exact execution latency, token efficiency, and estimated cost side-by-side.',
      icon: BarChart3,
      accent: '#8b0000',
      badge: 'Multi-Model',
    },
    {
      id: 'chatbot_builder',
      title: 'Chatbot Builder',
      category: 'Conversational Agents',
      description:
        'Design custom bots with custom system instructions, attach RAG knowledge sources, toggle approved tools, and generate embeddable web widget snippets.',
      icon: Bot,
      accent: '#0284c7',
      badge: 'Embeddable',
    },
    {
      id: 'agent_builder',
      title: 'Visual Agent DAG Builder',
      category: 'Autonomous Workflows',
      description:
        'Construct multi-step DAG workflows linking Input, Model, Tool, Condition, Retrieval, Transform, Human Approval, and Verification nodes with real execution traces.',
      icon: Layers,
      accent: '#8b0000',
      badge: 'Autonomous DAG',
    },
    {
      id: 'multimodal_studio',
      title: 'Multimodal Studio',
      category: 'Perception & Audio',
      description:
        'Explore UI coordinate grounding, architectural diagram analysis, Web Speech API text-to-speech audio synthesis, and video script breakdown generators.',
      icon: Eye,
      accent: '#0284c7',
      badge: 'Vision & Audio',
    },
    {
      id: 'app_builder',
      title: 'Autonomous App Builder',
      category: 'Rapid Prototyping',
      description:
        'Describe application requirements in natural language to generate fullstack multi-file projects (HTML/CSS/JS) with an in-browser sandboxed live preview.',
      icon: Code2,
      accent: '#8b0000',
      badge: 'Sandboxed Code',
    },
    {
      id: 'dataset_lab',
      title: 'Dataset Lab',
      category: 'Data Quality & Splits',
      description:
        'Ingest JSONL and CSV datasets. Automatically detect column schemas, duplicate records via content hashing, missing values, and generate 80/20 train/test splits.',
      icon: Database,
      accent: '#0284c7',
      badge: 'Quality Audit',
    },
    {
      id: 'evaluation_lab',
      title: 'Evaluation Lab',
      category: 'Regression & Accuracy',
      description:
        'Execute automated test suites against selected models with exact match, substring, and regex assertion criteria to generate objective benchmark scorecards.',
      icon: CheckSquare,
      accent: '#8b0000',
      badge: 'Regression Suite',
    },
  ];

  return (
    <section
      style={{
        padding: '72px 32px 88px',
        maxWidth: '1440px',
        margin: '0 auto',
      }}
    >
      {/* Section Header */}
      <div
        style={{
          textAlign: 'center',
          maxWidth: '820px',
          margin: '0 auto 56px',
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px',
            padding: '4px 14px',
            borderRadius: '999px',
            background: 'rgba(139, 0, 0, 0.05)',
            border: '1px solid rgba(139, 0, 0, 0.12)',
            color: 'var(--accent-crimson)',
            fontSize: '11px',
            fontWeight: 700,
            letterSpacing: '0.08em',
            textTransform: 'uppercase',
            marginBottom: '16px',
          }}
        >
          <Sparkles size={12} />
          <span>Integrated Studio Capabilities</span>
        </div>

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
          A Unified Studio for the Entire AI Lifecycle.
        </h2>

        <p
          className="font-tenor"
          style={{
            fontSize: '17px',
            color: 'var(--text-secondary)',
            lineHeight: 1.6,
          }}
        >
          Move seamlessly from model evaluation and prompt design to autonomous agent graphs, dataset auditing, and deployable application prototypes.
        </p>
      </div>

      {/* Grid of Studio Workflows */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))',
          gap: '20px',
        }}
      >
        {features.map((feat) => {
          const Icon = feat.icon;
          return (
            <div
              key={feat.id}
              className="glass-card"
              style={{
                padding: '28px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                borderRadius: '16px',
                border: '1px solid var(--border-silk)',
                background: 'rgba(255, 255, 255, 0.85)',
                transition: 'all 0.25s ease',
              }}
            >
              <div>
                {/* Header: Icon & Category */}
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    marginBottom: '18px',
                  }}
                >
                  <div
                    style={{
                      width: '42px',
                      height: '42px',
                      borderRadius: '10px',
                      background: `${feat.accent}12`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: feat.accent,
                    }}
                  >
                    <Icon size={20} />
                  </div>

                  <span
                    style={{
                      fontSize: '11px',
                      fontWeight: 700,
                      color: feat.accent,
                      background: `${feat.accent}0d`,
                      padding: '3px 8px',
                      borderRadius: '6px',
                      letterSpacing: '0.04em',
                      textTransform: 'uppercase',
                    }}
                  >
                    {feat.badge}
                  </span>
                </div>

                <div
                  style={{
                    fontSize: '12px',
                    fontWeight: 600,
                    color: 'var(--text-muted)',
                    textTransform: 'uppercase',
                    letterSpacing: '0.06em',
                    marginBottom: '6px',
                  }}
                >
                  {feat.category}
                </div>

                <h3
                  style={{
                    fontSize: '20px',
                    fontWeight: 700,
                    color: 'var(--text-primary)',
                    marginBottom: '10px',
                    fontFamily: 'var(--font-sans)',
                  }}
                >
                  {feat.title}
                </h3>

                <p
                  style={{
                    fontSize: '13.5px',
                    color: 'var(--text-secondary)',
                    lineHeight: 1.6,
                    marginBottom: '20px',
                  }}
                >
                  {feat.description}
                </p>
              </div>

              {/* Action Button: Opens this exact feature in Studio */}
              <div
                style={{
                  paddingTop: '16px',
                  borderTop: '1px solid var(--border-silk)',
                  display: 'flex',
                  justifyContent: 'flex-end',
                }}
              >
                <button
                  onClick={() => onNavigateTab('studio', feat.id)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    color: feat.accent,
                    fontSize: '13px',
                    fontWeight: 700,
                    cursor: 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    padding: '4px 8px',
                    borderRadius: '6px',
                    transition: 'all 0.15s ease',
                  }}
                >
                  <span>Open in Studio</span>
                  <ArrowRight size={13} />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};
