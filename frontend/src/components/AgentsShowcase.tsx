import React, { useState } from 'react';
import {
  CheckCircle2,
  Play,
  GitBranch,
  ShieldCheck,
  Search,
  Code2,
  RefreshCw,
} from 'lucide-react';

export const AgentsShowcase: React.FC = () => {
  const [activeStep, setActiveStep] = useState(0);
  const [isSimulating, setIsSimulating] = useState(false);

  const workflowSteps = [
    {
      title: '1. Goal Decomposition & Planning',
      desc: 'The agent analyzes your intent and breaks complex objectives into verifiable, sequential subtasks with dependency management.',
      tag: 'Strategic Planning',
    },
    {
      title: '2. Multi-Source Context Gathering',
      desc: 'Retrieves relevant documentation, AST schemas, database models, and repository code across massive 2M-token contexts.',
      tag: 'Autonomous Retrieval',
    },
    {
      title: '3. Fullstack Code Synthesis & Execution',
      desc: 'Generates production-grade code, installs dependencies, writes unit tests, and verifies runtime behavior.',
      tag: 'Code Execution',
    },
    {
      title: '4. Self-Healing & Verification',
      desc: 'Intercepts linter or runtime errors, repairs broken imports, and delivers a fully verified production artifact.',
      tag: 'Automated Remediation',
    },
  ];

  const runSimulation = () => {
    setIsSimulating(true);
    setActiveStep(0);
    const stepInterval = setInterval(() => {
      setActiveStep((prev) => {
        if (prev >= 3) {
          clearInterval(stepInterval);
          setIsSimulating(false);
          return 3;
        }
        return prev + 1;
      });
    }, 1200);
  };

  return (
    <section style={{ padding: '80px 32px', maxWidth: '1440px', margin: '0 auto', background: 'var(--bg-secondary)', borderRadius: '32px' }}>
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
          Not Just a Chatbot. Real Autonomous Agency.
        </h2>
        <p className="font-tenor" style={{ fontSize: '17px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          AURIX agents think multiple steps ahead. They break down high-level objectives, write and debug software, synthesize complex research, and execute tasks across your tools with human oversight.
        </p>
      </div>

      {/* Grid: 4 Agent Capabilities */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '24px',
          marginBottom: '56px',
        }}
      >
        <div className="glass-card" style={{ padding: '28px', borderRadius: '18px' }}>
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '12px',
              background: 'rgba(139, 0, 0, 0.08)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--accent-crimson)',
              marginBottom: '18px',
            }}
          >
            <GitBranch size={20} />
          </div>
          <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>
            Multi-Step Planning
          </h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            Decomposes ambitious high-level goals into executable DAG plans, handling dependencies and failure recovery autonomously.
          </p>
        </div>

        <div className="glass-card" style={{ padding: '28px', borderRadius: '18px' }}>
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '12px',
              background: 'rgba(2, 132, 199, 0.08)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--accent-astra)',
              marginBottom: '18px',
            }}
          >
            <Code2 size={20} />
          </div>
          <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>
            Fullstack Code Engineering
          </h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            Writes multi-file applications, handles package dependencies, sets up unit test suites, and fixes bugs autonomously.
          </p>
        </div>

        <div className="glass-card" style={{ padding: '28px', borderRadius: '18px' }}>
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '12px',
              background: 'rgba(197, 155, 39, 0.08)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--accent-gold)',
              marginBottom: '18px',
            }}
          >
            <Search size={20} />
          </div>
          <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>
            Deep Knowledge Research
          </h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            Reads and cross-correlates hundreds of documents, research reports, and technical manuals, producing structured findings.
          </p>
        </div>

        <div className="glass-card" style={{ padding: '28px', borderRadius: '18px' }}>
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '12px',
              background: 'rgba(5, 150, 105, 0.08)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--accent-emerald)',
              marginBottom: '18px',
            }}
          >
            <ShieldCheck size={20} />
          </div>
          <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '8px' }}>
            Human-in-the-Loop Control
          </h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            Guaranteed human override and boundary checkpoints for destructive operations like payments, deploys, or file deletions.
          </p>
        </div>
      </div>

      {/* Interactive Agent Simulator Card */}
      <div
        className="glass-card"
        style={{
          padding: '36px 44px',
          borderRadius: '24px',
          background: '#ffffff',
          boxShadow: 'var(--shadow-md)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <span style={{ fontSize: '12px', fontWeight: 700, fontFamily: 'var(--font-mono)', color: 'var(--accent-crimson)' }}>
              LIVE AGENT WORKFLOW SIMULATION
            </span>
            <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, marginTop: '4px' }}>
              Goal: "Synthesize enterprise microservice and test with zero errors"
            </h3>
          </div>

          <button
            className="btn-primary"
            onClick={runSimulation}
            disabled={isSimulating}
            style={{ padding: '10px 22px', fontSize: '12px' }}
          >
            {isSimulating ? <RefreshCw size={13} className="animate-spin" /> : <Play size={13} />}
            <span>{isSimulating ? 'Executing Agent Tasks...' : 'Simulate Agent Execution'}</span>
          </button>
        </div>

        {/* 4 Interactive Steps */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
            gap: '16px',
          }}
        >
          {workflowSteps.map((step, idx) => {
            const isCompleted = activeStep > idx;
            const isCurrent = activeStep === idx;
            return (
              <div
                key={idx}
                style={{
                  padding: '20px',
                  borderRadius: '14px',
                  border: isCurrent
                    ? '2px solid var(--accent-astra)'
                    : isCompleted
                    ? '1px solid #3fb950'
                    : '1px solid var(--border-silk)',
                  background: isCurrent ? 'rgba(2, 132, 199, 0.04)' : isCompleted ? 'rgba(63, 185, 80, 0.03)' : '#fbfbf9',
                  transition: 'all 0.3s ease',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span
                    style={{
                      fontSize: '10px',
                      fontWeight: 700,
                      fontFamily: 'var(--font-mono)',
                      color: isCurrent ? 'var(--accent-astra)' : isCompleted ? '#2ea043' : 'var(--text-muted)',
                      textTransform: 'uppercase',
                    }}
                  >
                    {step.tag}
                  </span>
                  {isCompleted ? (
                    <CheckCircle2 size={16} color="#2ea043" />
                  ) : isCurrent ? (
                    <div
                      style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        background: 'var(--accent-astra)',
                        animation: 'pulseSubtle 1.5s infinite',
                      }}
                    />
                  ) : (
                    <span style={{ fontSize: '11px', color: 'var(--text-subtle)' }}>Step {idx + 1}</span>
                  )}
                </div>

                <h4 style={{ fontSize: '14px', fontWeight: 700, marginBottom: '6px' }}>{step.title}</h4>
                <p style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{step.desc}</p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
