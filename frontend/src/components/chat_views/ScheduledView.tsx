import React, { useState } from 'react';
import {
  Clock,
  Play,
  Plus,
  RefreshCw,
} from 'lucide-react';

interface ScheduledTask {
  id: string;
  title: string;
  schedule: string;
  model: string;
  status: 'SCHEDULED' | 'RUNNING' | 'COMPLETED' | 'IDLE';
  lastRun: string;
  nextRun: string;
  description: string;
}

interface ScheduledViewProps {
  onBackToChat?: () => void;
}

export const ScheduledView: React.FC<ScheduledViewProps> = ({ onBackToChat }) => {
  const [tasks, setTasks] = useState<ScheduledTask[]>([
    {
      id: 'task-1',
      title: 'Autonomous Multi-Model Self-Alignment & Reasoning Benchmark',
      schedule: 'Every day at 02:00 UTC',
      model: 'aurix-apex-opus',
      status: 'SCHEDULED',
      lastRun: '18 hours ago (Passed 99.8%)',
      nextRun: 'in 6 hours',
      description: 'Executes causal consistency proofs, mathematical constraints, and alignment bounds.',
    },
    {
      id: 'task-2',
      title: 'Continuous Zero-Trust Security Mesh & Exploit Vector Sweep',
      schedule: 'Every 15 minutes',
      model: 'aurix-guardian-sentinel',
      status: 'SCHEDULED',
      lastRun: '8 minutes ago (Zero CVEs)',
      nextRun: 'in 7 minutes',
      description: 'Scans runtime containers, API endpoints, and ephemeral memories for privilege leakage.',
    },
    {
      id: 'task-3',
      title: 'Workspace Ephemeral Sandbox Vacuum & Cache Pruning',
      schedule: 'Every 6 hours',
      model: 'aurix-origin',
      status: 'SCHEDULED',
      lastRun: '2 hours ago (Freed 4.2 GB)',
      nextRun: 'in 4 hours',
      description: 'Cleans up temporary intermediate AST trees, video render passes, and test files.',
    },
    {
      id: 'task-4',
      title: 'Model Registry Health & Entitlement Fallback Verification',
      schedule: 'Every 1 hour',
      model: 'aurix-origin',
      status: 'SCHEDULED',
      lastRun: '24 minutes ago (All 11 Models Verified)',
      nextRun: 'in 36 minutes',
      description: 'Verifies latency and availability of Origin, Nova, Quanta, Vector, Genesis, and Apex.',
    },
  ]);

  const [runningTaskId, setRunningTaskId] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [newTaskSchedule, setNewTaskSchedule] = useState('Every day at midnight');
  const [newTaskPrompt, setNewTaskPrompt] = useState('');

  const handleRunNow = (taskId: string) => {
    setRunningTaskId(taskId);
    setTimeout(() => {
      setTasks((prev) =>
        prev.map((t) =>
          t.id === taskId
            ? { ...t, status: 'COMPLETED', lastRun: 'Just now (Verified OK)' }
            : t
        )
      );
      setRunningTaskId(null);
    }, 1800);
  };

  const handleAddTask = () => {
    if (!newTaskTitle.trim()) return;
    const newTask: ScheduledTask = {
      id: `task-${Date.now()}`,
      title: newTaskTitle.trim(),
      schedule: newTaskSchedule,
      model: 'aurix-origin',
      status: 'SCHEDULED',
      lastRun: 'Never',
      nextRun: 'Pending initial trigger',
      description: newTaskPrompt.trim() || 'Custom automated task created in AURIX.',
    };
    setTasks([newTask, ...tasks]);
    setShowAddModal(false);
    setNewTaskTitle('');
    setNewTaskPrompt('');
  };

  return (
    <div style={{ flex: 1, height: '100%', overflowY: 'auto', background: '#fbfbf9', padding: '32px 40px' }}>
      <div style={{ maxWidth: '1100px', margin: '0 auto' }}>
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '28px' }}>
          <div>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '4px 10px', borderRadius: '6px', background: 'rgba(139, 0, 0, 0.08)', color: 'var(--accent-crimson)', fontSize: '12px', fontWeight: 700, fontFamily: 'var(--font-mono)', marginBottom: '8px' }}>
              <Clock size={14} />
              <span>AUTONOMOUS SCHEDULER</span>
            </div>
            <h1 className="font-bodoni" style={{ fontSize: '32px', fontWeight: 800, margin: '0 0 6px', color: 'var(--text-primary)' }}>
              Scheduled Automations
            </h1>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Autonomous jobs, background research tasks, security sweeps, and scheduled agent executions.
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {onBackToChat && (
              <button
                onClick={onBackToChat}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '9px 16px',
                  borderRadius: '8px',
                  background: '#ffffff',
                  border: '1px solid var(--border-silk)',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                }}
              >
                Back to Chat
              </button>
            )}
            <button
              onClick={() => setShowAddModal(true)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '10px 18px',
                borderRadius: '8px',
                background: 'var(--accent-crimson)',
                color: '#ffffff',
                border: 'none',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: '0 4px 12px rgba(139, 0, 0, 0.2)',
              }}
            >
              <Plus size={16} />
              <span>Create Scheduled Task</span>
            </button>
          </div>
        </div>

        {/* Task Cards */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {tasks.map((task) => {
            const isRunning = runningTaskId === task.id;
            return (
              <div
                key={task.id}
                className="glass-card"
                style={{
                  padding: '24px',
                  borderRadius: '16px',
                  background: '#ffffff',
                  border: '1px solid var(--border-silk)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '16px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div style={{ width: '42px', height: '42px', borderRadius: '10px', background: 'rgba(2, 132, 199, 0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#0284c7' }}>
                      <Clock size={20} />
                    </div>
                    <div>
                      <h3 style={{ fontSize: '17px', fontWeight: 700, margin: '0 0 4px', color: 'var(--text-primary)' }}>
                        {task.title}
                      </h3>
                      <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: 0 }}>
                        {task.description}
                      </p>
                    </div>
                  </div>

                  <span style={{ fontSize: '10px', fontFamily: 'var(--font-mono)', fontWeight: 700, padding: '3px 8px', borderRadius: '4px', background: isRunning ? 'rgba(2, 132, 199, 0.12)' : 'rgba(22, 163, 74, 0.08)', color: isRunning ? '#0284c7' : '#16a34a' }}>
                    {isRunning ? 'EXECUTING NOW...' : task.status}
                  </span>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: '1px solid var(--border-silk)', paddingTop: '14px', flexWrap: 'wrap', gap: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '12px', color: 'var(--text-muted)' }}>
                    <span>📅 <strong>Schedule:</strong> {task.schedule}</span>
                    <span>⏱️ <strong>Last Run:</strong> {task.lastRun}</span>
                    <span>⏭️ <strong>Next Run:</strong> {task.nextRun}</span>
                  </div>

                  <button
                    onClick={() => handleRunNow(task.id)}
                    disabled={isRunning}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      padding: '7px 16px',
                      borderRadius: '6px',
                      background: isRunning ? '#cbd5e1' : '#0f172a',
                      color: '#ffffff',
                      border: 'none',
                      fontSize: '12px',
                      fontWeight: 600,
                      cursor: isRunning ? 'default' : 'pointer',
                    }}
                  >
                    {isRunning ? (
                      <>
                        <RefreshCw size={12} className="animate-spin" />
                        <span>Running...</span>
                      </>
                    ) : (
                      <>
                        <Play size={12} fill="#ffffff" />
                        <span>Run Now</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Add Task Modal */}
      {showAddModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0, 0, 0, 0.45)', backdropFilter: 'blur(8px)', zIndex: 100, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '20px' }}>
          <div style={{ width: '100%', maxWidth: '520px', background: '#ffffff', borderRadius: '16px', padding: '28px', boxShadow: 'var(--shadow-lg)' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 800, margin: '0 0 8px' }}>Create Scheduled Task</h3>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', margin: '0 0 20px' }}>
              Configure autonomous background agent runs on a recurring schedule.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '24px' }}>
              <div>
                <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Task Title</label>
                <input
                  type="text"
                  placeholder="e.g. Daily Tech Sector News & Competitive Analysis"
                  value={newTaskTitle}
                  onChange={(e) => setNewTaskTitle(e.target.value)}
                  style={{ width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid var(--border-silk)', outline: 'none', fontSize: '13px' }}
                />
              </div>

              <div>
                <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Frequency</label>
                <select
                  value={newTaskSchedule}
                  onChange={(e) => setNewTaskSchedule(e.target.value)}
                  style={{ width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid var(--border-silk)', outline: 'none', fontSize: '13px', background: '#ffffff' }}
                >
                  <option value="Every 15 minutes">Every 15 minutes</option>
                  <option value="Every hour">Every hour</option>
                  <option value="Every 6 hours">Every 6 hours</option>
                  <option value="Every day at midnight">Every day at midnight</option>
                  <option value="Every Monday at 09:00 AM">Every Monday at 09:00 AM</option>
                </select>
              </div>

              <div>
                <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Prompt / Instructions for Agent</label>
                <textarea
                  placeholder="Describe the exact task the agent should perform each time..."
                  value={newTaskPrompt}
                  onChange={(e) => setNewTaskPrompt(e.target.value)}
                  rows={3}
                  style={{ width: '100%', padding: '10px 12px', borderRadius: '8px', border: '1px solid var(--border-silk)', outline: 'none', fontSize: '13px', resize: 'none' }}
                />
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button onClick={() => setShowAddModal(false)} style={{ padding: '8px 16px', borderRadius: '8px', border: '1px solid var(--border-silk)', background: '#ffffff', cursor: 'pointer', fontSize: '13px' }}>
                Cancel
              </button>
              <button onClick={handleAddTask} style={{ padding: '8px 20px', borderRadius: '8px', background: 'var(--accent-crimson)', color: '#ffffff', border: 'none', fontWeight: 600, cursor: 'pointer', fontSize: '13px' }}>
                Save Schedule
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
