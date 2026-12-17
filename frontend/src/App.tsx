import React, { useState } from 'react';
import { Navigation } from './components/Navigation';
import { HeroSection } from './components/HeroSection';
import { StudioFeaturesShowcase } from './components/StudioFeaturesShowcase';
import { ModelsShowcase } from './components/ModelsShowcase';
import { ApiPlatform } from './components/ApiPlatform';
import { AstropicStudio } from './components/AstropicStudio';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [pendingModel, setPendingModel] = useState('aurix-apex');

  const handleNavigate = (tab: string, initialPrompt?: string) => {
    setActiveTab(tab);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSelectModel = (modelId: string) => {
    setPendingModel(modelId);
    setActiveTab('playground');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const isStudioWorkspace = [
    'studio',
    'playground',
    'prompt_lab',
    'model_compare',
    'chatbot_builder',
    'agent_builder',
    'multimodal_studio',
    'app_builder',
    'dataset_lab',
    'evaluation_lab',
    'docs',
  ].includes(activeTab);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: 'var(--bg-primary)' }}>
      {/* Astropic AI Studio Public Navigation Header */}
      {!isStudioWorkspace && (
        <Navigation
          activeTab={activeTab}
          setActiveTab={(tab) => {
            setActiveTab(tab);
            window.scrollTo({ top: 0, behavior: 'smooth' });
          }}
          onOpenApiKeyModal={() => setActiveTab('api')}
        />
      )}

      {/* Main Content Area */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* ===================================================================
            PUBLIC PORTAL: ASTROPIC AI STUDIO OVERVIEW
            =================================================================== */}
        {activeTab === 'overview' && (
          <>
            <HeroSection
              onNavigate={handleNavigate}
              onOpenApiKeyModal={() => setActiveTab('api')}
              onOpenDocs={() => handleNavigate('docs')}
            />
            <StudioFeaturesShowcase onNavigateTab={handleNavigate} />
            <ModelsShowcase onSelectModel={handleSelectModel} />
            <ApiPlatform />
          </>
        )}

        {/* ===================================================================
            DIRECT ACCESS TO SPECIFIC ASTROPIC AI STUDIO WORKFLOWS
            =================================================================== */}
        {activeTab === 'studio' && (
          <AstropicStudio onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'playground' && (
          <AstropicStudio initialTab="playground" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'prompt_lab' && (
          <AstropicStudio initialTab="prompt_lab" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'model_compare' && (
          <AstropicStudio initialTab="model_compare" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'chatbot_builder' && (
          <AstropicStudio initialTab="chatbot_builder" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'agent_builder' && (
          <AstropicStudio initialTab="agent_builder" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'multimodal_studio' && (
          <AstropicStudio initialTab="multimodal_studio" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'app_builder' && (
          <AstropicStudio initialTab="app_builder" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'dataset_lab' && (
          <AstropicStudio initialTab="dataset_lab" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'evaluation_lab' && (
          <AstropicStudio initialTab="evaluation_lab" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {activeTab === 'docs' && (
          <AstropicStudio initialTab="documentation" onExitToPortal={() => handleNavigate('overview')} />
        )}

        {/* ===================================================================
            MODELS REGISTRY (DEEP DIVE)
            =================================================================== */}
        {activeTab === 'models' && (
          <div style={{ paddingTop: '24px' }}>
            <ModelsShowcase onSelectModel={handleSelectModel} />
          </div>
        )}

        {/* ===================================================================
            DEVELOPER API PLATFORM & PRICING
            =================================================================== */}
        {activeTab === 'api' && (
          <div style={{ paddingTop: '24px' }}>
            <ApiPlatform />
          </div>
        )}
      </main>

      {/* Editorial Luxury Footer (Shown only on public overview / portal pages) */}
      {!isStudioWorkspace && (
        <footer
          style={{
            borderTop: '1px solid var(--border-silk)',
            background: 'rgba(251, 251, 249, 0.98)',
            padding: '64px 32px 48px',
            marginTop: '64px',
          }}
        >
          <div
            style={{
              maxWidth: '1440px',
              margin: '0 auto',
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
              gap: '40px',
              marginBottom: '48px',
            }}
          >
            {/* Col 1: Brand & Philosophy */}
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
                <div
                  style={{
                    width: '28px',
                    height: '28px',
                    borderRadius: '7px',
                    background: 'linear-gradient(135deg, #8b0000 0%, #002147 60%, #0284c7 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#ffffff',
                    fontWeight: 800,
                    fontSize: '12px',
                    fontFamily: 'var(--font-didot, Georgia, serif)',
                  }}
                >
                  A·S
                </div>
                <span className="font-bodoni" style={{ fontSize: '20px', fontWeight: 800 }}>
                  ASTROPIC AI STUDIO
                </span>
              </div>
              <p
                className="font-tenor"
                style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6, maxWidth: '280px' }}
              >
                From AI Experiments to Real Applications. Unified developer workspace for model evaluation, prompt engineering, visual agent DAGs, and fullstack app prototypes.
              </p>
            </div>

            {/* Col 2: Studio Workflows */}
            <div>
              <h4
                style={{
                  fontSize: '12px',
                  fontWeight: 700,
                  fontFamily: 'var(--font-mono)',
                  letterSpacing: '0.08em',
                  textTransform: 'uppercase',
                  color: 'var(--text-muted)',
                  marginBottom: '16px',
                }}
              >
                Studio Workflows
              </h4>
              <ul
                style={{
                  listStyle: 'none',
                  padding: 0,
                  margin: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '10px',
                  fontSize: '13px',
                }}
              >
                <li>
                  <a
                    href="#playground"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('playground');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    AI Playground
                  </a>
                </li>
                <li>
                  <a
                    href="#prompt_lab"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('prompt_lab');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Prompt Lab & Variables
                  </a>
                </li>
                <li>
                  <a
                    href="#model_compare"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('model_compare');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Model Comparison Lab
                  </a>
                </li>
                <li>
                  <a
                    href="#chatbot_builder"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('chatbot_builder');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Chatbot Builder & Widgets
                  </a>
                </li>
                <li>
                  <a
                    href="#agent_builder"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('agent_builder');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Visual Agent DAG Builder
                  </a>
                </li>
              </ul>
            </div>

            {/* Col 3: Development Tools */}
            <div>
              <h4
                style={{
                  fontSize: '12px',
                  fontWeight: 700,
                  fontFamily: 'var(--font-mono)',
                  letterSpacing: '0.08em',
                  textTransform: 'uppercase',
                  color: 'var(--text-muted)',
                  marginBottom: '16px',
                }}
              >
                Development & Evaluation
              </h4>
              <ul
                style={{
                  listStyle: 'none',
                  padding: 0,
                  margin: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '10px',
                  fontSize: '13px',
                }}
              >
                <li>
                  <a
                    href="#app_builder"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('app_builder');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Autonomous App Builder
                  </a>
                </li>
                <li>
                  <a
                    href="#dataset_lab"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('dataset_lab');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Dataset Quality & Splits
                  </a>
                </li>
                <li>
                  <a
                    href="#evaluation_lab"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('evaluation_lab');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Automated Evaluation Lab
                  </a>
                </li>
                <li>
                  <a
                    href="#api"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('api');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    API Explorer & Pricing
                  </a>
                </li>
                <li>
                  <a
                    href="#docs"
                    onClick={(e) => {
                      e.preventDefault();
                      setActiveTab('docs');
                    }}
                    style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}
                  >
                    Platform Documentation
                  </a>
                </li>
              </ul>
            </div>

            {/* Col 4: Platform Security */}
            <div>
              <h4
                style={{
                  fontSize: '12px',
                  fontWeight: 700,
                  fontFamily: 'var(--font-mono)',
                  letterSpacing: '0.08em',
                  textTransform: 'uppercase',
                  color: 'var(--text-muted)',
                  marginBottom: '16px',
                }}
              >
                Enterprise Guarantees
              </h4>
              <ul
                style={{
                  listStyle: 'none',
                  padding: 0,
                  margin: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '10px',
                  fontSize: '13px',
                }}
              >
                <li style={{ color: 'var(--text-secondary)' }}>🔒 Zero-Retention Privacy</li>
                <li style={{ color: 'var(--text-secondary)' }}>🛡️ Sandboxed Code Execution</li>
                <li style={{ color: 'var(--text-secondary)' }}>⚡ Sub-15ms Nova Low-Latency</li>
                <li style={{ color: 'var(--text-secondary)' }}>📐 11 Verified Foundation Models</li>
                <li style={{ color: 'var(--text-secondary)' }}>📊 Deterministic Audit Trails</li>
              </ul>
            </div>
          </div>

          {/* Bottom Copyright Bar */}
          <div
            style={{
              maxWidth: '1440px',
              margin: '0 auto',
              paddingTop: '24px',
              borderTop: '1px solid var(--border-silk)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '12px',
              color: 'var(--text-muted)',
              flexWrap: 'wrap',
              gap: '12px',
            }}
          >
            <div>
              © 2026 ASTROPIC AI STUDIO. All rights reserved.
            </div>
            <div style={{ display: 'flex', gap: '20px' }}>
              <a
                href="#docs"
                onClick={(e) => {
                  e.preventDefault();
                  setActiveTab('docs');
                }}
                style={{ color: 'var(--text-muted)', textDecoration: 'none' }}
              >
                Architecture
              </a>
              <a
                href="#docs"
                onClick={(e) => {
                  e.preventDefault();
                  setActiveTab('docs');
                }}
                style={{ color: 'var(--text-muted)', textDecoration: 'none' }}
              >
                Security Policy
              </a>
              <a
                href="#api"
                onClick={(e) => {
                  e.preventDefault();
                  setActiveTab('api');
                }}
                style={{ color: 'var(--text-muted)', textDecoration: 'none' }}
              >
                API Status
              </a>
            </div>
          </div>
        </footer>
      )}
    </div>
  );
};

export default App;


