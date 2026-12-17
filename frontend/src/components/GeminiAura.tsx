import React, { useEffect, useRef } from 'react';

/**
 * GeminiAura Component
 * Creates an organic, glowing, living fluid light aura animation behind the Hero section,
 * directly inspired by Google Gemini's signature ambient light visuals.
 * Combines an interactive high-performance Canvas gradient fluid with CSS mesh glows.
 */
export const GeminiAura: React.FC = () => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = canvas.offsetWidth || 1200);
    let height = (canvas.height = canvas.offsetHeight || 650);

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = canvas.offsetWidth || 1200;
      height = canvas.height = canvas.offsetHeight || 650;
    };

    window.addEventListener('resize', handleResize);

    // Glowing organic fluid orbs
    const orbs = [
      { x: width * 0.35, y: height * 0.45, r: 240, color: 'rgba(2, 132, 199, 0.28)', vx: 0.3, vy: 0.2, phase: 0 },
      { x: width * 0.65, y: height * 0.4, r: 260, color: 'rgba(139, 0, 0, 0.22)', vx: -0.25, vy: 0.35, phase: 1.5 },
      { x: width * 0.5, y: height * 0.55, r: 210, color: 'rgba(197, 155, 39, 0.2)', vx: 0.2, vy: -0.3, phase: 3.0 },
      { x: width * 0.25, y: height * 0.6, r: 190, color: 'rgba(99, 102, 241, 0.25)', vx: -0.2, vy: -0.2, phase: 4.5 },
      { x: width * 0.75, y: height * 0.55, r: 220, color: 'rgba(236, 72, 153, 0.18)', vx: 0.25, vy: 0.25, phase: 2.2 },
    ];

    let t = 0;

    const render = () => {
      t += 0.008;
      ctx.clearRect(0, 0, width, height);

      // Render breathing organic fluid light
      orbs.forEach((orb) => {
        orb.x += Math.sin(t + orb.phase) * orb.vx * 1.8;
        orb.y += Math.cos(t + orb.phase) * orb.vy * 1.8;

        const pulseR = orb.r + Math.sin(t * 1.5 + orb.phase) * 35;
        const grad = ctx.createRadialGradient(orb.x, orb.y, 0, orb.x, orb.y, Math.max(20, pulseR));
        grad.addColorStop(0, orb.color);
        grad.addColorStop(0.5, orb.color.replace(/[\d\.]+\)$/, '0.08)'));
        grad.addColorStop(1, 'rgba(251, 251, 249, 0)');

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(orb.x, orb.y, pulseR, 0, Math.PI * 2);
        ctx.fill();
      });

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: '50%',
        transform: 'translateX(-50%)',
        width: '100%',
        maxWidth: '1500px',
        height: '740px',
        pointerEvents: 'none',
        zIndex: 0,
        overflow: 'hidden',
      }}
    >
      {/* Dynamic Animated Canvas Mesh */}
      <canvas
        ref={canvasRef}
        style={{
          width: '100%',
          height: '100%',
          filter: 'blur(45px)',
          opacity: 0.95,
        }}
      />

      {/* Radiant Central Core Glow */}
      <div
        style={{
          position: 'absolute',
          top: '30%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: '650px',
          height: '350px',
          background: 'radial-gradient(ellipse at center, rgba(2, 132, 199, 0.15) 0%, rgba(139, 0, 0, 0.12) 40%, rgba(197, 155, 39, 0.08) 70%, transparent 80%)',
          filter: 'blur(60px)',
          borderRadius: '50%',
          animation: 'pulseSubtle 6s ease-in-out infinite',
        }}
      />
    </div>
  );
};
