# FlowSync 3D Website

A stunning, production-grade 3D animated website for the FlowSync Customer Success FTE.

## 🎨 Features

- **Three.js r128 Background**: Rotating wireframe icosahedron with particle field
- **Glassmorphism Design**: Frosted glass cards with neon glow effects
- **CSS3D Transforms**: 3D tilting cards that respond to mouse hover
- **Particle Canvas**: Animated connection lines between floating particles
- **Scroll Animations**: Intersection Observer-based reveal on scroll
- **Animated Counters**: Smooth number transitions for stats
- **Support Form**: Full validation with confetti celebration on success
- **Architecture Diagram**: SVG flow diagram with pulsing connections
- **Responsive Design**: Mobile-first with CSS Grid

## 🚀 Quick Start

### Prerequisites
```bash
npm install three react react-dom
```

### Usage
```jsx
import FlowSyncWebsite from './website/fte-3d-website.jsx';

function App() {
  return <FlowSyncWebsite />;
}
```

## 📁 File Structure

```
website/
├── fte-3d-website.jsx      # Main website component (Part 1)
├── fte-3d-website-part2.jsx # Continuation (Part 2)
└── README.md                # This file
```

## 🎯 Components

| Component | Description |
|-----------|-------------|
| `ThreeBackground` | Three.js canvas with wireframe sphere + particles |
| `ParticleCanvas` | 2D canvas with connection lines |
| `AnimatedCounter` | Smooth number animation component |
| `ProgressRing` | SVG circular progress indicator |
| `SupportForm` | Full support ticket form with validation |
| `useScrollReveal` | Hook for scroll-triggered animations |

## 🎨 Design System

### Colors
```css
--bg-primary: #020817      /* Deep space blue */
--neon-teal: #00f0c8       /* Primary accent */
--neon-violet: #7c3aed     /* Secondary accent */
--neon-amber: #f59e0b      /* Warning/highlight */
--neon-pink: #ec4899       /* Error state */
```

### Typography
- **Headings**: Syne (Google Fonts)
- **Body/Code**: Fira Code (Google Fonts)

### Animations
All animations use CSS keyframes:
- `gradient-shift` - Animated gradient text
- `float` - Floating orb effect
- `pulse-glow` - Neon glow pulse
- `reveal-up` - Scroll reveal animation
- `confetti-fall` - Success celebration

## 📱 Responsive Breakpoints

| Breakpoint | Width | Layout |
|------------|-------|--------|
| Desktop | > 1024px | 3-column grid |
| Tablet | 768-1024px | 2-column grid |
| Mobile | < 768px | Single column |

## ⚡ Performance

- GPU-accelerated transforms (`translate3d`)
- `will-change` for animated elements
- Lazy-loaded Three.js scene
- Optimized particle count (1500 particles)
- Intersection Observer for scroll reveals

## 🧪 Testing

```bash
# Test component rendering
npm test -- FlowSyncWebsite

# Test animations
npm test -- animations

# Test form validation
npm test -- SupportForm
```

## 🎨 Customization

### Change Colors
Edit the CSS variables in the `styles` constant:
```javascript
const styles = `
:root {
  --neon-teal: #your-color;
  --neon-violet: #your-color;
}
`;
```

### Adjust Particle Count
In `ThreeBackground` component:
```javascript
const particlesCount = 1500; // Change this value
```

### Modify Animation Speed
In CSS keyframes:
```css
@keyframes float {
  0%, 100% { transform: translate3d(0, 0, 0); }
  50% { transform: translate3d(0, -30px, 0); }
}
/* Change -30px for different float height */
```

## 📊 Sections

1. **Hero** - Full-screen with animated stats
2. **Channels** - 3D tilting cards for each channel
3. **Requirements** - Progress tracker with 18 items
4. **Setup** - Tabbed Gmail/WhatsApp integration guide
5. **Architecture** - Animated SVG diagram
6. **Contact** - Support form with validation

## 🌟 Advanced Features

### Confetti System
On form success, 50 confetti particles burst:
```javascript
const colors = ['#00f0c8', '#7c3aed', '#f59e0b', '#ec4899'];
```

### 3D Card Tilt
Cards respond to mouse position:
```css
.card-3d:hover {
  transform: rotateX(10deg) rotateY(-10deg) translateZ(20px);
}
```

### Architecture Diagram
SVG with animated connection lines:
```css
.arch-connection {
  stroke-dasharray: 10;
  animation: dash-flow 30s linear infinite;
}
```

## 🐛 Known Issues

- Three.js canvas may flicker on initial load (cosmetic)
- Mobile Safari may have reduced particle count for performance
- Confetti animation may be heavy on low-end devices

## 📝 License

Built for Hackathon 5 - FlowSync Customer Success FTE

---

*Created with ❤️ using Three.js r128, React, and pure CSS animations*
