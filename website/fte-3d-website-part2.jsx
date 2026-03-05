/**
 * FlowSync Customer Success FTE - 3D Animated Website (Part 2)
 * Continuation of fte-3d-website.jsx
 */

// ... (previous code from Part 1) ...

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
                <div style={{ color: 'var(--text-secondary)', marginTop: '8px' }}>Availability</div>
              </div>
              <div className="glass-card" style={{ padding: '24px', textAlign: 'center' }}>
                <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--neon-amber)' }}>
                  &lt;<AnimatedCounter from={10} to={3} suffix="s" />
                </div>
                <div style={{ color: 'var(--text-secondary)', marginTop: '8px' }}>Response Time</div>
              </div>
            </div>
            
            <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
              <a href="#contact" className="btn-primary">Get Started</a>
              <a 
                href="#features"
                className="btn-primary"
                style={{ background: 'transparent', border: '2px solid var(--neon-teal)', color: 'var(--neon-teal)' }}
              >
                Learn More
              </a>
            </div>
          </div>
        </div>
        
        {/* Floating Orbs */}
        <div className="floating-orb orb-large hide-mobile" style={{ top: '20%', right: '10%', position: 'absolute' }} />
        <div className="floating-orb orb-small hide-mobile" style={{ bottom: '20%', left: '5%', position: 'absolute', animationDelay: '-4s' }} />
      </section>
      
      {/* Channels Section */}
      <section 
        id="channels"
        ref={channelsRef}
        className={\`reveal-section \${channelsVisible ? 'visible' : ''} section\`}
        style={{ position: 'relative', zIndex: 2 }}
      >
        <div className="container">
          <h2 className="text-h1 text-center mb-8">
            <span className="text-gradient">3 Channels</span>, One Agent
          </h2>
          
          <div className="perspective-container" style={{ perspective: '1200px' }}>
            <div className="grid-3">
              {/* Gmail Card */}
              <div className="card-3d glass-card" style={{ padding: '40px 32px' }}>
                <div className="card-content-3d">
                  <div style={{ 
                    width: '64px', height: '64px', 
                    borderRadius: '16px', 
                    background: 'linear-gradient(135deg, #EA4335, #FBBC04)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: '2rem', marginBottom: '24px',
                    boxShadow: '0 8px 32px rgba(234, 67, 53, 0.3)'
                  }}>
                    📧
                  </div>
                  <h3 className="text-h2 mb-4">Gmail</h3>
                  <p style={{ color: 'var(--text-secondary)', marginBottom: '24px' }}>
                    Full email integration with Gmail API. Automatic threading, smart replies, and sentiment analysis.
                  </p>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Pub/Sub</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>OAuth 2.0</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Threading</span>
                  </div>
                </div>
              </div>
              
              {/* WhatsApp Card */}
              <div className="card-3d glass-card" style={{ padding: '40px 32px' }}>
                <div className="card-content-3d">
                  <div style={{ 
                    width: '64px', height: '64px', 
                    borderRadius: '16px', 
                    background: 'linear-gradient(135deg, #25D366, #128C7E)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: '2rem', marginBottom: '24px',
                    boxShadow: '0 8px 32px rgba(37, 211, 102, 0.3)'
                  }}>
                    💬
                  </div>
                  <h3 className="text-h2 mb-4">WhatsApp</h3>
                  <p style={{ color: 'var(--text-secondary)', marginBottom: '24px' }}>
                    Twilio WhatsApp Business API integration. 300-char responses with casual tone.
                  </p>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Twilio</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>300 chars</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Casual</span>
                  </div>
                </div>
              </div>
              
              {/* Web Form Card */}
              <div className="card-3d glass-card" style={{ padding: '40px 32px' }}>
                <div className="card-content-3d">
                  <div style={{ 
                    width: '64px', height: '64px', 
                    borderRadius: '16px', 
                    background: 'linear-gradient(135deg, #7c3aed, #ec4899)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: '2rem', marginBottom: '24px',
                    boxShadow: '0 8px 32px rgba(124, 58, 237, 0.3)'
                  }}>
                    🌐
                  </div>
                  <h3 className="text-h2 mb-4">Web Form</h3>
                  <p style={{ color: 'var(--text-secondary)', marginBottom: '24px' }}>
                    Embeddable support form with validation, categorization, and priority routing.
                  </p>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>REST API</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Validation</span>
                    <span style={{ padding: '6px 12px', background: 'rgba(0,240,200,0.1)', borderRadius: '20px', fontSize: '0.8rem', color: 'var(--neon-teal)' }}>Routing</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
      
      {/* Requirements Tracker */}
      <section 
        id="requirements"
        ref={requirementsRef}
        className={\`reveal-section \${requirementsVisible ? 'visible' : ''} section\`}
        style={{ position: 'relative', zIndex: 2 }}
      >
        <div className="container">
          <div className="grid-2" style={{ alignItems: 'center' }}>
            <div>
              <h2 className="text-h1 mb-8">
                <span className="text-gradient">18 Requirements</span> Complete
              </h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem', marginBottom: '32px' }}>
                Every feature from the hackathon specification has been implemented and tested.
              </p>
              
              <div style={{ display: 'flex', alignItems: 'center', gap: '32px', marginBottom: '32px' }}>
                <ProgressRing progress={progressPercent} size={120} stroke={10} />
                <div>
                  <div style={{ fontSize: '3rem', fontWeight: 700, color: 'var(--neon-teal)' }}>{progressPercent}%</div>
                  <div style={{ color: 'var(--text-secondary)' }}>{completedCount}/{requirements.length} Complete</div>
                </div>
              </div>
            </div>
            
            <div className="glass-card" style={{ padding: '32px', maxHeight: '500px', overflowY: 'auto' }}>
              <div style={{ display: 'grid', gap: '12px' }}>
                {requirements.map((req, i) => (
                  <div 
                    key={req.id}
                    className={\`reveal-section stagger-\${(i % 4) + 1} \${requirementsVisible ? 'visible' : ''}\`}
                    style={{ 
                      display: 'flex', 
                      alignItems: 'center', 
                      gap: '12px',
                      padding: '12px 16px',
                      background: req.done ? 'rgba(0,240,200,0.05)' : 'rgba(255,255,255,0.02)',
                      borderRadius: '12px',
                      border: req.done ? '1px solid rgba(0,240,200,0.2)' : '1px solid var(--glass-border)'
                    }}
                  >
                    <div style={{ 
                      width: '24px', height: '24px', 
                      borderRadius: '50%',
                      background: req.done ? 'var(--neon-teal)' : 'var(--glass-border)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontSize: '0.8rem',
                      color: req.done ? '#000' : '#fff'
                    }}>
                      {req.done ? '✓' : req.id}
                    </div>
                    <span style={{ color: req.done ? 'var(--text-primary)' : 'var(--text-muted)' }}>{req.name}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>
      
      {/* Real Account Setup */}
      <section 
        id="setup"
        ref={setupRef}
        className={\`reveal-section \${setupVisible ? 'visible' : ''} section\`}
        style={{ position: 'relative', zIndex: 2 }}
      >
        <div className="container">
          <h2 className="text-h1 text-center mb-8">
            Connect <span className="text-gradient">Real Accounts</span>
          </h2>
          
          <div style={{ display: 'flex', justifyContent: 'center', gap: '16px', marginBottom: '48px' }}>
            <button 
              className={\`tab-button \${activeTab === 'gmail' ? 'active' : ''}\`}
              onClick={() => setActiveTab('gmail')}
            >
              📧 Gmail
            </button>
            <button 
              className={\`tab-button \${activeTab === 'whatsapp' ? 'active' : ''}\`}
              onClick={() => setActiveTab('whatsapp')}
            >
              💬 WhatsApp
            </button>
          </div>
          
          {activeTab === 'gmail' && (
            <div className="glass-card" style={{ padding: '40px' }}>
              <h3 className="text-h2 mb-8" style={{ color: '#EA4335' }}>Gmail Integration Setup</h3>
              
              <div style={{ display: 'grid', gap: '24px' }}>
                {[
                  { step: 1, title: 'Create Google Cloud Project', desc: 'Go to console.cloud.google.com and create a new project called "FlowSync Support"' },
                  { step: 2, title: 'Enable Gmail API', desc: 'Navigate to APIs & Services → Library → Search "Gmail API" → Enable' },
                  { step: 3, title: 'Create Service Account', desc: 'IAM & Admin → Service Accounts → Create → Download JSON key' },
                  { step: 4, title: 'Configure Domain Delegation', desc: 'Service Account → Enable G Suite Domain-wide Delegation → Copy Client ID' },
                  { step: 5, title: 'Update .env File', desc: 'Add GMAIL_API_CREDENTIALS and GMAIL_SUPPORT_EMAIL to your .env file' }
                ].map(item => (
                  <div key={item.step} style={{ display: 'flex', gap: '24px', alignItems: 'flex-start' }}>
                    <div style={{ 
                      width: '40px', height: '40px', 
                      borderRadius: '50%',
                      background: 'linear-gradient(135deg, #EA4335, #FBBC04)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontWeight: 700, flexShrink: 0
                    }}>
                      {item.step}
                    </div>
                    <div>
                      <h4 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>{item.title}</h4>
                      <p style={{ color: 'var(--text-secondary)' }}>{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
              
              <div className="glass-card" style={{ padding: '24px', marginTop: '32px', background: 'rgba(0,0,0,0.3)' }}>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--neon-teal)' }}>
                  <div style={{ marginBottom: '12px', color: 'var(--text-muted)' }}># .env file</div>
                  <div>GMAIL_API_CREDENTIALS={`{"type":"service_account","project_id":"your-project",...}`}</div>
                  <div>GMAIL_SUPPORT_EMAIL=support@yourcompany.com</div>
                </div>
              </div>
            </div>
          )}
          
          {activeTab === 'whatsapp' && (
            <div className="glass-card" style={{ padding: '40px' }}>
              <h3 className="text-h2 mb-8" style={{ color: '#25D366' }}>WhatsApp Integration Setup</h3>
              
              <div style={{ display: 'grid', gap: '24px' }}>
                {[
                  { step: 1, title: 'Create Twilio Account', desc: 'Sign up at twilio.com and verify your phone number' },
                  { step: 2, title: 'Enable WhatsApp Sandbox', desc: 'Messaging → Try it out → WhatsApp → Follow instructions to join sandbox' },
                  { step: 3, title: 'Get Credentials', desc: 'Copy Account SID and Auth Token from Twilio Console' },
                  { step: 4, title: 'Setup ngrok (Local Dev)', desc: 'Run: ngrok http 8000 → Copy https URL to Twilio webhook settings' },
                  { step: 5, title: 'Update .env File', desc: 'Add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_WHATSAPP_NUMBER' }
                ].map(item => (
                  <div key={item.step} style={{ display: 'flex', gap: '24px', alignItems: 'flex-start' }}>
                    <div style={{ 
                      width: '40px', height: '40px', 
                      borderRadius: '50%',
                      background: 'linear-gradient(135deg, #25D366, #128C7E)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontWeight: 700, flexShrink: 0
                    }}>
                      {item.step}
                    </div>
                    <div>
                      <h4 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>{item.title}</h4>
                      <p style={{ color: 'var(--text-secondary)' }}>{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
              
              <div className="glass-card" style={{ padding: '24px', marginTop: '32px', background: 'rgba(0,0,0,0.3)' }}>
                <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--neon-teal)' }}>
                  <div style={{ marginBottom: '12px', color: 'var(--text-muted)' }}># .env file</div>
                  <div>TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx</div>
                  <div>TWILIO_AUTH_TOKEN=your_auth_token_here</div>
                  <div>TWILIO_WHATSAPP_NUMBER=+14155238886</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </section>
      
      {/* Architecture Diagram */}
      <section 
        ref={architectureRef}
        className={\`reveal-section \${architectureVisible ? 'visible' : ''} section\`}
        style={{ position: 'relative', zIndex: 2 }}
      >
        <div className="container">
          <h2 className="text-h1 text-center mb-8">
            System <span className="text-gradient">Architecture</span>
          </h2>
          
          <div className="glass-card" style={{ padding: '40px', overflowX: 'auto' }}>
            <svg viewBox="0 0 800 500" style={{ width: '100%', minWidth: '600px' }}>
              {/* Connection Lines */}
              <defs>
                <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="#00f0c8" stopOpacity="0.5" />
                  <stop offset="100%" stopColor="#7c3aed" stopOpacity="0.5" />
                </linearGradient>
              </defs>
              
              {/* Customer → Channels */}
              <line x1="100" y1="250" x2="250" y2="150" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              <line x1="100" y1="250" x2="250" y2="250" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              <line x1="100" y1="250" x2="250" y2="350" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              
              {/* Channels → API */}
              <line x1="400" y1="150" x2="500" y2="200" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              <line x1="400" y1="250" x2="500" y2="250" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              <line x1="400" y1="350" x2="500" y2="300" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              
              {/* API → Backend */}
              <line x1="650" y1="250" x2="750" y2="200" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              <line x1="650" y1="250" x2="750" y2="300" stroke="url(#lineGradient)" strokeWidth="2" className="arch-connection" />
              
              {/* Nodes */}
              <g className="arch-node">
                <rect x="20" y="220" width="160" height="60" rx="12" fill="rgba(0,240,200,0.1)" stroke="#00f0c8" strokeWidth="2" />
                <text x="100" y="255" textAnchor="middle" fill="#fff" fontSize="14">Customer</text>
              </g>
              
              <g className="arch-node">
                <rect x="250" y="120" width="150" height="60" rx="12" fill="rgba(234,67,53,0.1)" stroke="#EA4335" strokeWidth="2" />
                <text x="325" y="155" textAnchor="middle" fill="#fff" fontSize="14">📧 Gmail</text>
              </g>
              
              <g className="arch-node">
                <rect x="250" y="220" width="150" height="60" rx="12" fill="rgba(37,211,102,0.1)" stroke="#25D366" strokeWidth="2" />
                <text x="325" y="255" textAnchor="middle" fill="#fff" fontSize="14">💬 WhatsApp</text>
              </g>
              
              <g className="arch-node">
                <rect x="250" y="320" width="150" height="60" rx="12" fill="rgba(124,58,237,0.1)" stroke="#7c3aed" strokeWidth="2" />
                <text x="325" y="355" textAnchor="middle" fill="#fff" fontSize="14">🌐 Web Form</text>
              </g>
              
              <g className="arch-node">
                <rect x="500" y="220" width="150" height="60" rx="12" fill="rgba(0,240,200,0.2)" stroke="#00f0c8" strokeWidth="2" />
                <text x="575" y="255" textAnchor="middle" fill="#fff" fontSize="14">FastAPI</text>
              </g>
              
              <g className="arch-node">
                <rect x="750" y="170" width="130" height="50" rx="12" fill="rgba(124,58,237,0.2)" stroke="#7c3aed" strokeWidth="2" />
                <text x="815" y="200" textAnchor="middle" fill="#fff" fontSize="12">PostgreSQL</text>
              </g>
              
              <g className="arch-node">
                <rect x="750" y="275" width="130" height="50" rx="12" fill="rgba(245,158,11,0.2)" stroke="#f59e0b" strokeWidth="2" />
                <text x="815" y="305" textAnchor="middle" fill="#fff" fontSize="12">Kafka</text>
              </g>
            </svg>
          </div>
        </div>
      </section>
      
      {/* Support Form */}
      <section 
        id="contact"
        ref={formRef}
        className={\`reveal-section \${formVisible ? 'visible' : ''} section\`}
        style={{ position: 'relative', zIndex: 2, paddingBottom: '200px' }}
      >
        <div className="container">
          <div className="grid-2" style={{ alignItems: 'center' }}>
            <div>
              <h2 className="text-h1 mb-4">
                Get <span className="text-gradient">Support</span>
              </h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem', marginBottom: '32px' }}>
                Submit a ticket and our AI agent will respond within minutes. Complex issues are escalated to human specialists.
              </p>
              
              <div style={{ display: 'grid', gap: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: 'rgba(0,240,200,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>⚡</div>
                  <div>
                    <div style={{ fontWeight: 600 }}>Instant Response</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>AI handles 60%+ of tickets</div>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: 'rgba(124,58,237,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>🔒</div>
                  <div>
                    <div style={{ fontWeight: 600 }}>Secure & Private</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Enterprise-grade security</div>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: 'rgba(245,158,11,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>📊</div>
                  <div>
                    <div style={{ fontWeight: 600 }}>Full History</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>All conversations tracked</div>
                  </div>
                </div>
              </div>
            </div>
            
            <SupportForm />
          </div>
        </div>
      </section>
      
      {/* Footer */}
      <footer style={{ borderTop: '1px solid var(--glass-border)', padding: '48px 0', position: 'relative', zIndex: 2 }}>
        <div className="container">
          <div className="grid-3" style={{ marginBottom: '48px' }}>
            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '16px' }}>
                <span className="neon-text">Flow</span>Sync
              </div>
              <p style={{ color: 'var(--text-secondary)' }}>
                24/7 AI Customer Success Agent for modern SaaS companies.
              </p>
            </div>
            <div>
              <h4 style={{ marginBottom: '16px' }}>Product</h4>
              <div style={{ display: 'grid', gap: '8px', color: 'var(--text-secondary)' }}>
                <a href="#channels" style={{ color: 'inherit', textDecoration: 'none' }}>Channels</a>
                <a href="#requirements" style={{ color: 'inherit', textDecoration: 'none' }}>Features</a>
                <a href="#setup" style={{ color: 'inherit', textDecoration: 'none' }}>Integration</a>
              </div>
            </div>
            <div>
              <h4 style={{ marginBottom: '16px' }}>Resources</h4>
              <div style={{ display: 'grid', gap: '8px', color: 'var(--text-secondary)' }}>
                <a href="#" style={{ color: 'inherit', textDecoration: 'none' }}>Documentation</a>
                <a href="#" style={{ color: 'inherit', textDecoration: 'none' }}>API Reference</a>
                <a href="#" style={{ color: 'inherit', textDecoration: 'none' }}>Status</a>
              </div>
            </div>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', paddingTop: '32px', borderTop: '1px solid var(--glass-border)' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              © 2026 FlowSync. Built for Hackathon 5.
            </p>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              27 Tests Passing | 0% Failure Rate | 3 Channels
            </p>
          </div>
        </div>
      </footer>
    </>
  );
}
