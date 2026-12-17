import React, { useState } from 'react';
import { 
  Network, Server, Activity, Globe2, ShieldCheck, 
  Cpu, HardDrive, Zap, RefreshCw 
} from 'lucide-react';

interface ClusterNode {
  id: string;
  name: string;
  region: string;
  latencyMs: number;
  status: 'optimal' | 'operational' | 'busy';
  activeWorkers: number;
  capacity: string;
}

const CLUSTERS: ClusterNode[] = [
  { id: 'node-us-east', name: 'AURIX Apex Primary', region: 'us-east-1 (N. Virginia)', latencyMs: 12.4, status: 'optimal', activeWorkers: 128, capacity: '99.4%' },
  { id: 'node-us-west', name: 'AURIX Origin Compute', region: 'us-west-2 (Oregon)', latencyMs: 24.1, status: 'optimal', activeWorkers: 96, capacity: '98.8%' },
  { id: 'node-eu-west', name: 'AURIX Synapse Gateway', region: 'eu-west-1 (Frankfurt)', latencyMs: 68.5, status: 'optimal', activeWorkers: 64, capacity: '99.9%' },
  { id: 'node-ap-east', name: 'AURIX Vector Edge', region: 'ap-northeast-1 (Tokyo)', latencyMs: 112.0, status: 'operational', activeWorkers: 48, capacity: '97.2%' }
];

export const MapsView: React.FC = () => {
  const [clusters, setClusters] = useState<ClusterNode[]>(CLUSTERS);
  const [isPinging, setIsPinging] = useState(false);
  const [selectedCluster, setSelectedCluster] = useState<ClusterNode>(CLUSTERS[0]);

  const handlePingRefresh = async () => {
    setIsPinging(true);
    await new Promise(r => setTimeout(r, 600));
    setClusters(prev => prev.map(c => ({
      ...c,
      latencyMs: Math.max(8, Math.round((c.latencyMs + (Math.random() * 4 - 2)) * 10) / 10)
    })));
    setIsPinging(false);
  };

  return (
    <div className="flex flex-col h-full bg-[#0d0f12] text-zinc-100 overflow-y-auto">
      {/* Header */}
      <div className="px-6 py-4 border-b border-white/5 bg-[#12141a] flex items-center justify-between sticky top-0 z-10">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-600/30 to-teal-600/30 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <Globe2 className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-semibold tracking-wide text-white">AURIX Global Mesh & Topology</h2>
              <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                NEW
              </span>
            </div>
            <p className="text-xs text-zinc-400">Distributed infrastructure nodes, live latency metrics & cluster routing</p>
          </div>
        </div>

        <button
          onClick={handlePingRefresh}
          disabled={isPinging}
          className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium bg-white/5 hover:bg-white/10 text-zinc-300 border border-white/10 transition"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isPinging ? 'animate-spin text-emerald-400' : ''}`} />
          Refresh Pings
        </button>
      </div>

      <div className="p-6 max-w-6xl mx-auto space-y-6 w-full">
        {/* Global Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-white/5 border border-white/10 flex items-center gap-4">
            <div className="p-2.5 rounded-lg bg-emerald-500/10 text-emerald-400">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <div className="text-xs text-zinc-400">System Health</div>
              <div className="text-sm font-semibold text-white">100% Operational</div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-white/5 border border-white/10 flex items-center gap-4">
            <div className="p-2.5 rounded-lg bg-indigo-500/10 text-indigo-400">
              <Zap className="w-5 h-5" />
            </div>
            <div>
              <div className="text-xs text-zinc-400">Avg Mesh Latency</div>
              <div className="text-sm font-semibold text-white">18.4 ms</div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-white/5 border border-white/10 flex items-center gap-4">
            <div className="p-2.5 rounded-lg bg-purple-500/10 text-purple-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <div className="text-xs text-zinc-400">Active TPU/GPU Nodes</div>
              <div className="text-sm font-semibold text-white">336 Distributed</div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-white/5 border border-white/10 flex items-center gap-4">
            <div className="p-2.5 rounded-lg bg-amber-500/10 text-amber-400">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <div className="text-xs text-zinc-400">Uptime SLA</div>
              <div className="text-sm font-semibold text-white">99.99%</div>
            </div>
          </div>
        </div>

        {/* Distributed Clusters Table */}
        <div className="rounded-xl border border-white/10 bg-[#12141a] overflow-hidden">
          <div className="px-5 py-3 border-b border-white/5 flex items-center justify-between">
            <h3 className="text-xs font-semibold text-zinc-300 uppercase tracking-wider">Cluster Telemetry Nodes</h3>
            <span className="text-xs text-zinc-500">4 Active Regions</span>
          </div>

          <div className="divide-y divide-white/5">
            {clusters.map(cluster => (
              <div
                key={cluster.id}
                onClick={() => setSelectedCluster(cluster)}
                className={`p-4 flex items-center justify-between hover:bg-white/5 cursor-pointer transition ${
                  selectedCluster.id === cluster.id ? 'bg-white/[0.07] border-l-2 border-emerald-500' : ''
                }`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-zinc-800 flex items-center justify-center text-zinc-300">
                    <Server className="w-4 h-4" />
                  </div>
                  <div>
                    <div className="text-sm font-medium text-white flex items-center gap-2">
                      {cluster.name}
                      <span className="w-2 h-2 rounded-full bg-emerald-500" />
                    </div>
                    <div className="text-xs text-zinc-400 font-mono">{cluster.region}</div>
                  </div>
                </div>

                <div className="flex items-center gap-8 text-xs">
                  <div className="text-right hidden sm:block">
                    <div className="text-zinc-400">Workers</div>
                    <div className="text-zinc-200 font-mono">{cluster.activeWorkers} cores</div>
                  </div>
                  <div className="text-right">
                    <div className="text-zinc-400">Latency</div>
                    <div className="font-mono text-emerald-400 font-semibold">{cluster.latencyMs} ms</div>
                  </div>
                  <div className="text-right hidden sm:block">
                    <div className="text-zinc-400">Capacity</div>
                    <div className="text-zinc-200 font-mono">{cluster.capacity}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Selected Cluster Architecture View */}
        <div className="p-6 rounded-xl border border-white/10 bg-[#12141a]">
          <h4 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-4">
            Pipeline Architecture: {selectedCluster.name}
          </h4>

          <div className="grid grid-cols-1 md:grid-cols-5 gap-3 text-center">
            <div className="p-3 rounded-lg bg-white/5 border border-white/5 flex flex-col items-center">
              <Zap className="w-5 h-5 text-amber-400 mb-2" />
              <div className="text-xs font-semibold text-white">Edge Ingress</div>
              <div className="text-[10px] text-zinc-500 mt-1">mTLS / TLS 1.3 Term</div>
            </div>

            <div className="p-3 rounded-lg bg-white/5 border border-white/5 flex flex-col items-center">
              <ShieldCheck className="w-5 h-5 text-emerald-400 mb-2" />
              <div className="text-xs font-semibold text-white">Policy Router</div>
              <div className="text-[10px] text-zinc-500 mt-1">Plan Entitlements</div>
            </div>

            <div className="p-3 rounded-lg bg-white/5 border border-white/5 flex flex-col items-center">
              <Cpu className="w-5 h-5 text-indigo-400 mb-2" />
              <div className="text-xs font-semibold text-white">Neural Engine</div>
              <div className="text-[10px] text-zinc-500 mt-1">Tensor Parallelism</div>
            </div>

            <div className="p-3 rounded-lg bg-white/5 border border-white/5 flex flex-col items-center">
              <HardDrive className="w-5 h-5 text-purple-400 mb-2" />
              <div className="text-xs font-semibold text-white">Memory Graph</div>
              <div className="text-[10px] text-zinc-500 mt-1">Vector DB Context</div>
            </div>

            <div className="p-3 rounded-lg bg-white/5 border border-white/5 flex flex-col items-center">
              <Network className="w-5 h-5 text-teal-400 mb-2" />
              <div className="text-xs font-semibold text-white">Output Stream</div>
              <div className="text-[10px] text-zinc-500 mt-1">SSE / Chunk Buffer</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
