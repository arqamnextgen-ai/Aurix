import React, { useState } from 'react';
import { Search, CheckCircle2 } from 'lucide-react';

interface Subsystem {
  milestone_id: string;
  name: string;
  status: string;
  latency_ms: number;
  description: string;
}

interface MilestonesMatrixProps {
  subsystems: Subsystem[];
}

export const MilestonesMatrix: React.FC<MilestonesMatrixProps> = ({ subsystems }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('ALL');

  const categories = [
    { id: 'ALL', label: 'All 50 Milestones' },
    { id: 'CORE', label: 'Core & Security (M0–M3)' },
    { id: 'AGENTS', label: 'Swarms & Factories (M4–M14)' },
    { id: 'FLEET', label: 'Fleet & Robotics (M15–M20)' },
    { id: 'SIMULATION', label: 'Simulation & Time (M21–M27)' },
    { id: 'CONTINUITY', label: 'Enterprise Ops (M28–M36)' },
    { id: 'AGI', label: 'AGI Core & Research (M37–M43)' },
    { id: 'FRONTIER', label: 'Planetary & Immunity (M44–M49)' },
  ];

  const getCategory = (id: string): string => {
    const num = parseInt(id.replace('M', ''), 10);
    if (num <= 3) return 'CORE';
    if (num <= 14) return 'AGENTS';
    if (num <= 20) return 'FLEET';
    if (num <= 27) return 'SIMULATION';
    if (num <= 36) return 'CONTINUITY';
    if (num <= 43) return 'AGI';
    return 'FRONTIER';
  };

  const filtered = subsystems.filter((sub) => {
    const matchesSearch =
      sub.milestone_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sub.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sub.description.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesCategory =
      selectedCategory === 'ALL' || getCategory(sub.milestone_id) === selectedCategory;

    return matchesSearch && matchesCategory;
  });

  return (
    <section style={{ padding: '32px 32px 80px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Header */}
      <div style={{ marginBottom: '32px' }}>
        <h2 className="font-bodoni" style={{ fontSize: '38px', fontWeight: 800 }}>
          Milestone Intelligence Architecture (M0 – M49)
        </h2>
        <p className="font-tenor" style={{ fontSize: '15px', color: 'var(--text-secondary)', marginTop: '4px' }}>
          Every subsystem operates with zero-trust AST parameter gating, autonomous self-healing, and Byzantine consensus.
        </p>
      </div>

      {/* Filter and Search Controls */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '16px',
          marginBottom: '28px',
          flexWrap: 'wrap',
        }}
      >
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          {categories.map((cat) => (
            <button
              key={cat.id}
              onClick={() => setSelectedCategory(cat.id)}
              style={{
                padding: '6px 14px',
                borderRadius: '9999px',
                fontSize: '12px',
                fontFamily: 'var(--font-sans)',
                fontWeight: selectedCategory === cat.id ? 600 : 500,
                background: selectedCategory === cat.id ? 'var(--text-primary)' : 'rgba(255,255,255,0.7)',
                color: selectedCategory === cat.id ? '#ffffff' : 'var(--text-secondary)',
                border: '1px solid var(--border-silk)',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
              }}
            >
              {cat.label}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', width: '260px' }}>
          <Search size={14} style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-muted)' }} />
          <input
            type="text"
            placeholder="Search milestone or capability..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              padding: '8px 12px 8px 34px',
              borderRadius: '9999px',
              border: '1px solid var(--border-silk)',
              background: '#ffffff',
              fontSize: '12px',
              fontFamily: 'var(--font-sans)',
              outline: 'none',
              boxShadow: 'var(--shadow-sm)',
            }}
          />
        </div>
      </div>

      {/* Grid of Subsystems */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
          gap: '16px',
        }}
      >
        {filtered.map((sub) => (
          <div
            key={sub.milestone_id}
            className="glass-card"
            style={{
              padding: '20px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: '13px', color: 'var(--accent-crimson)' }}>
                  {sub.milestone_id}
                </span>
                <span
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    fontSize: '10px',
                    fontFamily: 'var(--font-mono)',
                    color: 'var(--accent-emerald)',
                    background: 'rgba(5, 150, 105, 0.08)',
                    padding: '2px 8px',
                    borderRadius: '9999px',
                  }}
                >
                  <CheckCircle2 size={10} /> {sub.status}
                </span>
              </div>

              <h4 style={{ fontFamily: 'var(--font-sans)', fontSize: '14px', fontWeight: 700, marginBottom: '6px', color: 'var(--text-primary)' }}>
                {sub.name}
              </h4>

              <p style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '14px' }}>
                {sub.description}
              </p>
            </div>

            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                paddingTop: '10px',
                borderTop: '1px solid var(--border-silk)',
                fontSize: '11px',
                fontFamily: 'var(--font-mono)',
                color: 'var(--text-muted)',
              }}
            >
              <span>Gated AST Engine</span>
              <span>Latency: {sub.latency_ms} ms</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};
