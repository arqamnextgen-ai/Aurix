import React from 'react';
import {
  ShieldCheck,
  Lock,
  Server,
  Users,
  ArrowRight,
} from 'lucide-react';

interface EnterpriseSectionProps {
  onContactSales?: () => void;
}

export const EnterpriseSection: React.FC<EnterpriseSectionProps> = ({ onContactSales }) => {
  const enterpriseFeatures = [
    {
      icon: Lock,
      title: 'Zero Training on Enterprise Data',
      desc: 'Workload inputs, uploaded documents, customer records, and codebases are processed in ephemeral memory. Model distillation or retraining on customer data is architecturally disabled.',
      status: 'POLICY ENFORCED',
    },
    {
      icon: Server,
      title: 'Dedicated VPC & Private Cloud Deployments',
      desc: 'Enterprise deployment options are under development. Dedicated VPC integrations across AWS/Azure/GCP and sovereign air-gapped hardware setups are supported via custom customer engineering.',
      status: 'CUSTOM IMPLEMENTATION',
    },
    {
      icon: Users,
      title: 'SSO & Role-Based Access Control',
      desc: 'Support for enterprise authentication protocols (SAML 2.0 / OIDC) and granular role-based permissions is currently under development for corporate tenant deployments.',
      status: 'IN DEVELOPMENT',
    },
    {
      icon: ShieldCheck,
      title: 'Enterprise Security & Governance',
      desc: 'Architecture structured following SOC 2 Type II and ISO 27001 control standards with AES-256 encryption at rest, TLS 1.3 in transit, and immutable cryptographic audit logging.',
      status: 'ROADMAP ALIGNED',
    },
  ];

  return (
    <section id="enterprise" style={{ padding: '80px 32px', maxWidth: '1440px', margin: '0 auto' }}>
      <div
        style={{
          background: 'linear-gradient(135deg, #002147 0%, #0f172a 100%)',
          borderRadius: '24px',
          padding: '64px 56px',
          color: '#ffffff',
          boxShadow: 'var(--shadow-lg)',
        }}
      >
        {/* Header */}
        <div style={{ maxWidth: '800px', marginBottom: '48px' }}>

          <h2
            className="font-bodoni"
            style={{
              fontSize: '44px',
              fontWeight: 800,
              lineHeight: 1.15,
              letterSpacing: '-0.02em',
              marginBottom: '16px',
              color: '#ffffff',
            }}
          >
            Engineered for Data Sovereignty and Trust.
          </h2>

          <p
            className="font-tenor"
            style={{ fontSize: '17px', color: '#94a3b8', lineHeight: 1.6 }}
          >
            Deploy autonomous models and multi-agent systems with verified data boundaries, dedicated throughput, and enterprise-grade operational policies.
          </p>
        </div>

        {/* 4 Feature Cards */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap: '24px',
            marginBottom: '48px',
          }}
        >
          {enterpriseFeatures.map((feat, i) => {
            const Icon = feat.icon;
            return (
              <div
                key={i}
                style={{
                  background: 'rgba(255, 255, 255, 0.04)',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '16px',
                  padding: '24px',
                  backdropFilter: 'blur(10px)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  transition: 'transform 0.2s ease, border-color 0.2s ease',
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                    <div
                      style={{
                        width: '38px',
                        height: '38px',
                        borderRadius: '8px',
                        background: 'rgba(255, 255, 255, 0.08)',
                        border: '1px solid rgba(255, 255, 255, 0.15)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#ffffff',
                      }}
                    >
                      <Icon size={18} />
                    </div>
                    <span
                      style={{
                        fontSize: '9px',
                        fontFamily: 'var(--font-mono, monospace)',
                        fontWeight: 700,
                        color: '#fca5a5',
                        background: 'rgba(139, 0, 0, 0.28)',
                        border: '1px solid rgba(139, 0, 0, 0.45)',
                        padding: '2px 8px',
                        borderRadius: '4px',
                        letterSpacing: '0.04em',
                      }}
                    >
                      {feat.status}
                    </span>
                  </div>
                  <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px', color: '#ffffff' }}>
                    {feat.title}
                  </h3>
                  <p style={{ fontSize: '13px', color: '#cbd5e1', lineHeight: 1.6, margin: 0 }}>{feat.desc}</p>
                </div>
              </div>
            );
          })}
        </div>

        {/* CTA Banner */}
        <div
          style={{
            borderTop: '1px solid rgba(255, 255, 255, 0.12)',
            paddingTop: '28px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '16px',
          }}
        >
          <div>
            <h4 style={{ fontSize: '16px', fontWeight: 700, color: '#ffffff', margin: '0 0 4px' }}>
              Custom Enterprise Architecture Consulting
            </h4>
            <p style={{ fontSize: '13px', color: '#94a3b8', margin: 0 }}>
              Work directly with AURIX systems architects to evaluate infrastructure requirements.
            </p>
          </div>

          <button
            onClick={onContactSales}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              padding: '10px 22px',
              borderRadius: '8px',
              background: '#ffffff',
              color: '#0f172a',
              fontWeight: 700,
              fontSize: '13px',
              border: 'none',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
            }}
          >
            <span>Request Enterprise Consultation</span>
            <ArrowRight size={14} />
          </button>
        </div>
      </div>
    </section>
  );
};
