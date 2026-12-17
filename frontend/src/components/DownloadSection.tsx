import React from 'react';
import {
  Apple,
  Monitor,
  Terminal,
  Smartphone,
  CheckCircle2,
  Clock,
} from 'lucide-react';

export const DownloadSection: React.FC = () => {
  const platforms = [
    {
      name: 'macOS Desktop',
      arch: 'Apple Silicon (M1/M2/M3/M4) & Intel',
      version: 'Universal Build (In Preparation)',
      icon: Apple,
      status: 'COMING SOON',
      features: [
        'Local Apple Metal tensor acceleration',
        'Global quick access command palette',
        'Direct connection to local or remote AURIX gateway',
      ],
    },
    {
      name: 'Windows Desktop',
      arch: 'Windows 11 / 10 (x64 & ARM64)',
      version: 'x64 MSI Setup (In Preparation)',
      icon: Monitor,
      status: 'COMING SOON',
      features: [
        'DirectML tensor hardware acceleration',
        'PowerShell and Windows Terminal integration',
        'System tray quick status and active session manager',
      ],
    },
    {
      name: 'Linux Runtime',
      arch: 'Ubuntu, Debian, Fedora, Arch Linux',
      version: 'AppImage & Container (In Preparation)',
      icon: Terminal,
      status: 'COMING SOON',
      features: [
        'Headless daemon for server-side agent execution',
        'Sandboxed container execution environment',
        'Native CLI management toolset',
      ],
    },
    {
      name: 'Universal Web App',
      arch: 'Modern Web Browsers (PWA)',
      version: 'Active Live Preview',
      icon: Smartphone,
      status: 'AVAILABLE NOW',
      features: [
        'Zero download required: launch directly in browser',
        'Instant access to conversational and reasoning models',
        'Full compatibility across desktop and mobile devices',
      ],
    },
  ];

  return (
    <section id="download" style={{ padding: '80px 32px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Header */}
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
          AURIX Across Platforms.
        </h2>
        <p className="font-tenor" style={{ fontSize: '17px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          Run autonomous agents and foundation model completions across desktop operating systems, cloud runtimes, and mobile browsers.
        </p>
      </div>

      {/* 4 Platform Download Cards */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '24px',
          marginBottom: '48px',
        }}
      >
        {platforms.map((p, idx) => {
          const Icon = p.icon;
          return (
            <div
              key={idx}
              className="glass-card"
              style={{
                padding: '32px 28px',
                borderRadius: '16px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '20px' }}>
                  <div
                    style={{
                      width: '42px',
                      height: '42px',
                      borderRadius: '10px',
                      background: 'rgba(15, 23, 42, 0.05)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'var(--text-primary)',
                    }}
                  >
                    <Icon size={22} />
                  </div>
                  <span
                    style={{
                      fontSize: '10px',
                      fontFamily: 'var(--font-mono, monospace)',
                      fontWeight: 700,
                      color: p.status === 'AVAILABLE NOW' ? '#059669' : 'var(--text-muted)',
                      background: p.status === 'AVAILABLE NOW' ? 'rgba(5, 150, 105, 0.1)' : 'rgba(15, 23, 42, 0.05)',
                      padding: '3px 8px',
                      borderRadius: '4px',
                    }}
                  >
                    {p.status}
                  </span>
                </div>

                <h3 style={{ fontSize: '19px', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '4px' }}>
                  {p.name}
                </h3>
                <p style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: '16px' }}>
                  {p.arch}
                </p>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '24px' }}>
                  {p.features.map((feat, fi) => (
                    <div key={fi} style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', fontSize: '12px', color: 'var(--text-secondary)' }}>
                      <CheckCircle2 size={13} color="var(--accent-crimson)" style={{ marginTop: '2px', flexShrink: 0 }} />
                      <span>{feat}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div style={{ borderTop: '1px solid var(--border-silk)', paddingTop: '16px', fontSize: '11px', color: 'var(--text-muted)' }}>
                {p.version}
              </div>
            </div>
          );
        })}
      </div>

      {/* Honest Developer Tools Status Notice (Replacing unverified curl installer) */}
      <div
        style={{
          borderRadius: '16px',
          padding: '24px 32px',
          background: 'rgba(246, 245, 238, 0.8)',
          border: '1px solid var(--border-silk)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '20px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div
            style={{
              width: '38px',
              height: '38px',
              borderRadius: '8px',
              background: 'rgba(2, 132, 199, 0.1)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#0284c7',
              flexShrink: 0,
            }}
          >
            <Clock size={18} />
          </div>
          <div>
            <strong style={{ fontSize: '14px', color: 'var(--text-primary)', display: 'block', marginBottom: '2px' }}>
              AURIX developer tools are being prepared.
            </strong>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', margin: 0 }}>
              The standalone CLI installer and packaged desktop clients are undergoing signature verification and will be published alongside public general availability.
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span
            style={{
              fontSize: '11px',
              fontFamily: 'var(--font-mono, monospace)',
              padding: '6px 12px',
              borderRadius: '6px',
              background: '#ffffff',
              border: '1px solid var(--border-silk)',
              color: 'var(--text-muted)',
            }}
          >
            Release Pipeline: v1.0-rc
          </span>
        </div>
      </div>
    </section>
  );
};
