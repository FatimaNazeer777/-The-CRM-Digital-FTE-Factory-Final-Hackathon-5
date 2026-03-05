/**
 * FlowSync Customer Success FTE - 3D Animated Website
 * 
 * A production-grade, agency-quality React component featuring:
 * - Three.js r128 3D scenes with wireframe geometries
 * - Glassmorphism + Neon Glow aesthetic
 * - CSS3D transforms and perspective
 * - Particle canvas backgrounds with connection lines
 * - Scroll-triggered reveal animations
 * - Fully responsive design
 * 
 * @version 1.0.0
 * @author FlowSync Engineering
 */

import React, { useState, useEffect, useRef, useCallback } from 'react';
import * as THREE from 'three';

// ============================================================================
// STYLES (Injected as <style> tag)
// ============================================================================

const styles = `
/* ============================================================================
   ROOT VARIABLES & RESET
   ============================================================================ */
:root {
  /* Colors */
  --bg-primary: #020817;
  --bg-secondary: #0a1128;
  --bg-tertiary: #111827;
  --neon-teal: #00f0c8;
  --neon-violet: #7c3aed;
  --neon-amber: #f59e0b;
  --neon-pink: #ec4899;
  --text-primary: #f8fafc;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --glass-bg: rgba(255, 255, 255, 0.05);
  --glass-border: rgba(255, 255, 255, 0.1);
  
  /* Typography */
  --font-display: 'Syne', sans-serif;
  --font-mono: 'Fira Code', monospace;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  font-family: var(--font-display);
  background: var(--bg-primary);
  color: var(--text-primary);
  overflow-x: hidden;
  line-height: 1.6;
}

/* ============================================================================
   TYPOGRAPHY
   ============================================================================ */
.text-hero {
  font-size: clamp(2.5rem, 8vw, 6rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.1;
  background: linear-gradient(135deg, #fff 0%, var(--neon-teal) 50%, var(--neon-violet) 100%);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradient-shift 8s ease infinite;
}

.text-h1 {
  font-size: clamp(2rem, 5vw, 4rem);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.text-h2 {
  font-size: clamp(1.5rem, 4vw, 3rem);
  font-weight: 600;
}

.text-mono {
  font-family: var(--font-mono);
  font-size: 0.9rem;
  letter-spacing: -0.01em;
}

/* ============================================================================
   ANIMATIONS
   ============================================================================ */
@keyframes gradient-shift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes float {
  0%, 100% { transform: translate3d(0, 0, 0); }
  50% { transform: translate3d(0, -30px, 0); }
}

@keyframes pulse-glow {
  0%, 100% { opacity: 0.5; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.1); }
}

@keyframes reveal-up {
  from { opacity: 0; transform: translate3d(0, 60px, 0); }
  to { opacity: 1; transform: translate3d(0, 0, 0); }
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

@keyframes rotate-3d {
  from { transform: rotate3d(0, 1, 0, 0deg); }
  to { transform: rotate3d(0, 1, 0, 360deg); }
}

@keyframes confetti-fall {
  0% { transform: translateY(-100vh) rotate(0deg); opacity: 1; }
  100% { transform: translateY(100vh) rotate(720deg); opacity: 0; }
}

/* ============================================================================
   GLASSMORPHISM COMPONENTS
   ============================================================================ */
.glass-card {
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--glass-border);
  border-radius: 24px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
  transition: all 0.3s cubic-bezier(0.23, 1, 0.32, 1);
}

.glass-card:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(0, 240, 200, 0.3);
  box-shadow: 
    0 12px 48px rgba(0, 240, 200, 0.15),
    inset 0 1px 0 rgba(255, 255, 255, 0.2);
  transform: translate3d(0, -5px, 0);
}

.glass-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(2, 8, 23, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--glass-border);
}

/* ============================================================================
   NEON EFFECTS
   ============================================================================ */
.neon-text {
  color: var(--neon-teal);
  text-shadow: 
    0 0 10px rgba(0, 240, 200, 0.5),
    0 0 20px rgba(0, 240, 200, 0.3),
    0 0 40px rgba(0, 240, 200, 0.2);
}

.neon-glow {
  box-shadow: 
    0 0 20px rgba(0, 240, 200, 0.5),
    0 0 40px rgba(0, 240, 200, 0.3),
    0 0 80px rgba(0, 240, 200, 0.1);
}

.neon-glow-violet {
  box-shadow: 
    0 0 20px rgba(124, 58, 237, 0.5),
    0 0 40px rgba(124, 58, 237, 0.3),
    0 0 80px rgba(124, 58, 237, 0.1);
}

/* ============================================================================
   3D CARD TRANSFORMS
   ============================================================================ */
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

.card-content-3d {
  transform: translateZ(40px);
}

/* ============================================================================
   SCROLL REVEAL
   ============================================================================ */
.reveal-section {
  opacity: 0;
  transform: translate3d(0, 60px, 0);
  transition: all 0.8s cubic-bezier(0.23, 1, 0.32, 1);
}

.reveal-section.visible {
  opacity: 1;
  transform: translate3d(0, 0, 0);
}

.stagger-1 { transition-delay: 0.1s; }
.stagger-2 { transition-delay: 0.2s; }
.stagger-3 { transition-delay: 0.3s; }
.stagger-4 { transition-delay: 0.4s; }

/* ============================================================================
   PROGRESS RING
   ============================================================================ */
.progress-ring {
  transform: rotate(-90deg);
  transform-origin: 50% 50%;
}

.progress-ring-circle {
  transition: stroke-dashoffset 1s ease-in-out;
  stroke-linecap: round;
}

/* ============================================================================
   FORM STYLES
   ============================================================================ */
.input-glass {
  width: 100%;
  padding: 14px 18px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--glass-border);
  border-radius: 12px;
  color: var(--text-primary);
  font-family: var(--font-display);
  font-size: 1rem;
  transition: all 0.3s ease;
}

.input-glass:focus {
  outline: none;
  border-color: var(--neon-teal);
  background: rgba(255, 255, 255, 0.05);
  box-shadow: 0 0 0 3px rgba(0, 240, 200, 0.1);
}

.input-glass.error {
  border-color: var(--neon-pink);
  animation: shake 0.5s ease;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20%, 60% { transform: translateX(-10px); }
  40%, 80% { transform: translateX(10px); }
}

.btn-primary {
  padding: 16px 32px;
  background: linear-gradient(135deg, var(--neon-teal) 0%, var(--neon-violet) 100%);
  border: none;
  border-radius: 12px;
  color: var(--bg-primary);
  font-family: var(--font-display);
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.btn-primary:hover {
  transform: translate3d(0, -3px, 0);
  box-shadow: 
    0 10px 40px rgba(0, 240, 200, 0.4),
    0 0 80px rgba(124, 58, 237, 0.2);
}

.btn-primary:active {
  transform: translate3d(0, 0, 0);
}

/* ============================================================================
   TABS
   ============================================================================ */
.tab-button {
  padding: 12px 24px;
  background: transparent;
  border: 1px solid var(--glass-border);
  border-radius: 12px;
  color: var(--text-secondary);
  font-family: var(--font-display);
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.tab-button.active {
  background: var(--neon-teal);
  color: var(--bg-primary);
  border-color: var(--neon-teal);
  box-shadow: 0 0 20px rgba(0, 240, 200, 0.4);
}

/* ============================================================================
   ARCHITECTURE DIAGRAM
   ============================================================================ */
.arch-node {
  transition: all 0.3s ease;
  cursor: pointer;
}

.arch-node:hover {
  filter: drop-shadow(0 0 20px var(--neon-teal));
}

.arch-connection {
  stroke-dasharray: 10;
  animation: dash-flow 30s linear infinite;
}

@keyframes dash-flow {
  to { stroke-dashoffset: -1000; }
}

/* ============================================================================
   CONFETTI
   ============================================================================ */
.confetti {
  position: fixed;
  width: 10px;
  height: 10px;
  pointer-events: none;
  z-index: 9999;
  animation: confetti-fall 3s ease-out forwards;
}

/* ============================================================================
   RESPONSIVE
   ============================================================================ */
@media (max-width: 768px) {
  .hide-mobile { display: none; }
  .text-hero { font-size: 2.5rem; }
  .text-h1 { font-size: 2rem; }
  .grid-3 { grid-template-columns: 1fr; }
  .grid-2 { grid-template-columns: 1fr; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

/* ============================================================================
   UTILITY CLASSES
   ============================================================================ */
.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
}

.section {
  padding: 120px 0;
}

.grid-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.grid-2 {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.flex-center {
  display: flex;
  align-items: center;
  justify-content: center;
}

.text-center { text-align: center; }
.text-gradient {
  background: var(--gradient-primary);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.mt-2 { margin-top: 0.5rem; }
.mt-4 { margin-top: 1rem; }
.mt-8 { margin-top: 2rem; }
.mb-4 { margin-bottom: 1rem; }
.mb-8 { margin-bottom: 2rem; }
`;

// ============================================================================
// THREE.JS BACKGROUND COMPONENT
// ============================================================================

const ThreeBackground = () => {
  const canvasRef = useRef(null);
  
  useEffect(() => {
    if (!canvasRef.current) return;
    
    // Scene setup
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ canvas: canvasRef.current, antialias: true, alpha: true });
    
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    
    // Wireframe Icosahedron
    const geometry = new THREE.IcosahedronGeometry(2, 1);
    const material = new THREE.MeshBasicMaterial({ 
      color: 0x00f0c8,
      wireframe: true,
      transparent: true,
      opacity: 0.3
    });
    const sphere = new THREE.Mesh(geometry, material);
    scene.add(sphere);
    
    // Particle field
    const particlesGeometry = new THREE.BufferGeometry();
    const particlesCount = 1500;
    const posArray = new Float32Array(particlesCount * 3);
    
    for(let i = 0; i < particlesCount * 3; i++) {
      posArray[i] = (Math.random() - 0.5) * 20;
    }
    
    particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
    
    const particlesMaterial = new THREE.PointsMaterial({
      size: 0.02,
      color: 0x7c3aed,
      transparent: true,
      opacity: 0.8,
      blending: THREE.AdditiveBlending
    });
    
    const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
    scene.add(particlesMesh);
    
    camera.position.z = 5;
    
    // Animation
    let animationId;
    const animate = () => {
      animationId = requestAnimationFrame(animate);
      sphere.rotation.x += 0.001;
      sphere.rotation.y += 0.002;
      particlesMesh.rotation.y -= 0.0005;
      renderer.render(scene, camera);
    };
    animate();
    
    // Resize handler
    const handleResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', handleResize);
    
    return () => {
      cancelAnimationFrame(animationId);
      window.removeEventListener('resize', handleResize);
      renderer.dispose();
      geometry.dispose();
      material.dispose();
      particlesGeometry.dispose();
      particlesMaterial.dispose();
    };
  }, []);
  
  return (
    <canvas 
      ref={canvasRef} 
      style={{ position: 'fixed', top: 0, left: 0, zIndex: 0, pointerEvents: 'none' }}
    />
  );
};

// ============================================================================
// PARTICLE CANVAS COMPONENT
// ============================================================================

const ParticleCanvas = () => {
  const canvasRef = useRef(null);
  
  useEffect(() => {
    if (!canvasRef.current) return;
    
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    const particles = [];
    const connectionDistance = 150;
    
    // Create particles
    for (let i = 0; i < 80; i++) {
      particles.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        radius: Math.random() * 2 + 1
      });
    }
    
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      particles.forEach((p, i) => {
        p.x += p.vx;
        p.y += p.vy;
        
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
        
        // Draw particle
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(0, 240, 200, 0.5)';
        ctx.fill();
        
        // Draw connections
        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dx = p.x - p2.x;
          const dy = p.y - p2.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          
          if (dist < connectionDistance) {
            ctx.beginPath();
            ctx.strokeStyle = \`rgba(0, 240, 200, \${1 - dist / connectionDistance})\`;
            ctx.lineWidth = 0.5;
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.stroke();
          }
        }
      });
      
      requestAnimationFrame(animate);
    };
    animate();
    
    const handleResize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', handleResize);
    
    return () => window.removeEventListener('resize', handleResize);
  }, []);
  
  return (
    <canvas 
      ref={canvasRef}
      style={{ position: 'absolute', top: 0, left: 0, zIndex: 1, opacity: 0.4 }}
    />
  );
};

// ============================================================================
// ANIMATED COUNTER COMPONENT
// ============================================================================

const AnimatedCounter = ({ from, to, duration = 2000, suffix = '' }) => {
  const [count, setCount] = useState(from);
  
  useEffect(() => {
    const startTime = Date.now();
    let animationFrame;
    
    const animate = () => {
      const progress = Math.min((Date.now() - startTime) / duration, 1);
      const easeOut = 1 - Math.pow(1 - progress, 3);
      setCount(Math.floor(from + (to - from) * easeOut));
      
      if (progress < 1) {
        animationFrame = requestAnimationFrame(animate);
      }
    };
    
    animationFrame = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(animationFrame);
  }, [from, to, duration]);
  
  return <span>{count.toLocaleString()}{suffix}</span>;
};

// ============================================================================
// PROGRESS RING COMPONENT
// ============================================================================

const ProgressRing = ({ progress, size = 80, stroke = 6 }) => {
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
};

// ============================================================================
// SCROLL REVEAL HOOK
// ============================================================================

const useScrollReveal = () => {
  const ref = useRef(null);
  const [isVisible, setIsVisible] = useState(false);
  
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
          if (ref.current) observer.unobserve(ref.current);
        }
      },
      { threshold: 0.1, rootMargin: '-50px' }
    );
    
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  
  return [ref, isVisible];
};

// ============================================================================
// SUPPORT FORM COMPONENT
// ============================================================================

const SupportForm = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    category: 'technical',
    priority: 'medium',
    message: ''
  });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);
  const [ticketId, setTicketId] = useState(null);
  const [confetti, setConfetti] = useState([]);
  
  const validate = () => {
    const newErrors = {};
    if (!formData.name.trim()) newErrors.name = 'Name is required';
    if (!formData.email.trim()) newErrors.email = 'Email is required';
    else if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(formData.email)) newErrors.email = 'Invalid email';
    if (!formData.subject.trim()) newErrors.subject = 'Subject is required';
    if (!formData.message.trim()) newErrors.message = 'Message is required';
    else if (formData.message.length < 10) newErrors.message = 'Message too short';
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;
    
    setIsSubmitting(true);
    
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Generate ticket ID
    const newTicketId = \`TKT-\${Date.now().toString(36).toUpperCase()}\`;
    setTicketId(newTicketId);
    setIsSubmitting(false);
    setIsSuccess(true);
    
    // Create confetti
    const colors = ['#00f0c8', '#7c3aed', '#f59e0b', '#ec4899'];
    const newConfetti = Array.from({ length: 50 }, (_, i) => ({
      id: i,
      left: Math.random() * 100 + '%',
      background: colors[Math.floor(Math.random() * colors.length)],
      animationDelay: Math.random() * 0.5 + 's'
    }));
    setConfetti(newConfetti);
  };
  
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };
  
  if (isSuccess) {
    return (
      <div className="glass-card" style={{ padding: '48px', textAlign: 'center', position: 'relative', overflow: 'hidden' }}>
        {confetti.map(c => (
          <div
            key={c.id}
            className="confetti"
            style={{
              left: c.left,
              background: c.background,
              animationDelay: c.animationDelay
            }}
          />
        ))}
        
        <div style={{ fontSize: '4rem', marginBottom: '24px' }}>🎉</div>
        <h3 className="text-h2 neon-text" style={{ marginBottom: '16px' }}>Ticket Created!</h3>
        <p className="text-mono" style={{ color: 'var(--text-secondary)', marginBottom: '32px' }}>
          Ticket ID: <span className="neon-text" style={{ fontSize: '1.2rem' }}>{ticketId}</span>
        </p>
        <p style={{ color: 'var(--text-secondary)' }}>
          We'll respond within 24 hours. Check your email for updates.
        </p>
        <button 
          className="btn-primary" 
          style={{ marginTop: '32px' }}
          onClick={() => { setIsSuccess(false); setFormData({ name: '', email: '', subject: '', category: 'technical', priority: 'medium', message: '' }); setTicketId(null); setConfetti([]); }}
        >
          Submit Another Ticket
        </button>
      </div>
    );
  }
  
  return (
    <form onSubmit={handleSubmit} className="glass-card" style={{ padding: '40px' }}>
      <div className="grid-2" style={{ gap: '16px', marginBottom: '16px' }}>
        <div>
          <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Name *</label>
          <input
            type="text"
            name="name"
            value={formData.name}
            onChange={handleChange}
            className={\`input-glass \${errors.name ? 'error' : ''}\`}
            placeholder="John Doe"
          />
          {errors.name && <p style={{ color: 'var(--neon-pink)', fontSize: '0.8rem', marginTop: '4px' }}>{errors.name}</p>}
        </div>
        <div>
          <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Email *</label>
          <input
            type="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            className={\`input-glass \${errors.email ? 'error' : ''}\`}
            placeholder="john@company.com"
          />
          {errors.email && <p style={{ color: 'var(--neon-pink)', fontSize: '0.8rem', marginTop: '4px' }}>{errors.email}</p>}
        </div>
      </div>
      
      <div style={{ marginBottom: '16px' }}>
        <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Subject *</label>
        <input
          type="text"
          name="subject"
          value={formData.subject}
          onChange={handleChange}
          className={\`input-glass \${errors.subject ? 'error' : ''}\`}
          placeholder="How can we help?"
        />
        {errors.subject && <p style={{ color: 'var(--neon-pink)', fontSize: '0.8rem', marginTop: '4px' }}>{errors.subject}</p>}
      </div>
      
      <div className="grid-2" style={{ gap: '16px', marginBottom: '16px' }}>
        <div>
          <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Category</label>
          <select name="category" value={formData.category} onChange={handleChange} className="input-glass">
            <option value="technical">Technical Support</option>
            <option value="billing">Billing</option>
            <option value="integration">Integration</option>
            <option value="feature">Feature Request</option>
            <option value="other">Other</option>
          </select>
        </div>
        <div>
          <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Priority</label>
          <select name="priority" value={formData.priority} onChange={handleChange} className="input-glass">
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>
        </div>
      </div>
      
      <div style={{ marginBottom: '24px' }}>
        <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)' }}>Message *</label>
        <textarea
          name="message"
          value={formData.message}
          onChange={handleChange}
          className={\`input-glass \${errors.message ? 'error' : ''}\`}
          placeholder="Describe your issue in detail..."
          rows={5}
          style={{ resize: 'vertical' }}
        />
        {errors.message && <p style={{ color: 'var(--neon-pink)', fontSize: '0.8rem', marginTop: '4px' }}>{errors.message}</p>}
      </div>
      
      <button type="submit" className="btn-primary" style={{ width: '100%' }} disabled={isSubmitting}>
        {isSubmitting ? 'Submitting...' : 'Submit Ticket'}
      </button>
    </form>
  );
};

// ============================================================================
// MAIN APP COMPONENT
// ============================================================================

export default function FlowSyncWebsite() {
  const [activeTab, setActiveTab] = useState('gmail');
  const [navScrolled, setNavScrolled] = useState(false);
  
  // Scroll reveal refs
  const [heroRef, heroVisible] = useScrollReveal();
  const [channelsRef, channelsVisible] = useScrollReveal();
  const [requirementsRef, requirementsVisible] = useScrollReveal();
  const [setupRef, setupVisible] = useScrollReveal();
  const [formRef, formVisible] = useScrollReveal();
  const [architectureRef, architectureVisible] = useScrollReveal();
  
  // Nav scroll effect
  useEffect(() => {
    const handleScroll = () => setNavScrolled(window.scrollY > 50);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);
  
  const requirements = [
    { id: 1, name: 'Multi-channel Support', done: true },
    { id: 2, name: 'Conversation Memory', done: true },
    { id: 3, name: 'Sentiment Analysis', done: true },
    { id: 4, name: 'Escalation Rules', done: true },
    { id: 5, name: 'Knowledge Base Search', done: true },
    { id: 6, name: '5 MCP Tools', done: true },
    { id: 7, name: 'PostgreSQL Schema', done: true },
    { id: 8, name: 'Kafka Integration', done: true },
    { id: 9, name: 'FastAPI Server', done: true },
    { id: 10, name: 'Docker Compose', done: true },
    { id: 11, name: 'Kubernetes Manifests', done: true },
    { id: 12, name: 'Channel Handlers', done: true },
    { id: 13, name: 'Test Suite (27 tests)', done: true },
    { id: 14, name: 'Load Testing', done: true },
    { id: 15, name: 'Skills Manifest', done: true },
    { id: 16, name: 'Discovery Log', done: true },
    { id: 17, name: 'Transition Checklist', done: true },
    { id: 18, name: 'Beautiful UI Dashboard', done: true },
  ];
  
  const completedCount = requirements.filter(r => r.done).length;
  const progressPercent = (completedCount / requirements.length) * 100;
  
  return (
    <>
      <style>{styles}</style>
      
      {/* Import Fonts */}
      <link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=Fira+Code:wght@300;400;500;600&display=swap" rel="stylesheet" />
      
      {/* Three.js Background */}
      <ThreeBackground />
      
      {/* Navigation */}
      <nav className={\`glass-nav \${navScrolled ? 'neon-glow' : ''}\`} style={{ transition: 'all 0.3s ease' }}>
        <div className="container" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px 24px' }}>
          <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>
            <span className="neon-text">Flow</span>Sync
          </div>
          <div style={{ display: 'flex', gap: '32px' }}>
            {['Features', 'Channels', 'Requirements', 'Setup', 'Contact'].map(item => (
              <a 
                key={item}
                href={\`#\${item.toLowerCase()}\`}
                style={{ color: 'var(--text-secondary)', textDecoration: 'none', transition: 'color 0.3s' }}
                onMouseEnter={(e) => e.target.style.color = 'var(--neon-teal)'}
                onMouseLeave={(e) => e.target.style.color = 'var(--text-secondary)'}
              >
                {item}
              </a>
            ))}
          </div>
        </div>
      </nav>
      
      {/* Hero Section */}
      <section 
        ref={heroRef}
        className={\`reveal-section \${heroVisible ? 'visible' : ''}\`}
        style={{ 
          minHeight: '100vh', 
          display: 'flex', 
          alignItems: 'center', 
          position: 'relative',
          zIndex: 2
        }}
      >
        <ParticleCanvas />
        <div className="container" style={{ position: 'relative', zIndex: 3 }}>
          <div style={{ maxWidth: '900px' }}>
            <h1 className="text-hero" style={{ marginBottom: '24px' }}>
              24/7 AI Customer Success Agent
            </h1>
            <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', marginBottom: '48px', lineHeight: 1.8 }}>
              Handle support across <span className="neon-text">Email</span>, <span className="neon-text">WhatsApp</span>, and <span className="neon-text">Web Form</span> simultaneously. 
              Resolve <span className="neon-text">60%+ of tickets</span> automatically with intelligent escalation.
            </p>
            
            <div className="grid-3" style={{ marginBottom: '48px' }}>
              <div className="glass-card" style={{ padding: '24px', textAlign: 'center' }}>
                <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--neon-teal)' }}>
                  $<AnimatedCounter from={75} to={1} suffix="K" />
                </div>
                <div style={{ color: 'var(--text-secondary)', marginTop: '8px' }}>Cost Reduction</div>
              </div>
              <div className="glass-card" style={{ padding: '24px', textAlign: 'center' }}>
                <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--neon-violet)' }}>
                  <AnimatedCounter from={0} to={24} suffix="/7" />
                </div>
                <div style={{ color: 'var(--text-secondary)', marginTop: '8px' }}
