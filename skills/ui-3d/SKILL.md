# UI/UX Design Skill: 3D Animated Websites with Three.js + Glassmorphism

## Skill Metadata
- **Skill ID**: ui-3d
- **Version**: 1.0
- **Category**: Frontend Development, 3D Graphics, Animation
- **Tech Stack**: Three.js r128, React JSX, CSS3D, Canvas API
- **Aesthetic**: Glassmorphism + Neon Glow + Dark Mode

---

## 1. Three.js r128 Setup for 3D Scenes

### Basic Scene Setup
```javascript
import * as THREE from 'three';

// Scene, Camera, Renderer
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ 
  canvas: canvasRef.current,
  antialias: true,
  alpha: true 
});

renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

// Wireframe Geometry (Icosahedron)
const geometry = new THREE.IcosahedronGeometry(2, 1);
const material = new THREE.MeshBasicMaterial({ 
  color: 0x00f0c8,
  wireframe: true,
  transparent: true,
  opacity: 0.3
});
const sphere = new THREE.Mesh(geometry, material);
scene.add(sphere);

// Animation Loop
const animate = () => {
  requestAnimationFrame(animate);
  sphere.rotation.x += 0.001;
  sphere.rotation.y += 0.002;
  renderer.render(scene, camera);
};
animate();
```

### Floating Particles System
```javascript
// Particle Field
const particlesGeometry = new THREE.BufferGeometry();
const particlesCount = 2000;
const posArray = new Float32Array(particlesCount * 3);

for(let i = 0; i < particlesCount * 3; i++) {
  posArray[i] = (Math.random() - 0.5) * 15;
}

particlesGeometry.setAttribute('position', 
  new THREE.BufferAttribute(posArray, 3));

const particlesMaterial = new THREE.PointsMaterial({
  size: 0.02,
  color: 0x7c3aed,
  transparent: true,
  opacity: 0.8,
  blending: THREE.AdditiveBlending
});

const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
scene.add(particlesMesh);
```

---

## 2. CSS3D Transforms for Depth

### Perspective Container
```css
.perspective-container {
  perspective: 1000px;
  perspective-origin: center center;
}

.card-3d {
  transform-style: preserve-3d;
  transition: transform 0.5s cubic-bezier(0.23, 1, 0.32, 1);
  will-change: transform;
}

.card-3d:hover {
  transform: rotateX(10deg) rotateY(-10deg) translateZ(20px);
}

.card-content {
  transform: translateZ(40px);
}
```

### Depth Layers
```css
.layer-bg { transform: translateZ(0px); }
.layer-mid { transform: translateZ(50px); }
.layer-front { transform: translateZ(100px); }
```

---

## 3. GSAP-Style Animations with Pure CSS

### Keyframe Animations
```css
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-20px); }
}

@keyframes pulse-glow {
  0%, 100% { 
    box-shadow: 0 0 20px rgba(0, 240, 200, 0.3);
  }
  50% { 
    box-shadow: 0 0 40px rgba(0, 240, 200, 0.6);
  }
}

@keyframes gradient-shift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes reveal-up {
  from {
    opacity: 0;
    transform: translateY(40px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Usage */
.animated-element {
  animation: float 6s ease-in-out infinite,
             pulse-glow 3s ease-in-out infinite,
             reveal-up 0.8s ease-out forwards;
  will-change: transform, opacity;
}
```

---

## 4. Glassmorphism + Neon Glow System

### Glass Card Component
```css
.glass-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
}

.glass-card-hover:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(0, 240, 200, 0.3);
  box-shadow: 
    0 12px 48px rgba(0, 240, 200, 0.15),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
}
```

### Neon Glow Effects
```css
.neon-text {
  color: #00f0c8;
  text-shadow: 
    0 0 10px rgba(0, 240, 200, 0.5),
    0 0 20px rgba(0, 240, 200, 0.3),
    0 0 40px rgba(0, 240, 200, 0.2);
}

.neon-border {
  border: 2px solid #00f0c8;
  box-shadow: 
    0 0 10px rgba(0, 240, 200, 0.5),
    inset 0 0 10px rgba(0, 240, 200, 0.1);
}

.neon-glow-violet {
  box-shadow: 
    0 0 20px rgba(124, 58, 237, 0.5),
    0 0 40px rgba(124, 58, 237, 0.3),
    0 0 80px rgba(124, 58, 237, 0.1);
}
```

---

## 5. Particle Canvas Background

### Connection Lines System
```javascript
class ParticleNetwork {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.particles = [];
    this.connectionDistance = 150;
    
    this.init();
    this.animate();
  }
  
  init() {
    this.resize();
    window.addEventListener('resize', () => this.resize());
    
    // Create particles
    for (let i = 0; i < 100; i++) {
      this.particles.push({
        x: Math.random() * this.canvas.width,
        y: Math.random() * this.canvas.height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        radius: Math.random() * 2 + 1
      });
    }
  }
  
  animate() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    
    // Update and draw particles
    this.particles.forEach((p, i) => {
      p.x += p.vx;
      p.y += p.vy;
      
      // Bounce off edges
      if (p.x < 0 || p.x > this.canvas.width) p.vx *= -1;
      if (p.y < 0 || p.y > this.canvas.height) p.vy *= -1;
      
      // Draw particle
      this.ctx.beginPath();
      this.ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      this.ctx.fillStyle = 'rgba(0, 240, 200, 0.5)';
      this.ctx.fill();
      
      // Draw connections
      for (let j = i + 1; j < this.particles.length; j++) {
        const p2 = this.particles[j];
        const dx = p.x - p2.x;
        const dy = p.y - p2.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        
        if (dist < this.connectionDistance) {
          this.ctx.beginPath();
          this.ctx.strokeStyle = `rgba(0, 240, 200, ${1 - dist / this.connectionDistance})`;
          this.ctx.lineWidth = 0.5;
          this.ctx.moveTo(p.x, p.y);
          this.ctx.lineTo(p2.x, p2.y);
          this.ctx.stroke();
        }
      }
    });
    
    requestAnimationFrame(() => this.animate());
  }
}
```

---

## 6. Floating Orb Components

### Radial Gradient Orbs
```css
.floating-orb {
  position: absolute;
  border-radius: 50%;
  background: radial-gradient(
    circle at 30% 30%,
    rgba(0, 240, 200, 0.8) 0%,
    rgba(0, 240, 200, 0.2) 40%,
    transparent 70%
  );
  filter: blur(40px);
  animation: float 8s ease-in-out infinite;
  pointer-events: none;
}

.orb-small {
  width: 200px;
  height: 200px;
  background: radial-gradient(
    circle at 30% 30%,
    rgba(124, 58, 237, 0.6) 0%,
    rgba(124, 58, 237, 0.1) 50%,
    transparent 70%
  );
}

.orb-large {
  width: 400px;
  height: 400px;
  animation-delay: -2s;
}
```

---

## 7. Scroll-Triggered Reveals

### Intersection Observer Pattern
```javascript
// React Hook for Scroll Reveal
function useScrollReveal() {
  const ref = useRef(null);
  const [isVisible, setIsVisible] = useState(false);
  
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
          observer.unobserve(entry.target);
        }
      },
      { threshold: 0.1, rootMargin: '-50px' }
    );
    
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  
  return [ref, isVisible];
}

// Usage in component
const [ref, isVisible] = useScrollReveal();

<div 
  ref={ref}
  className={`reveal-section ${isVisible ? 'visible' : ''}`}
>
  {children}
</div>
```

### CSS for Reveals
```css
.reveal-section {
  opacity: 0;
  transform: translateY(60px);
  transition: all 0.8s cubic-bezier(0.23, 1, 0.32, 1);
}

.reveal-section.visible {
  opacity: 1;
  transform: translateY(0);
}

.stagger-1 { transition-delay: 0.1s; }
.stagger-2 { transition-delay: 0.2s; }
.stagger-3 { transition-delay: 0.3s; }
```

---

## 8. Color System

### Core Palette
```css
:root {
  /* Backgrounds */
  --bg-primary: #020817;
  --bg-secondary: #0a1128;
  --bg-tertiary: #111827;
  
  /* Neon Accents */
  --neon-teal: #00f0c8;
  --neon-violet: #7c3aed;
  --neon-amber: #f59e0b;
  --neon-pink: #ec4899;
  
  /* Glass */
  --glass-bg: rgba(255, 255, 255, 0.05);
  --glass-border: rgba(255, 255, 255, 0.1);
  --glass-blur: 20px;
  
  /* Text */
  --text-primary: #f8fafc;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  
  /* Gradients */
  --gradient-primary: linear-gradient(135deg, #00f0c8 0%, #7c3aed 100%);
  --gradient-glow: radial-gradient(circle, rgba(0,240,200,0.3) 0%, transparent 70%);
}
```

---

## 9. Typography System

### Font Pairing
```css
/* Import fonts */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=Fira+Code:wght@300;400;500;600&display=swap');

/* Headings - Syne */
.font-display {
  font-family: 'Syne', sans-serif;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.1;
}

/* Code/Mono - Fira Code */
.font-mono {
  font-family: 'Fira Code', monospace;
  font-weight: 400;
  letter-spacing: -0.01em;
}

/* Responsive Typography */
.text-hero {
  font-size: clamp(2.5rem, 8vw, 6rem);
  font-weight: 800;
}

.text-h1 {
  font-size: clamp(2rem, 5vw, 4rem);
  font-weight: 700;
}

.text-h2 {
  font-size: clamp(1.5rem, 4vw, 3rem);
  font-weight: 600;
}
```

---

## 10. Performance Optimization

### GPU Acceleration
```css
/* Always use transform3d for GPU acceleration */
.hardware-accelerated {
  transform: translate3d(0, 0, 0);
  will-change: transform, opacity;
}

/* Avoid layout thrashing */
.no-layout-shift {
  contain: layout paint;
}

/* Optimize animations */
@keyframes efficient-float {
  0%, 100% { transform: translate3d(0, 0, 0); }
  50% { transform: translate3d(0, -20px, 0); }
}
```

### React Optimization
```javascript
// Memoize expensive components
const MemoizedCanvas = React.memo(CanvasComponent);

// Use requestAnimationFrame for smooth animations
useEffect(() => {
  let rafId;
  const animate = () => {
    // Update logic
    rafId = requestAnimationFrame(animate);
  };
  rafId = requestAnimationFrame(animate);
  return () => cancelAnimationFrame(rafId);
}, []);

// Lazy load heavy components
const ThreeScene = lazy(() => import('./ThreeScene'));
```

---

## 11. Component Patterns

### Animated Counter
```javascript
function AnimatedCounter({ from, to, duration = 2000 }) {
  const [count, setCount] = useState(from);
  
  useEffect(() => {
    const startTime = Date.now();
    const animate = () => {
      const progress = Math.min((Date.now() - startTime) / duration, 1);
      const easeOut = 1 - Math.pow(1 - progress, 3);
      setCount(Math.floor(from + (to - from) * easeOut));
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [from, to, duration]);
  
  return <span>{count}</span>;
}
```

### Progress Ring
```javascript
function ProgressRing({ progress, size = 120, stroke = 8 }) {
  const radius = (size - stroke) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (progress / 100) * circumference;
  
  return (
    <svg width={size} height={size} className="progress-ring">
      <circle
        stroke="rgba(255,255,255,0.1)"
        strokeWidth={stroke}
        fill="transparent"
        r={radius}
        cx={size/2}
        cy={size/2}
      />
      <circle
        stroke="#00f0c8"
        strokeWidth={stroke}
        strokeDasharray={circumference}
        strokeDashoffset={offset}
        strokeLinecap="round"
        fill="transparent"
        r={radius}
        cx={size/2}
        cy={size/2}
        className="progress-ring-circle"
      />
    </svg>
  );
}
```

---

## 12. Mobile Responsiveness

### Grid System
```css
.responsive-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}

@media (max-width: 768px) {
  .responsive-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .text-hero {
    font-size: 2.5rem;
  }
  
  .hide-mobile {
    display: none;
  }
}
```

---

## 13. Accessibility

### Focus States
```css
.focus-visible:focus {
  outline: 2px solid #00f0c8;
  outline-offset: 4px;
}

.button-primary:focus-visible {
  box-shadow: 
    0 0 0 2px #020817,
    0 0 0 4px #00f0c8;
}
```

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## Quick Reference Checklist

- [ ] Three.js scene with wireframe geometry
- [ ] Particle field with connection lines
- [ ] CSS3D perspective transforms
- [ ] Glassmorphism cards with blur
- [ ] Neon glow effects (teal + violet)
- [ ] CSS keyframe animations
- [ ] Scroll-triggered reveals
- [ ] Floating orbs with gradients
- [ ] Syne + Fira Code fonts
- [ ] GPU-accelerated transforms
- [ ] Mobile responsive grid
- [ ] Accessibility focus states
- [ ] Reduced motion support

---

*Skill Version: 1.0 | Last Updated: 2026-02-28*
