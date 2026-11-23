'use client';

/**
 * Universe Canvas Component (Five-Planet Cosmic Universe)
 *
 * Enhanced cosmic orb with five orbiting planets and state-driven animation.
 * Supports IDLE, LISTENING, THINKING, SPEAKING states.
 * Lightweight Canvas 2D implementation.
 *
 * @component
 */

import { useEffect, useRef } from 'react';

interface UniverseCanvasProps {
  /** Current animation state */
  state?: 'IDLE' | 'REQUESTING_PERMISSION' | 'LISTENING' | 'PROCESSING' | 'THINKING' | 'SPEAKING' | 'INTERRUPTED' | 'ERROR';
  /** Audio amplitude for reactive animation (0-1) */
  audioAmplitude?: number;
}

export function UniverseCanvas({ state = 'IDLE', audioAmplitude = 0 }: UniverseCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationFrameRef = useRef<number | null>(null);
  const rotationRef = useRef(0);
  const planetAnglesRef = useRef([0, 0, 0, 0, 0]);
  const particlesRef = useRef<Array<{ x: number; y: number; vx: number; vy: number; life: number }>>([]);

  useEffect(() => {
    if (!canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Set canvas size
    const resize = () => {
      const container = canvas.parentElement;
      if (container) {
        canvas.width = container.clientWidth;
        canvas.height = container.clientHeight;
      }
    };
    resize();
    window.addEventListener('resize', resize);

    // Initialize particles
    const initParticles = () => {
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      particlesRef.current = Array.from({ length: 30 }, () => ({
        x: centerX + (Math.random() - 0.5) * 100,
        y: centerY + (Math.random() - 0.5) * 100,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        life: Math.random(),
      }));
    };
    initParticles();

    // Animation loop
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const baseRadius = Math.min(canvas.width, canvas.height) * 0.25;

      // State-based parameters
      let pulseSpeed = 0.002;
      let rotationSpeed = 0.01;
      let glowIntensity = 0.3;
      let particleSpeed = 1;

      switch (state) {
        case 'LISTENING':
          pulseSpeed = 0.004;
          rotationSpeed = 0.02;
          glowIntensity = 0.5;
          particleSpeed = 2;
          break;
        case 'THINKING':
          pulseSpeed = 0.006;
          rotationSpeed = 0.03;
          glowIntensity = 0.7;
          particleSpeed = 3;
          break;
        case 'SPEAKING':
          pulseSpeed = 0.008 + audioAmplitude * 0.01;
          rotationSpeed = 0.02 + audioAmplitude * 0.02;
          glowIntensity = 0.5 + audioAmplitude * 0.5;
          particleSpeed = 2;
          break;
        case 'INTERRUPTED':
          pulseSpeed = 0.002;
          rotationSpeed = 0.01;
          glowIntensity = 0.3;
          particleSpeed = 1;
          break;
        default: // IDLE
          pulseSpeed = 0.002;
          rotationSpeed = 0.01;
          glowIntensity = 0.3;
          particleSpeed = 1;
      }

      // Draw central sphere with pulse
      const pulse = Math.sin(Date.now() * pulseSpeed) * 0.15 + 1;
      const gradient = ctx.createRadialGradient(
        centerX,
        centerY,
        0,
        centerX,
        centerY,
        baseRadius * pulse
      );
      
      // Color based on state
      let primaryColor = '#00ffff';
      let secondaryColor = '#0066ff';
      
      if (state === 'REQUESTING_PERMISSION' || state === 'PROCESSING') {
        primaryColor = '#ffaa00';
        secondaryColor = '#ff8800';
      } else if (state === 'THINKING') {
        primaryColor = '#ff00ff';
        secondaryColor = '#8b5cf6';
      } else if (state === 'SPEAKING') {
        primaryColor = '#00ff00';
        secondaryColor = '#10b981';
      } else if (state === 'ERROR') {
        primaryColor = '#ff0000';
        secondaryColor = '#ef4444';
      }

      gradient.addColorStop(0, primaryColor);
      gradient.addColorStop(0.5, secondaryColor);
      gradient.addColorStop(1, 'transparent');
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(centerX, centerY, baseRadius * pulse, 0, Math.PI * 2);
      ctx.fill();

      // Draw multiple orbital rings
      rotationRef.current += rotationSpeed;

      const rings = [
        { radius: baseRadius * 1.2, rotation: rotationRef.current, speed: 1, opacity: 0.3 },
        { radius: baseRadius * 1.4, rotation: rotationRef.current * 0.7, speed: 0.8, opacity: 0.2 },
        { radius: baseRadius * 1.6, rotation: rotationRef.current * 0.5, speed: 0.6, opacity: 0.15 },
      ];

      rings.forEach((ring) => {
        ctx.strokeStyle = `rgba(100, 200, 255, ${ring.opacity * glowIntensity})`;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.ellipse(
          centerX,
          centerY,
          ring.radius,
          ring.radius * 0.3,
          ring.rotation,
          0,
          Math.PI * 2
        );
        ctx.stroke();
      });

      // Draw five orbiting planets
      const planets = [
        { radius: baseRadius * 1.35, size: 8, speed: 0.005, color: '#ff6b6b', tilt: 0 },
        { radius: baseRadius * 1.5, size: 10, speed: 0.003, color: '#4ecdc4', tilt: 0.2 },
        { radius: baseRadius * 1.7, size: 12, speed: 0.002, color: '#ffe66d', tilt: -0.15 },
        { radius: baseRadius * 1.9, size: 9, speed: 0.004, color: '#95e1d3', tilt: 0.1 },
        { radius: baseRadius * 2.1, size: 7, speed: 0.0015, color: '#dda0dd', tilt: -0.05 },
      ];

      planetAnglesRef.current = planetAnglesRef.current.map((angle, i) => {
        const planet = planets[i];
        if (!planet) return angle;
        const newAngle = angle + planet.speed * rotationSpeed * 10;

        // Calculate planet position with orbital tilt
        const x = centerX + Math.cos(newAngle) * planet.radius;
        const y = centerY + Math.sin(newAngle) * planet.radius * (1 + planet.tilt * Math.sin(newAngle));

        // Draw planet orbit path
        ctx.strokeStyle = `rgba(150, 150, 150, 0.1)`;
        ctx.lineWidth = 0.5;
        ctx.beginPath();
        ctx.ellipse(
          centerX,
          centerY,
          planet.radius,
          planet.radius * (1 + planet.tilt),
          0,
          0,
          Math.PI * 2
        );
        ctx.stroke();

        // Draw planet with glow
        const planetGradient = ctx.createRadialGradient(x, y, 0, x, y, planet.size);
        planetGradient.addColorStop(0, planet.color);
        planetGradient.addColorStop(0.5, planet.color);
        planetGradient.addColorStop(1, 'transparent');
        ctx.fillStyle = planetGradient;
        ctx.beginPath();
        ctx.arc(x, y, planet.size, 0, Math.PI * 2);
        ctx.fill();

        // Planet highlight
        ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
        ctx.beginPath();
        ctx.arc(x - planet.size * 0.3, y - planet.size * 0.3, planet.size * 0.3, 0, Math.PI * 2);
        ctx.fill();

        return newAngle;
      });

      // Draw particles
      particlesRef.current.forEach((p) => {
        p.x += p.vx * particleSpeed;
        p.y += p.vy * particleSpeed;
        p.life -= 0.01;

        // Wrap around center
        const dx = p.x - centerX;
        const dy = p.y - centerY;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist > baseRadius * 2) {
          p.x = centerX + (Math.random() - 0.5) * 100;
          p.y = centerY + (Math.random() - 0.5) * 100;
          p.life = 1;
        }

        if (p.life > 0) {
          ctx.fillStyle = `rgba(100, 200, 255, ${p.life * 0.5})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, 1.5, 0, Math.PI * 2);
          ctx.fill();
        }
      });

      animationFrameRef.current = requestAnimationFrame(animate);
    };

    animate();

    // Cleanup
    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
      window.removeEventListener('resize', resize);
    };
  }, [state, audioAmplitude]);

  return (
    <canvas
      ref={canvasRef}
      style={{
        width: '100%',
        height: '100%',
        borderRadius: '50%',
      }}
    />
  );
}
