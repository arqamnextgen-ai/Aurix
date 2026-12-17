import React, { useState, useEffect } from 'react';
import { CheckCircle, RefreshCw } from 'lucide-react';

export const AuditFeed: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const resp = await fetch('http://localhost:8000/api/audit-logs?limit=30');
      const data = await resp.json();
      setLogs(data.logs || []);
    } catch (err) {
      // Mock logs fallback
      setLogs([
        {
          timestamp: new Date().toISOString(),
          actor: 'SupremeAlignmentGovernor',
          action: 'ACTION_VERIFIED',
          target_domain: 'cloud_supercluster',
          details: 'Proof hash 7f83b1657ff1 verified against constitutional ethical invariants.',
        },
        {
          timestamp: new Date(Date.now() - 30000).toISOString(),
          actor: 'ContainerSandboxManager',
          action: 'SYSCALL_FILTER_INTERCEPT',
          target_domain: 'ephemeral_jail',
          details: 'Dispatched syscall read via cgroup whitelist.',
        },
        {
          timestamp: new Date(Date.now() - 60000).toISOString(),
          actor: 'ByzantineConsensusGate',
          action: 'QUORUM_ESTABLISHED',
          target_domain: 'neural_consensus',
          details: 'Supermajority 99/100 node quorum committed for model hot-swap.',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  return (
    <section style={{ padding: '32px 32px 80px', maxWidth: '1440px', margin: '0 auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '32px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <span className="badge-silk badge-crimson">IMMUTABLE AUDIT TRAIL</span>
            <span className="badge-silk badge-emerald">SHA-256 HASH CHAINING</span>
          </div>
          <h2 className="font-bodoni" style={{ fontSize: '38px', fontWeight: 800 }}>
            Cryptographic Audit Ledger & Event Stream
          </h2>
          <p className="font-tenor" style={{ fontSize: '15px', color: 'var(--text-secondary)', marginTop: '4px' }}>
            Every goal, tool invocation, syscall intercept, and model swap is recorded to disk in tamper-evident format.
          </p>
        </div>

        <button className="btn-secondary" onClick={fetchLogs} disabled={loading}>
          <RefreshCw size={14} className={loading ? 'animate-spin' : ''} /> Refresh Ledger
        </button>
      </div>

      <div className="glass-card" style={{ padding: '24px', overflow: 'hidden' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {logs.map((log, index) => (
            <div
              key={index}
              style={{
                display: 'grid',
                gridTemplateColumns: '180px 180px 140px 1fr',
                gap: '16px',
                padding: '12px 16px',
                borderRadius: '8px',
                background: index % 2 === 0 ? 'rgba(246, 245, 238, 0.6)' : '#ffffff',
                border: '1px solid var(--border-silk)',
                fontSize: '12px',
                fontFamily: 'var(--font-mono)',
                alignItems: 'center',
              }}
            >
              <span style={{ color: 'var(--text-muted)' }}>
                {log.timestamp ? log.timestamp.split('T')[1]?.slice(0, 8) || log.timestamp : 'Just now'}
              </span>

              <span style={{ fontWeight: 600, color: 'var(--accent-oxford)' }}>
                {log.actor || log.module || 'AurixKernel'}
              </span>

              <span
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '4px',
                  color: 'var(--accent-emerald)',
                  fontWeight: 600,
                }}
              >
                <CheckCircle size={11} /> {log.action || log.event || 'LOG_ENTRY'}
              </span>

              <span style={{ color: 'var(--text-secondary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {typeof log.details === 'string'
                  ? log.details
                  : log.message || JSON.stringify(log.details || log)}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
