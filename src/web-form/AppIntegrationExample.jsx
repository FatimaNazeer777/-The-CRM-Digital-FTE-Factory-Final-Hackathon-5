/**
 * FlowSync CRM - Complete App Integration Example
 * 
 * This file shows how to integrate the ChannelAgentSelector
 * into your existing React application.
 */

import React, { useState, useEffect } from 'react';
import ChannelAgentSelector from './web-form/ChannelAgentSelector';

// ============================================================================
// EXAMPLE: Full App with Channel Agent Selector
// ============================================================================

export default function App() {
  const [scrolled, setScrolled] = useState(false);

  // Handle scroll for navbar effect
  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 100);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #020817 0%, #0a1128 100%)',
      color: '#f8fafc',
      fontFamily: 'Syne, sans-serif',
    }}>
      {/* Navbar */}
      <nav style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        zIndex: 10000,
        background: scrolled ? 'rgba(2, 8, 23, 0.95)' : 'rgba(2, 8, 23, 0.7)',
        backdropFilter: 'blur(50px)',
        WebkitBackdropFilter: 'blur(50px)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
        padding: '20px 0',
        transition: 'all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
      }}>
        <div style={{
          maxWidth: '1400px',
          margin: '0 auto',
          padding: '0 24px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <div style={{
              width: '48px',
              height: '48px',
              background: 'linear-gradient(135deg, #00f0c8, #7c3aed)',
              borderRadius: '14px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.8rem',
              boxShadow: '0 0 50px rgba(0, 240, 200, 0.6)',
            }}>
              🤖
            </div>
            <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>
              <span style={{ color: '#00f0c8', textShadow: '0 0 30px rgba(0, 240, 200, 0.8)' }}>Flow</span>Sync
              <span style={{ fontSize: '0.85rem', color: '#94a3b8', marginLeft: '8px' }}>AI</span>
            </div>
          </div>
          <div style={{ display: 'flex', gap: '40px' }}>
            <a href="#agents" style={{ color: '#94a3b8', textDecoration: 'none', transition: 'color 0.3s', fontWeight: 600 }}>Agents</a>
            <a href="#requirements" style={{ color: '#94a3b8', textDecoration: 'none', transition: 'color 0.3s', fontWeight: 600 }}>Features</a>
            <a href="#contact" style={{ color: '#94a3b8', textDecoration: 'none', transition: 'color 0.3s', fontWeight: 600 }}>Contact</a>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        position: 'relative',
        zIndex: 2,
        paddingTop: '100px',
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '0 24px' }}>
          <div style={{ maxWidth: '900px' }}>
            <div style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '14px',
              padding: '12px 24px',
              background: 'rgba(0, 240, 200, 0.12)',
              borderRadius: '50px',
              border: '2px solid rgba(0, 240, 200, 0.5)',
              marginBottom: '28px',
              boxShadow: '0 0 50px rgba(0, 240, 200, 0.3)',
            }}>
              <span style={{
                width: '12px',
                height: '12px',
                background: '#00f0c8',
                borderRadius: '50%',
                animation: 'pulse-glow 2s infinite',
                boxShadow: '0 0 25px #00f0c8',
              }}></span>
              <span style={{
                color: '#00f0c8',
                fontSize: '0.9rem',
                textTransform: 'uppercase',
                letterSpacing: '2.5px',
                fontWeight: 600,
                textShadow: '0 0 20px rgba(0, 240, 200, 0.5)',
              }}>
                Next-Gen AI Agents
              </span>
            </div>

            <h1 style={{
              fontSize: 'clamp(2rem, 6vw, 4.5rem)',
              fontWeight: 800,
              letterSpacing: '-0.04em',
              lineHeight: 1.2,
              marginBottom: '32px',
              background: 'linear-gradient(135deg, #fff, #00f0c8 15%, #7c3aed 30%, #00b4d8 45%, #ec4899 60%, #f59e0b 75%, #fff 100%)',
              backgroundSize: '400% 400%',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text',
              filter: 'drop-shadow(0 0 50px rgba(0, 240, 200, 0.8)) drop-shadow(0 0 100px rgba(124, 58, 237, 0.5))',
            }}>
              <span style={{ display: 'block' }}>Meet Your</span>
              <span style={{ display: 'block' }}>New AI</span>
              <span style={{ display: 'block' }}>Support Team</span>
            </h1>

            <p style={{
              fontSize: '1.15rem',
              color: '#94a3b8',
              marginBottom: '44px',
              lineHeight: 1.9,
              maxWidth: '620px',
            }}>
              Three specialized <strong style={{ color: '#00f0c8', textShadow: '0 0 30px rgba(0, 240, 200, 0.5)' }}>AI agents</strong> working 24/7 across Email, WhatsApp, and Web.
              Resolving <strong style={{ color: '#f59e0b', textShadow: '0 0 30px rgba(245, 158, 11, 0.5)' }}>80%+ of tickets</strong> instantly.
            </p>

            <div style={{ display: 'flex', gap: '20px', flexWrap: 'wrap' }}>
              <button style={{
                padding: '20px 40px',
                background: 'linear-gradient(135deg, #00f0c8, #7c3aed, #00b4d8)',
                border: 'none',
                borderRadius: '20px',
                color: '#020817',
                fontSize: '1rem',
                fontWeight: 700,
                cursor: 'pointer',
                textTransform: 'uppercase',
                letterSpacing: '2px',
                boxShadow: '0 15px 50px rgba(0, 240, 200, 0.5)',
              }}>
                🚀 Launch Demo
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* ⭐ CHANNEL AGENT SELECTOR - ADD THIS COMPONENT ⭐ */}
      <ChannelAgentSelector />

      {/* Requirements Section (Placeholder) */}
      <section id="requirements" style={{
        padding: '120px 0',
        position: 'relative',
        zIndex: 2,
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '0 24px' }}>
          <h2 style={{
            fontSize: 'clamp(2rem, 5vw, 3.5rem)',
            fontWeight: 700,
            textAlign: 'center',
            marginBottom: '16px',
            background: 'linear-gradient(135deg, #00f0c8, #7c3aed, #00b4d8)',
            backgroundSize: '300% 300%',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text',
          }}>
            18 Features Complete
          </h2>
          <p style={{
            fontSize: '1.2rem',
            color: '#94a3b8',
            textAlign: 'center',
            maxWidth: '800px',
            margin: '0 auto 80px',
            lineHeight: 1.8,
          }}>
            Every feature from the hackathon specification has been implemented and tested.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer style={{
        borderTop: '2px solid rgba(255, 255, 255, 0.06)',
        padding: '80px 0',
        position: 'relative',
        zIndex: 2,
        background: 'rgba(2, 8, 23, 0.5)',
      }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '0 24px' }}>
          <div style={{ textAlign: 'center', color: '#64748b', fontSize: '0.95rem' }}>
            © 2026 FlowSync AI. Built for Hackathon 5.
          </div>
          
          {/* Built with Love Signature */}
          <div style={{
            textAlign: 'center',
            marginTop: '50px',
            paddingTop: '30px',
            borderTop: '1px solid rgba(255, 255, 255, 0.06)',
          }}>
            <p style={{ color: '#94a3b8', fontSize: '1rem', letterSpacing: '1px' }}>
              Built with <span style={{
                color: '#ec4899',
                fontSize: '1.3rem',
                animation: 'pulse-glow 2s infinite',
                display: 'inline-block',
                textShadow: '0 0 30px rgba(236, 72, 153, 0.8)',
              }}>❤️</span> by <span style={{
                background: 'linear-gradient(135deg, #00f0c8, #7c3aed, #ec4899)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                backgroundClip: 'text',
                fontWeight: 700,
                fontSize: '1.1rem',
              }}>Fatima Nazeer</span>
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

// ============================================================================
// CSS KEYFRAMES (Add to your global CSS or styled-components)
// ============================================================================

/*
@keyframes gradient-shift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes pulse-glow {
  0%, 100% { opacity: 0.4; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.3); }
}

@keyframes robot-hover {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-30px) scale(1.05); }
}

@keyframes reveal-up {
  from { opacity: 0; transform: translate3d(0, 200px, 0); filter: blur(40px); }
  to { opacity: 1; transform: translate3d(0, 0, 0); filter: blur(0); }
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
*/
