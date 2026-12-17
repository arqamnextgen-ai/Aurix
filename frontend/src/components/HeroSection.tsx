import React from 'react';
import { ArrowRight, Code, BookOpen, Terminal, Sparkles, Layers, Cpu, ShieldCheck } from 'lucide-react';

interface HeroSectionProps {
  onNavigate: (tab: string, initialPrompt?: string) => void;
  onOpenApiKeyModal?: () => void;
  onOpenDocs?: () => void;
}

export const HeroSection: React.FC<HeroSectionProps> = ({
  onNavigate,
  onOpenApiKeyModal,
  onOpenDocs,
}) => {
  return (
    <section
      style={{
        position: 'relative',
        padding: '100px 32px 112px',
        maxWidth: '1440px',
        margin: '0 auto',
        overflow: 'hidden',
      }}
    >
      {/* Subtle radial burgundy-to-azure color diffusion behind the headline */}
      <div
        style={{
          position: 'absolute',
          top: '30%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: '780px',
          height: '420px',
          background: 'radial-gradient(circle at 40% 50%, rgba(139, 0, 0, 0.08) 0%, rgba(2, 132, 199, 0.07) 50%, transparent 80%)',
          filter: 'blur(72px)',
          pointerEvents: 'none',
          zIndex: 0,
        }}
      />

      {/* Living Editorial Ambient Glows */}
      <div
        style={{
          position: 'absolute',
          top: '10%',
          right: '15%',
          width: '320px',
          height: '320px',
          background: 'radial-gradient(circle, rgba(2, 132, 199, 0.05) 0%, transparent 70%)',
          filter: 'blur(60px)',
          pointerEvents: 'none',
          zIndex: 0,
        }}
      />

      {/* Hero Content Container */}
      <div
        style={{
          position: 'relative',
          zIndex: 1,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          maxWidth: '1020px',
          margin: '0 auto',
        }}
      >
        {/* Prestige Positioning Badge */}
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px',
            padding: '6px 16px',
            borderRadius: '999px',
            background: 'rgba(255, 255, 255, 0.92)',
            border: '1px solid var(--border-silk)',
            boxShadow: '0 2px 8px rgba(15, 23, 42, 0.03)',
            marginBottom: '28px',
          }}
        >
          <span
            style={{
              width: '7px',
              height: '7px',
              borderRadius: '50%',
              background: 'var(--accent-crimson)',
              boxShadow: '0 0 8px rgba(139, 0, 0, 0.5)',
            }}
          />
          <span
            style={{
              fontSize: '12px',
              fontWeight: 700,
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              color: 'var(--accent-crimson)',
              fontFamily: 'var(--font-sans)',
            }}
          >
            ASTROPIC AI STUDIO
          </span>
          <span style={{ color: 'var(--border-silk)' }}>|</span>
          <span
            style={{
              fontSize: '12px',
              fontWeight: 500,
              color: 'var(--text-secondary)',
              fontFamily: 'var(--font-sans)',
            }}
          >
            Your Complete AI Development Workspace
          </span>
        </div>

        {/* Editorial Headline with Bodoni Moda */}
        <h1
          className="font-bodoni"
          style={{
            fontSize: '66px',
            fontWeight: 800,
            lineHeight: 1.08,
            letterSpacing: '-0.028em',
            marginBottom: '26px',
            color: 'var(--text-primary)',
          }}
        >
          From AI Experiments to Real Applications.
        </h1>

        {/* Supporting Subtitle with Tenor Sans */}
        <p
          className="font-tenor"
          style={{
            fontSize: '21px',
            color: 'var(--text-secondary)',
            lineHeight: 1.62,
            maxWidth: '780px',
            marginBottom: '44px',
          }}
        >
          Explore models, design prompts, build AI agents, prototype applications, evaluate outputs, and develop intelligent experiences in one integrated workspace.
        </p>

        {/* Action Buttons: Try Studio (Primary), Get API Access & Read Docs (Secondary) */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            flexWrap: 'wrap',
            justifyContent: 'center',
            marginBottom: '48px',
          }}
        >
          {/* Primary Action: Try Astropic AI Studio */}
          <button
            onClick={() => onNavigate('studio')}
            style={{
              height: '46px',
              padding: '0 30px',
              fontSize: '14px',
              fontWeight: 700,
              fontFamily: 'var(--font-sans)',
              borderRadius: '9px',
              background: 'linear-gradient(135deg, #8b0000 0%, #a00000 100%)',
              color: '#ffffff',
              border: 'none',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              boxShadow: '0 6px 20px rgba(139, 0, 0, 0.28)',
              transition: 'all 0.2s ease',
            }}
          >
            <Sparkles size={16} />
            <span>Try Astropic AI Studio</span>
            <ArrowRight size={14} />
          </button>

          {/* Secondary Action: Get API Access */}
          <button
            onClick={() => {
              if (onOpenApiKeyModal) onOpenApiKeyModal();
              else onNavigate('api');
            }}
            style={{
              height: '46px',
              padding: '0 24px',
              fontSize: '13.5px',
              fontWeight: 600,
              fontFamily: 'var(--font-sans)',
              borderRadius: '9px',
              background: '#ffffff',
              color: 'var(--text-primary)',
              border: '1px solid var(--border-silk)',
              boxShadow: 'var(--shadow-sm)',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              transition: 'all 0.2s ease',
            }}
          >
            <Terminal size={15} color="var(--accent-astra)" />
            <span>Get API Access</span>
          </button>

          {/* Secondary Action: Read the Documentation */}
          <button
            onClick={() => {
              if (onOpenDocs) onOpenDocs();
              else onNavigate('studio', 'docs');
            }}
            style={{
              height: '46px',
              padding: '0 24px',
              fontSize: '13.5px',
              fontWeight: 600,
              fontFamily: 'var(--font-sans)',
              borderRadius: '9px',
              background: 'rgba(255, 255, 255, 0.7)',
              color: 'var(--text-secondary)',
              border: '1px solid var(--border-silk)',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              transition: 'all 0.2s ease',
            }}
          >
            <BookOpen size={15} />
            <span>Read the Documentation</span>
          </button>
        </div>

        {/* Feature Badges Grid */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '24px',
            flexWrap: 'wrap',
            paddingTop: '20px',
            borderTop: '1px solid var(--border-silk)',
            width: '100%',
            maxWidth: '820px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-secondary)' }}>
            <Cpu size={14} color="#0284c7" />
            <span>11 Registered Models</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-secondary)' }}>
            <Layers size={14} color="#8b0000" />
            <span>Visual Agent DAG Builder</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-secondary)' }}>
            <Code size={14} color="#0284c7" />
            <span>Sandboxed App Prototyping</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-secondary)' }}>
            <ShieldCheck size={14} color="#059669" />
            <span>Zero-Retention Privacy</span>
          </div>
        </div>
      </div>
    </section>
  );
};
