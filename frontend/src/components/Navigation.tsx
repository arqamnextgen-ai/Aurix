import React, { useState } from 'react';
import {
  Sparkles,
  Bot,
  Terminal,
  Building2,
  Download,
  ArrowRight,
  Compass,
  Film,
  Menu,
  X,
  Layers,
  Code2,
} from 'lucide-react';

interface NavigationProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  onOpenApiKeyModal?: () => void;
}

export const Navigation: React.FC<NavigationProps> = ({
  activeTab,
  setActiveTab,
  onOpenApiKeyModal,
}) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { id: 'overview', label: 'Overview', icon: Compass },
    { id: 'studio', label: 'Studio IDE', icon: Layers, isNew: true },
    { id: 'playground', label: 'Playground', icon: Sparkles },
    { id: 'prompt_lab', label: 'Prompt Lab', icon: Code2 },
    { id: 'models', label: 'Models', icon: Sparkles },
    { id: 'agent_builder', label: 'Agent Builder', icon: Bot },
    { id: 'app_builder', label: 'App Builder', icon: Terminal },
    { id: 'api', label: 'API & Pricing', icon: Terminal },
    { id: 'docs', label: 'Documentation', icon: Compass },
  ];


  const handleNavClick = (tabId: string) => {
    setActiveTab(tabId);
    setMobileMenuOpen(false);
  };

  return (
    <header
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 100,
        background: 'rgba(251, 251, 249, 0.94)',
        backdropFilter: 'blur(20px)',
        WebkitBackdropFilter: 'blur(20px)',
        borderBottom: '1px solid rgba(15, 23, 42, 0.07)',
        height: '64px',
        display: 'flex',
        alignItems: 'center',
        transition: 'background 0.2s ease, border-color 0.2s ease',
      }}
    >
      <div
        style={{
          maxWidth: '1440px',
          margin: '0 auto',
          width: '100%',
          padding: '0 24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '16px',
        }}
      >
        {/* Brand Identity: Astropic AI Studio Gradient Monogram + Wordmark */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '11px',
            cursor: 'pointer',
            flexShrink: 0,
          }}
          onClick={() => handleNavClick('overview')}
        >
          {/* Gradient Monogram with Silk Shadow */}
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '9px',
              background: 'linear-gradient(135deg, #8b0000 0%, #002147 60%, #0284c7 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#ffffff',
              fontWeight: 800,
              fontSize: '15px',
              fontFamily: 'var(--font-didot, Georgia, serif)',
              letterSpacing: '-0.02em',
              boxShadow: '0 3px 12px rgba(139, 0, 0, 0.22)',
              flexShrink: 0,
            }}
          >
            A·S
          </div>

          {/* Wordmark with Editorial Kerning and Quantum Azure Studio Tag */}
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px' }}>
            <span
              style={{
                fontFamily: 'var(--font-editorial, Georgia, serif)',
                fontSize: '19px',
                fontWeight: 800,
                letterSpacing: '0.03em',
                color: 'var(--text-primary)',
                lineHeight: 1,
              }}
            >
              ASTROPIC
            </span>
            <span
              style={{
                fontSize: '10.5px',
                fontWeight: 700,
                letterSpacing: '0.08em',
                color: '#0284c7',
                background: 'rgba(2, 132, 199, 0.08)',
                padding: '2px 6px',
                borderRadius: '4px',
                lineHeight: 1,
                textTransform: 'uppercase',
              }}
            >
              AI STUDIO
            </span>
          </div>
        </div>

        {/* Desktop Navigation Links: Baseline Aligned */}
        <nav
          className="nav-desktop-links"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '3px',
            height: '100%',
          }}
        >
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => handleNavClick(item.id)}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px',
                  height: '36px',
                  padding: '0 12px',
                  borderRadius: '8px',
                  fontSize: '13px',
                  fontWeight: isActive ? 600 : 500,
                  fontFamily: 'var(--font-sans)',
                  color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                  background: isActive ? '#ffffff' : 'transparent',
                  border: isActive ? '1px solid rgba(15, 23, 42, 0.12)' : '1px solid transparent',
                  boxShadow: isActive ? '0 1px 3px rgba(15, 23, 42, 0.04)' : 'none',
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                  transition: 'all 0.18s ease',
                  position: 'relative',
                }}
              >
                <Icon
                  size={14}
                  color={isActive ? 'var(--accent-crimson)' : 'currentColor'}
                />
                <span>{item.label}</span>
                {item.isNew && (
                  <span
                    style={{
                      fontSize: '9px',
                      fontWeight: 700,
                      background: 'rgba(2, 132, 199, 0.12)',
                      color: '#0284c7',
                      padding: '1px 5px',
                      borderRadius: '4px',
                      textTransform: 'uppercase',
                    }}
                  >
                    New
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Global Desktop Actions: Standardized to 36px height */}
        <div
          className="nav-desktop-actions"
          style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}
        >
          {/* Secondary Action: Get API Access (36px height) */}
          <button
            onClick={() => {
              if (onOpenApiKeyModal) onOpenApiKeyModal();
              else handleNavClick('api');
            }}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              height: '36px',
              padding: '0 14px',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: 600,
              fontFamily: 'var(--font-sans)',
              background: '#ffffff',
              color: 'var(--text-primary)',
              border: '1px solid rgba(15, 23, 42, 0.09)',
              cursor: 'pointer',
              boxShadow: 'var(--shadow-sm)',
              transition: 'all 0.18s ease',
              whiteSpace: 'nowrap',
            }}
          >
            <Code2 size={13.5} color="#0284c7" />
            <span>Get API Access</span>
          </button>

          {/* Primary Action: Try Astropic AI Studio (36px height) */}
          <button
            onClick={() => handleNavClick('studio')}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              height: '36px',
              padding: '0 16px',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: 600,
              fontFamily: 'var(--font-sans)',
              background: 'linear-gradient(135deg, #8b0000 0%, #a00000 100%)',
              color: '#ffffff',
              border: 'none',
              cursor: 'pointer',
              boxShadow: '0 2px 8px rgba(139, 0, 0, 0.22)',
              transition: 'all 0.2s ease',
              whiteSpace: 'nowrap',
            }}
          >
            <Sparkles size={13.5} />
            <span>Try Astropic AI Studio</span>
            <ArrowRight size={13} />
          </button>
        </div>

        {/* Mobile Menu Toggle Button */}
        <button
          className="nav-mobile-toggle"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          aria-label="Toggle navigation menu"
          style={{
            display: 'none',
            alignItems: 'center',
            justifyContent: 'center',
            width: '36px',
            height: '36px',
            borderRadius: '8px',
            border: '1px solid rgba(15, 23, 42, 0.09)',
            background: 'rgba(255, 255, 255, 0.85)',
            color: 'var(--text-primary)',
            cursor: 'pointer',
          }}
        >
          {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>

      {/* Accessible Full-Width Slide-Down Drawer Menu for Viewports < 1024px */}
      {mobileMenuOpen && (
        <div
          style={{
            position: 'absolute',
            top: '64px',
            left: 0,
            right: 0,
            background: 'rgba(251, 251, 249, 0.98)',
            backdropFilter: 'blur(24px)',
            WebkitBackdropFilter: 'blur(24px)',
            borderBottom: '1px solid rgba(15, 23, 42, 0.09)',
            padding: '20px 24px',
            boxShadow: 'var(--shadow-md)',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
            zIndex: 99,
          }}
        >
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => handleNavClick(item.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  height: '42px',
                  padding: '0 14px',
                  borderRadius: '8px',
                  fontSize: '14px',
                  fontWeight: isActive ? 600 : 500,
                  fontFamily: 'var(--font-sans)',
                  color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                  background: isActive ? '#ffffff' : 'transparent',
                  border: isActive ? '1px solid rgba(15, 23, 42, 0.12)' : '1px solid transparent',
                  cursor: 'pointer',
                  textAlign: 'left',
                  width: '100%',
                }}
              >
                <Icon size={16} color={isActive ? 'var(--accent-crimson)' : 'currentColor'} />
                <span>{item.label}</span>
                {item.isNew && (
                  <span
                    style={{
                      fontSize: '9px',
                      fontWeight: 700,
                      background: 'rgba(2, 132, 199, 0.12)',
                      color: '#0284c7',
                      padding: '1px 5px',
                      borderRadius: '4px',
                      textTransform: 'uppercase',
                      marginLeft: 'auto',
                    }}
                  >
                    New
                  </span>
                )}
              </button>
            );
          })}

          <div
            style={{
              paddingTop: '12px',
              borderTop: '1px solid rgba(15, 23, 42, 0.07)',
              marginTop: '4px',
              display: 'flex',
              flexDirection: 'column',
              gap: '8px',
            }}
          >
            <button
              onClick={() => {
                if (onOpenApiKeyModal) onOpenApiKeyModal();
                else handleNavClick('api');
              }}
              style={{
                width: '100%',
                height: '40px',
                borderRadius: '8px',
                fontSize: '13.5px',
                fontWeight: 600,
                background: '#ffffff',
                color: 'var(--text-primary)',
                border: '1px solid rgba(15, 23, 42, 0.09)',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
              }}
            >
              <Code2 size={15} color="#0284c7" />
              <span>Get API Access</span>
            </button>

            <button
              onClick={() => handleNavClick('studio')}
              style={{
                width: '100%',
                height: '42px',
                borderRadius: '8px',
                fontSize: '14px',
                fontWeight: 600,
                background: 'linear-gradient(135deg, #8b0000 0%, #a00000 100%)',
                color: '#ffffff',
                border: 'none',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
              }}
            >
              <Sparkles size={15} />
              <span>Try Astropic AI Studio</span>
              <ArrowRight size={14} />
            </button>
          </div>
        </div>
      )}
    </header>
  );
};
