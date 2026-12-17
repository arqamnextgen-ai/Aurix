import React, { useState } from 'react';
import { 
  Sparkles, Image as ImageIcon, 
  Maximize2, RefreshCw, Wand2, Sliders, Check 
} from 'lucide-react';

interface GeneratedImage {
  id: string;
  url: string;
  prompt: string;
  model: string;
  aspectRatio: string;
  createdAt: string;
}

const SAMPLE_GALLERY: GeneratedImage[] = [
  {
    id: 'img-1',
    url: 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1200&q=80',
    prompt: 'Iridescent geometric obsidian monolith reflecting aurora borealis in a dark cybernetic cathedral, octane render 8k cinematic lighting',
    model: 'AURIX Vision Pro 1.0',
    aspectRatio: '16:9',
    createdAt: '10 mins ago'
  },
  {
    id: 'img-2',
    url: 'https://images.unsplash.com/photo-1634017839464-5c339ebe3cb4?auto=format&fit=crop&w=1200&q=80',
    prompt: 'Fluid metallic chrome typography dissolving into crimson smoke, hyperrealistic macro photograph, studio lighting',
    model: 'AURIX Vector Diffusion',
    aspectRatio: '1:1',
    createdAt: '1 hour ago'
  },
  {
    id: 'img-3',
    url: 'https://images.unsplash.com/photo-1618005198919-d3d4b5a92ead?auto=format&fit=crop&w=1200&q=80',
    prompt: 'Futuristic quantum supercomputer glowing core in deep indigo and amber accents, intricate fiber optic lines, ultra-detailed',
    model: 'AURIX Apex Multimodal',
    aspectRatio: '16:9',
    createdAt: 'Yesterday'
  },
  {
    id: 'img-4',
    url: 'https://images.unsplash.com/photo-1620641788421-7a1c342ea42e?auto=format&fit=crop&w=1200&q=80',
    prompt: 'Holographic glass UI floating in zero gravity over planetary orbit, dark futuristic theme, clean aesthetic',
    model: 'AURIX Vision Pro 1.0',
    aspectRatio: '1:1',
    createdAt: '2 days ago'
  }
];

export const ImagesView: React.FC = () => {
  const [prompt, setPrompt] = useState('');
  const [aspectRatio, setAspectRatio] = useState<'1:1' | '16:9' | '9:16'>('16:9');
  const [model, setModel] = useState('AURIX Vision Pro 1.0');
  const [isGenerating, setIsGenerating] = useState(false);
  const [gallery, setGallery] = useState<GeneratedImage[]>(SAMPLE_GALLERY);
  const [selectedImage, setSelectedImage] = useState<GeneratedImage | null>(null);
  const [copiedPrompt, setCopiedPrompt] = useState(false);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setIsGenerating(true);
    try {
      await new Promise(r => setTimeout(r, 1400));
      const newImg: GeneratedImage = {
        id: `img-${Date.now()}`,
        url: 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1200&q=80',
        prompt: prompt.trim(),
        model,
        aspectRatio,
        createdAt: 'Just now'
      };
      setGallery(prev => [newImg, ...prev]);
      setPrompt('');
    } finally {
      setIsGenerating(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedPrompt(true);
    setTimeout(() => setCopiedPrompt(false), 2000);
  };

  return (
    <div className="flex flex-col h-full bg-[#0d0f12] text-zinc-100 overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-white/5 bg-[#12141a] flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-pink-600/30 to-purple-600/30 border border-pink-500/30 flex items-center justify-center text-pink-400">
            <ImageIcon className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-semibold tracking-wide text-white">AURIX Images & Creative Studio</h2>
              <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-purple-500/10 text-purple-400 border border-purple-500/20">
                PRO ENGINE
              </span>
            </div>
            <p className="text-xs text-zinc-400">Photorealistic image generation & multimodal synthesis</p>
          </div>
        </div>
      </div>

      {/* Generation Bar */}
      <div className="p-6 border-b border-white/5 bg-[#0f1117]">
        <div className="max-w-4xl mx-auto space-y-3">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="flex-1 relative">
              <input
                type="text"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
                placeholder="Describe your vision in detail (e.g., 'Bioluminescent cybernetic garden at midnight, 8k, hyper-detailed')..."
                className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-purple-500/50 focus:ring-1 focus:ring-purple-500/50"
              />
            </div>
            <button
              onClick={handleGenerate}
              disabled={isGenerating || !prompt.trim()}
              className="px-6 py-3 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-medium text-sm transition shadow-lg shadow-purple-900/20 disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {isGenerating ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Wand2 className="w-4 h-4" />
                  Create Image
                </>
              )}
            </button>
          </div>

          {/* Options Row */}
          <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-zinc-400 pt-1">
            <div className="flex items-center gap-2">
              <span className="text-zinc-500 flex items-center gap-1">
                <Sliders className="w-3.5 h-3.5" /> Ratio:
              </span>
              {(['16:9', '1:1', '9:16'] as const).map(ratio => (
                <button
                  key={ratio}
                  onClick={() => setAspectRatio(ratio)}
                  className={`px-2.5 py-1 rounded text-xs transition ${
                    aspectRatio === ratio
                      ? 'bg-purple-600/20 text-purple-300 border border-purple-500/30'
                      : 'hover:bg-white/5 text-zinc-400'
                  }`}
                >
                  {ratio}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-2">
              <span className="text-zinc-500">Model:</span>
              <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="bg-white/5 border border-white/10 rounded px-2.5 py-1 text-xs text-zinc-200 focus:outline-none"
              >
                <option value="AURIX Vision Pro 1.0">AURIX Vision Pro 1.0 (Default)</option>
                <option value="AURIX Vector Diffusion">AURIX Vector Diffusion</option>
                <option value="AURIX Apex Multimodal">AURIX Apex Multimodal</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Gallery Grid */}
      <div className="flex-1 p-6 overflow-y-auto">
        <div className="max-w-6xl mx-auto">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Recent Generations</h3>
            <span className="text-xs text-zinc-500">{gallery.length} images created</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {gallery.map(img => (
              <div
                key={img.id}
                className="group relative rounded-xl overflow-hidden bg-white/5 border border-white/10 hover:border-white/20 transition-all flex flex-col"
              >
                <div className="relative aspect-video overflow-hidden bg-zinc-950">
                  <img
                    src={img.url}
                    alt={img.prompt}
                    className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex items-end p-3 justify-between">
                    <span className="text-[11px] text-zinc-300 font-mono">{img.model}</span>
                    <button
                      onClick={() => setSelectedImage(img)}
                      className="p-1.5 rounded-lg bg-black/60 hover:bg-black/80 text-white backdrop-blur-sm"
                      title="Inspect full image"
                    >
                      <Maximize2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="p-4 flex-1 flex flex-col justify-between">
                  <p className="text-xs text-zinc-300 line-clamp-2 leading-relaxed mb-3">
                    "{img.prompt}"
                  </p>
                  <div className="flex items-center justify-between pt-2 border-t border-white/5 text-[11px] text-zinc-500">
                    <span>{img.createdAt}</span>
                    <span className="font-mono text-zinc-400">{img.aspectRatio}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Lightbox / Modal */}
      {selectedImage && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-[#12141a] border border-white/10 rounded-2xl max-w-3xl w-full overflow-hidden shadow-2xl">
            <div className="relative aspect-video bg-black flex items-center justify-center">
              <img
                src={selectedImage.url}
                alt={selectedImage.prompt}
                className="max-h-full max-w-full object-contain"
              />
            </div>
            <div className="p-6">
              <div className="flex items-start justify-between gap-4 mb-4">
                <div>
                  <h4 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-1">Prompt</h4>
                  <p className="text-sm text-zinc-200">{selectedImage.prompt}</p>
                </div>
                <button
                  onClick={() => copyToClipboard(selectedImage.prompt)}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium bg-white/5 hover:bg-white/10 text-zinc-300 transition shrink-0 flex items-center gap-1.5"
                >
                  {copiedPrompt ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Sparkles className="w-3.5 h-3.5" />}
                  {copiedPrompt ? 'Copied' : 'Copy Prompt'}
                </button>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-white/5 text-xs">
                <span className="text-zinc-400">Rendered with <strong className="text-white">{selectedImage.model}</strong></span>
                <button
                  onClick={() => setSelectedImage(null)}
                  className="px-4 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-white font-medium transition"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
