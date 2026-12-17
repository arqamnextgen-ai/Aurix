import React from 'react';
import { 
  Bot, Sparkles, Brain, Code, Search, Film, 
  Cpu, ArrowRight 
} from 'lucide-react';

interface AgentInfo {
  id: string;
  name: string;
  tagline: string;
  description: string;
  category: 'Frontier' | 'Engineering' | 'Research' | 'Creative' | 'Autonomous';
  contextWindow: string;
  icon: React.ReactNode;
  gradient: string;
  rating: string;
  featured?: boolean;
}

const AGENTS: AgentInfo[] = [
  {
    id: 'aurix-apex',
    name: 'AURIX APEX 1.0',
    tagline: 'Flagship Frontier Reasoning Model',
    description: 'Autonomous multi-step strategic reasoning, scientific proofs, and deep analytical logic for complex problem solving.',
    category: 'Frontier',
    contextWindow: '1,000,000 tokens',
    icon: <Sparkles className="w-5 h-5 text-amber-400" />,
    gradient: 'from-amber-500/20 to-orange-500/10 border-amber-500/30',
    rating: '4.98',
    featured: true
  },
  {
    id: 'aurix-origin',
    name: 'AURIX ORIGIN 1.0',
    tagline: 'Universal General Intelligence & Workhorse',
    description: 'High-speed everyday conversational intelligence, instruction following, writing, summarization, and task execution.',
    category: 'Frontier',
    contextWindow: '256,000 tokens',
    icon: <Brain className="w-5 h-5 text-indigo-400" />,
    gradient: 'from-indigo-500/20 to-blue-500/10 border-indigo-500/30',
    rating: '4.94'
  },
  {
    id: 'aurix-quanta',
    name: 'AURIX QUANTA (Codex)',
    tagline: 'Precision Software & Systems Engineer',
    description: 'Language-accurate full-stack architecture, refactoring, systems programming in C, C++, Rust, Java, and unit testing.',
    category: 'Engineering',
    contextWindow: '512,000 tokens',
    icon: <Code className="w-5 h-5 text-emerald-400" />,
    gradient: 'from-emerald-500/20 to-teal-500/10 border-emerald-500/30',
    rating: '4.99',
    featured: true
  },
  {
    id: 'aurix-vector',
    name: 'AURIX VECTOR',
    tagline: 'Autonomous Deep Research & Knowledge Extraction',
    description: 'Deep web synthesis, multi-source academic aggregation, citation verification, and executive briefing synthesis.',
    category: 'Research',
    contextWindow: '512,000 tokens',
    icon: <Search className="w-5 h-5 text-cyan-400" />,
    gradient: 'from-cyan-500/20 to-blue-500/10 border-cyan-500/30',
    rating: '4.92'
  },
  {
    id: 'aurix-genesis',
    name: 'AURIX GENESIS',
    tagline: 'Cinematic AI Video Director & Visuals',
    description: 'Scene generation, storyboarding, script-to-video orchestration, camera motion scripting, and render pipelines.',
    category: 'Creative',
    contextWindow: '128,000 tokens',
    icon: <Film className="w-5 h-5 text-purple-400" />,
    gradient: 'from-purple-500/20 to-pink-500/10 border-purple-500/30',
    rating: '4.91'
  },
  {
    id: 'aurix-synapse',
    name: 'AURIX SYNAPSE',
    tagline: 'Autonomous Operating System & Agent Orchestrator',
    description: 'Coordinates multi-agent swarms, executes bash/terminal commands, delegates tasks, and schedules recurring jobs.',
    category: 'Autonomous',
    contextWindow: '256,000 tokens',
    icon: <Cpu className="w-5 h-5 text-rose-400" />,
    gradient: 'from-rose-500/20 to-red-500/10 border-rose-500/30',
    rating: '4.95'
  }
];

interface GptsViewProps {
  onSelectAgent: (modelId: string) => void;
}

export const GptsView: React.FC<GptsViewProps> = ({ onSelectAgent }) => {
  return (
    <div className="flex flex-col h-full bg-[#0d0f12] text-zinc-100 overflow-y-auto">
      {/* Header */}
      <div className="px-6 py-4 border-b border-white/5 bg-[#12141a] flex items-center justify-between sticky top-0 z-10">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-600/30 to-purple-600/30 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-semibold tracking-wide text-white">AURIX GPTs & Agent Directory</h2>
              <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                OFFICIAL ECOSYSTEM
              </span>
            </div>
            <p className="text-xs text-zinc-400">Discover specialized intelligence models tailored for specific workflows</p>
          </div>
        </div>
      </div>

      <div className="p-6 max-w-6xl mx-auto space-y-6 w-full">
        {/* Featured Banner */}
        <div className="p-6 rounded-2xl bg-gradient-to-r from-indigo-950/60 via-purple-950/40 to-[#12141a] border border-indigo-500/20 relative overflow-hidden">
          <div className="relative z-10 max-w-2xl">
            <span className="px-2.5 py-1 rounded-md text-[11px] font-medium bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 inline-block mb-3">
              FLAGSHIP AGENT
            </span>
            <h3 className="text-xl font-bold text-white mb-2">AURIX APEX 1.0 Frontier Reasoning</h3>
            <p className="text-xs text-zinc-300 leading-relaxed mb-4">
              Engineered with advanced chain-of-thought verification, step-by-step mathematical proofs, and enterprise security guarantees.
            </p>
            <button
              onClick={() => onSelectAgent('aurix-apex')}
              className="px-4 py-2 rounded-xl bg-white text-zinc-950 font-semibold text-xs hover:bg-zinc-200 transition shadow-md flex items-center gap-2"
            >
              Start Chat with APEX
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* Directory Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {AGENTS.map(agent => (
            <div
              key={agent.id}
              className={`p-5 rounded-xl bg-white/5 border ${agent.gradient} hover:bg-white/[0.07] transition-all flex flex-col justify-between group`}
            >
              <div>
                <div className="flex items-start justify-between mb-3">
                  <div className="p-2.5 rounded-xl bg-black/40 border border-white/10">
                    {agent.icon}
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-white/5 text-zinc-400 border border-white/10">
                    {agent.category}
                  </span>
                </div>

                <h4 className="text-sm font-semibold text-white group-hover:text-indigo-300 transition-colors">
                  {agent.name}
                </h4>
                <div className="text-[11px] text-zinc-400 font-medium mb-2">{agent.tagline}</div>
                <p className="text-xs text-zinc-400 leading-relaxed line-clamp-3 mb-4">
                  {agent.description}
                </p>
              </div>

              <div className="pt-3 border-t border-white/5 flex items-center justify-between">
                <div className="text-[11px] text-zinc-500 font-mono">
                  {agent.contextWindow}
                </div>
                <button
                  onClick={() => onSelectAgent(agent.id)}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium bg-white/10 hover:bg-white/20 text-white transition flex items-center gap-1.5"
                >
                  Chat <ArrowRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
