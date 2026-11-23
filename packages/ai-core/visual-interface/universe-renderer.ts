/**
 * 2050 Universe Visual Renderer
 * 
 * Real implementation of the 2050 Universe visual experience using Canvas.
 * This renderer works on integrated GPUs and does not require dedicated CUDA GPU.
 * 
 * States: IDLE, LISTENING, THINKING, SPEAKING, INTERRUPTION
 */

import {
  VisualState,
  VisualStateController,
  VisualConfig,
  QualityLevel,
  QUALITY_PRESETS,
} from './visual-interface';

/**
 * Universe Renderer Implementation
 */
export class UniverseRenderer implements VisualStateController {
  private canvas: HTMLCanvasElement | null = null;
  private ctx: CanvasRenderingContext2D | null = null;
  private currentState: VisualState = 'IDLE';
  private config: VisualConfig;
  private animationFrameId: number | null = null;
  private startTime: number = 0;
  private stars: Star[] = [];
  private particles: Particle[] = [];
  private sphereRotation: number = 0;

  constructor(canvas: HTMLCanvasElement, config?: Partial<VisualConfig>) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    
    // Auto-detect quality based on hardware
    const quality = this.detectQuality();
    this.config = {
      ...QUALITY_PRESETS[quality],
      ...config,
    };

    this.init();
  }

  /**
   * Initialize the renderer
   */
  private init(): void {
    if (!this.canvas || !this.ctx) return;

    // Set canvas size
    this.resize();
    window.addEventListener('resize', () => this.resize());

    // Initialize stars
    this.initStars();

    // Initialize particles
    this.initParticles();

    // Start animation loop
    this.startAnimation();
  }

  /**
   * Detect hardware quality level
   */
  private detectQuality(): QualityLevel {
    // Check for GPU acceleration support
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');

    if (!gl) {
      return 'LOW';
    }

    // Check for dedicated GPU
    const debugInfo = (gl as WebGLRenderingContext).getExtension('WEBGL_debug_renderer_info');
    if (debugInfo) {
      const renderer = (gl as WebGLRenderingContext).getParameter(debugInfo.UNMASKED_RENDERER_WEBGL);
      if (renderer && (renderer.toLowerCase().includes('nvidia') || renderer.toLowerCase().includes('radeon'))) {
        return 'HIGH';
      }
    }

    // Default to MEDIUM for integrated GPUs
    return 'MEDIUM';
  }

  /**
   * Resize canvas to fit container
   */
  private resize(): void {
    if (!this.canvas) return;

    const container = this.canvas.parentElement;
    if (container) {
      this.canvas.width = container.clientWidth;
      this.canvas.height = container.clientHeight;
    }

    // Re-initialize stars and particles on resize
    this.initStars();
    this.initParticles();
  }

  /**
   * Initialize stars
   */
  private initStars(): void {
    if (!this.canvas) return;

    this.stars = [];
    const starCount = this.config.particleCount;

    for (let i = 0; i < starCount; i++) {
      this.stars.push({
        x: Math.random() * this.canvas.width,
        y: Math.random() * this.canvas.height,
        size: Math.random() * 2 + 0.5,
        brightness: Math.random(),
        speed: Math.random() * 0.5 + 0.1,
      });
    }
  }

  /**
   * Initialize particles
   */
  private initParticles(): void {
    if (!this.canvas) return;

    this.particles = [];
    const particleCount = this.config.particleCount;

    for (let i = 0; i < particleCount; i++) {
      this.particles.push({
        x: Math.random() * this.canvas.width,
        y: Math.random() * this.canvas.height,
        vx: (Math.random() - 0.5) * 2,
        vy: (Math.random() - 0.5) * 2,
        size: Math.random() * 3 + 1,
        life: Math.random() * 100,
      });
    }
  }

  /**
   * Start animation loop
   */
  private startAnimation(): void {
    this.startTime = Date.now();
    this.animate();
  }

  /**
   * Animation loop
   */
  private animate(): void {
    if (!this.canvas || !this.ctx) return;

    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    // Draw background
    this.drawBackground();

    // Draw stars
    this.drawStars();

    // Draw central sphere
    this.drawCentralSphere();

    // Draw particles based on state
    this.drawParticles();

    // Draw galaxies based on state
    this.drawGalaxies();

    this.animationFrameId = requestAnimationFrame(() => this.animate());
  }

  /**
   * Draw deep space background
   */
  private drawBackground(): void {
    if (!this.ctx) return;

    const gradient = this.ctx.createRadialGradient(
      this.canvas.width / 2,
      this.canvas.height / 2,
      0,
      this.canvas.width / 2,
      this.canvas.height / 2,
      this.canvas.width
    );

    gradient.addColorStop(0, '#0a0a1a');
    gradient.addColorStop(0.5, '#050510');
    gradient.addColorStop(1, '#000005');

    this.ctx.fillStyle = gradient;
    this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
  }

  /**
   * Draw stars
   */
  private drawStars(): void {
    if (!this.ctx) return;

    this.stars.forEach(star => {
      // Twinkle effect
      const twinkle = Math.sin(Date.now() * 0.001 * star.speed + star.brightness * 10) * 0.5 + 0.5;
      const alpha = star.brightness * twinkle;

      this.ctx.fillStyle = `rgba(255, 255, 255, ${alpha})`;
      this.ctx.beginPath();
      this.ctx.arc(star.x, star.y, star.size, 0, Math.PI * 2);
      this.ctx.fill();

      // Move stars slowly
      star.y -= star.speed;
      if (star.y < 0) {
        star.y = this.canvas.height;
        star.x = Math.random() * this.canvas.width;
      }
    });
  }

  /**
   * Draw central energy sphere
   */
  private drawCentralSphere(): void {
    if (!this.ctx || !this.canvas) return;

    const centerX = this.canvas.width / 2;
    const centerY = this.canvas.height / 2;
    const baseRadius = Math.min(this.canvas.width, this.canvas.height) * 0.15;

    // Adjust radius based on state
    let radiusMultiplier = 1;
    let pulseSpeed = 0.002;

    switch (this.currentState) {
      case 'LISTENING':
        radiusMultiplier = 1.2;
        pulseSpeed = 0.005;
        break;
      case 'THINKING':
        radiusMultiplier = 1.3;
        pulseSpeed = 0.008;
        break;
      case 'SPEAKING':
        radiusMultiplier = 1.4;
        pulseSpeed = 0.01;
        break;
      case 'INTERRUPTED':
        radiusMultiplier = 0.8;
        pulseSpeed = 0.02;
        break;
      default:
        radiusMultiplier = 1;
        pulseSpeed = 0.002;
    }

    const pulse = Math.sin(Date.now() * pulseSpeed) * 0.1 + 1;
    const radius = baseRadius * radiusMultiplier * pulse;

    // Rotate sphere
    this.sphereRotation += 0.01;

    // Draw sphere gradient
    const gradient = this.ctx.createRadialGradient(
      centerX - radius * 0.3,
      centerY - radius * 0.3,
      0,
      centerX,
      centerY,
      radius
    );

    // Color based on state
    let colorInner = '#00ffff';
    let colorOuter = '#0066ff';

    switch (this.currentState) {
      case 'LISTENING':
        colorInner = '#00ff88';
        colorOuter = '#006644';
        break;
      case 'THINKING':
        colorInner = '#ffaa00';
        colorOuter = '#ff6600';
        break;
      case 'SPEAKING':
        colorInner = '#ff00ff';
        colorOuter = '#ff0066';
        break;
      case 'INTERRUPTED':
        colorInner = '#ff0000';
        colorOuter = '#660000';
        break;
    }

    gradient.addColorStop(0, colorInner);
    gradient.addColorStop(0.5, colorOuter);
    gradient.addColorStop(1, 'transparent');

    this.ctx.fillStyle = gradient;
    this.ctx.beginPath();
    this.ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    this.ctx.fill();

    // Draw orbit rings
    this.ctx.strokeStyle = `rgba(100, 200, 255, 0.3)`;
    this.ctx.lineWidth = 1;

    for (let i = 1; i <= 3; i++) {
      const orbitRadius = radius * (1 + i * 0.3);
      this.ctx.beginPath();
      this.ctx.ellipse(
        centerX,
        centerY,
        orbitRadius,
        orbitRadius * 0.3,
        this.sphereRotation * i,
        0,
        Math.PI * 2
      );
      this.ctx.stroke();
    }
  }

  /**
   * Draw particles
   */
  private drawParticles(): void {
    if (!this.ctx) return;

    const activeStates = ['LISTENING', 'THINKING', 'SPEAKING'];
    const isActive = activeStates.includes(this.currentState);

    this.particles.forEach(particle => {
      if (!isActive) {
        // Reduce activity in IDLE state
        particle.life -= 0.5;
      } else {
        particle.life -= 1;
      }

      if (particle.life <= 0) {
        // Respawn particle
        particle.x = Math.random() * this.canvas.width;
        particle.y = Math.random() * this.canvas.height;
        particle.vx = (Math.random() - 0.5) * 2;
        particle.vy = (Math.random() - 0.5) * 2;
        particle.life = Math.random() * 100;
      }

      // Update position
      particle.x += particle.vx;
      particle.y += particle.vy;

      // Draw particle
      const alpha = particle.life / 100;
      this.ctx.fillStyle = `rgba(100, 200, 255, ${alpha})`;
      this.ctx.beginPath();
      this.ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
      this.ctx.fill();
    });
  }

  /**
   * Draw galaxies
   */
  private drawGalaxies(): void {
    if (!this.ctx || !this.canvas) return;

    const centerX = this.canvas.width / 2;
    const centerY = this.canvas.height / 2;

    // Draw spiral galaxy
    const galaxyRadius = Math.min(this.canvas.width, this.canvas.height) * 0.3;
    const arms = 3;
    const pointsPerArm = 50;

    this.ctx.strokeStyle = `rgba(150, 100, 255, 0.2)`;
    this.ctx.lineWidth = 2;

    for (let arm = 0; arm < arms; arm++) {
      this.ctx.beginPath();
      for (let i = 0; i < pointsPerArm; i++) {
        const angle = (arm / arms) * Math.PI * 2 + (i / pointsPerArm) * Math.PI * 2 + this.sphereRotation * 0.5;
        const radius = (i / pointsPerArm) * galaxyRadius;
        const x = centerX + Math.cos(angle) * radius;
        const y = centerY + Math.sin(angle) * radius;

        if (i === 0) {
          this.ctx.moveTo(x, y);
        } else {
          this.ctx.lineTo(x, y);
        }
      }
      this.ctx.stroke();
    }
  }

  /**
   * Set visual state
   */
  setState(state: VisualState): void {
    this.currentState = state;
  }

  /**
   * Get current visual state
   */
  getState(): VisualState {
    return this.currentState;
  }

  /**
   * Update configuration
   */
  updateConfig(config: Partial<VisualConfig>): void {
    this.config = { ...this.config, ...config };
  }

  /**
   * Update visual parameters based on audio activity
   */
  updateFromAudio(audioLevel: number, frequency: number): void {
    // Adjust particle speed based on audio level
    const speedMultiplier = 1 + audioLevel * 2;
    this.particles.forEach(p => {
      p.vx *= speedMultiplier;
      p.vy *= speedMultiplier;
    });

    // Adjust sphere pulse based on frequency
    this.sphereRotation += frequency * 0.01;
  }

  /**
   * Auto-detect quality (public method)
   */
  autoDetectQuality(): QualityLevel {
    return this.detectQuality();
  }

  /**
   * Set quality level manually
   */
  setQuality(level: QualityLevel): void {
    this.config = { ...QUALITY_PRESETS[level] };
    this.initStars();
    this.initParticles();
  }

  /**
   * Get current configuration
   */
  getConfig(): VisualConfig {
    return { ...this.config };
  }

  /**
   * Destroy renderer
   */
  destroy(): void {
    if (this.animationFrameId !== null) {
      cancelAnimationFrame(this.animationFrameId);
      this.animationFrameId = null;
    }

    window.removeEventListener('resize', () => this.resize());
  }
}

/**
 * Star interface
 */
interface Star {
  x: number;
  y: number;
  size: number;
  brightness: number;
  speed: number;
}

/**
 * Particle interface
 */
interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  life: number;
}

/**
 * Factory function to create a universe renderer
 */
export function createUniverseRenderer(
  canvas: HTMLCanvasElement,
  config?: Partial<VisualConfig>
): VisualStateController {
  return new UniverseRenderer(canvas, config);
}
