/**
 * FlowSync CRM - 3-Channel Agent Selector & Panel System
 * 
 * A comprehensive UI component that allows users to select and interact with
 * different support channels (Gmail, WhatsApp, Web Form) with dedicated panels.
 * 
 * @version 1.0.0
 * @author Fatima Nazeer
 */

import React, { useState } from 'react';

// ============================================================================
// CHANNEL DATA & CONFIGURATION
// ============================================================================

const CHANNELS = {
  gmail: {
    id: 'gmail',
    name: 'Gmail',
    icon: '📧',
    subtitle: 'Email Support',
    description: 'Formal replies',
    wordLimit: 'Up to 500 words',
    color: '#ea4335',
    colorName: 'Google Red',
    status: 'active',
    avgResponse: '2.3s',
  },
  whatsapp: {
    id: 'whatsapp',
    name: 'WhatsApp',
    icon: '💬',
    subtitle: 'Chat Support',
    description: 'Instant reply',
    wordLimit: 'Under 300 chars',
    color: '#25d366',
    colorName: 'WhatsApp Green',
    status: 'active',
    avgResponse: '1.8s',
  },
  webform: {
    id: 'webform',
    name: 'Web Form',
    icon: '🌐',
    subtitle: 'Ticket Support',
    description: 'Track progress',
    wordLimit: 'Up to 300 words',
    color: '#7c3aed',
    colorName: 'Purple',
    status: 'active',
    avgResponse: '3.1s',
  },
};

// ============================================================================
// STYLES
// ============================================================================

const styles = {
  section: {
    padding: '120px 0',
    position: 'relative',
    zIndex: 2,
  },
  container: {
    maxWidth: '1400px',
    margin: '0 auto',
    padding: '0 24px',
  },
  sectionTitle: {
    fontSize: 'clamp(2rem, 5vw, 3.5rem)',
    fontWeight: 700,
    textAlign: 'center',
    marginBottom: '16px',
    background: 'linear-gradient(135deg, #00f0c8, #7c3aed, #00b4d8)',
    backgroundSize: '300% 300%',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    backgroundClip: 'text',
    animation: 'gradient-shift 3s ease infinite',
  },
  sectionSubtitle: {
    fontSize: '1.2rem',
    color: '#94a3b8',
    textAlign: 'center',
    marginBottom: '60px',
    lineHeight: 1.8,
  },
  cardsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
    gap: '32px',
    marginBottom: '60px',
  },
  card: (channel, isSelected) => ({
    background: 'linear-gradient(135deg, rgba(255,255,255,0.03) 0%, rgba(255,255,255,0.01) 100%)',
    backdropFilter: 'blur(30px)',
    WebkitBackdropFilter: 'blur(30px)',
    border: isSelected ? `2px solid ${channel.color}` : '1px solid rgba(255,255,255,0.08)',
    borderRadius: '32px',
    padding: '40px 32px',
    cursor: 'pointer',
    transition: 'all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
    transform: isSelected ? 'translateY(-8px)' : 'translateY(0)',
    boxShadow: isSelected
      ? `0 20px 60px ${channel.color}40, 0 0 100px ${channel.color}20, inset 0 1px 0 rgba(255,255,255,0.2)`
      : '0 8px 32px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1)',
    position: 'relative',
    overflow: 'hidden',
  }),
  cardIcon: (channel) => ({
    fontSize: '5rem',
    marginBottom: '24px',
    filter: `drop-shadow(0 0 30px ${channel.color}60)`,
    animation: 'robot-hover 3s ease-in-out infinite',
  }),
  cardTitle: {
    fontSize: '2rem',
    fontWeight: 700,
    marginBottom: '8px',
    color: '#f8fafc',
  },
  cardSubtitle: {
    fontSize: '1rem',
    color: '#94a3b8',
    marginBottom: '16px',
  },
  cardDescription: {
    fontSize: '0.95rem',
    color: '#64748b',
    marginBottom: '8px',
    lineHeight: 1.6,
  },
  cardWordLimit: {
    fontSize: '0.9rem',
    color: '#64748b',
    marginBottom: '24px',
    fontStyle: 'italic',
  },
  selectButton: (channel, isSelected) => ({
    width: '100%',
    padding: '16px 32px',
    background: isSelected ? channel.color : 'transparent',
    color: isSelected ? '#020817' : channel.color,
    border: `2px solid ${channel.color}`,
    borderRadius: '16px',
    fontSize: '1rem',
    fontWeight: 700,
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    textTransform: 'uppercase',
    letterSpacing: '2px',
  }),
  panel: (channel) => ({
    background: 'linear-gradient(135deg, rgba(255,255,255,0.04) 0%, rgba(255,255,255,0.02) 100%)',
    backdropFilter: 'blur(40px)',
    WebkitBackdropFilter: 'blur(40px)',
    border: `1px solid ${channel.color}40`,
    borderRadius: '40px',
    padding: '50px',
    marginTop: '40px',
    animation: 'reveal-up 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards',
    boxShadow: `0 20px 80px ${channel.color}30, inset 0 1px 0 rgba(255,255,255,0.1)`,
  }),
  panelHeader: (channel) => ({
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: '40px',
    paddingBottom: '30px',
    borderBottom: `1px solid ${channel.color}30`,
  }),
  panelTitle: {
    display: 'flex',
    alignItems: 'center',
    gap: '20px',
  },
  panelIcon: {
    fontSize: '3.5rem',
  },
  panelName: {
    fontSize: '2.5rem',
    fontWeight: 700,
    color: '#f8fafc',
  },
  panelStatus: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  },
  statusDot: (status) => ({
    width: '12px',
    height: '12px',
    borderRadius: '50%',
    background: status === 'active' ? '#10b981' : '#ef4444',
    boxShadow: status === 'active' ? '0 0 20px #10b981' : '0 0 20px #ef4444',
    animation: 'pulse-glow 2s infinite',
  }),
  statusText: {
    fontSize: '0.95rem',
    color: '#94a3b8',
  },
  tabs: {
    display: 'flex',
    gap: '16px',
    marginBottom: '40px',
    borderBottom: '1px solid rgba(255,255,255,0.08)',
    paddingBottom: '20px',
  },
  tab: (isActive, color) => ({
    padding: '14px 28px',
    background: isActive ? `${color}20` : 'transparent',
    color: isActive ? color : '#94a3b8',
    border: `1px solid ${isActive ? color : 'rgba(255,255,255,0.08)'}`,
    borderRadius: '12px',
    fontSize: '1rem',
    fontWeight: 600,
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  }),
  tabContent: {
    animation: 'fade-in 0.4s ease forwards',
  },
  inputGroup: {
    marginBottom: '24px',
  },
  label: {
    display: 'block',
    marginBottom: '10px',
    color: '#94a3b8',
    fontSize: '1rem',
    fontWeight: 500,
  },
  input: (color) => ({
    width: '100%',
    padding: '18px 22px',
    background: 'rgba(255,255,255,0.02)',
    border: `1px solid rgba(255,255,255,0.08)`,
    borderRadius: '16px',
    color: '#f8fafc',
    fontSize: '1rem',
    transition: 'all 0.4s ease',
    outline: 'none',
  }),
  textarea: (color) => ({
    width: '100%',
    padding: '18px 22px',
    background: 'rgba(255,255,255,0.02)',
    border: `1px solid rgba(255,255,255,0.08)`,
    borderRadius: '16px',
    color: '#f8fafc',
    fontSize: '1rem',
    transition: 'all 0.4s ease',
    outline: 'none',
    resize: 'vertical',
    minHeight: '150px',
  }),
  submitButton: (color) => ({
    width: '100%',
    padding: '20px 40px',
    background: `linear-gradient(135deg, ${color}, ${color}dd)`,
    border: 'none',
    borderRadius: '20px',
    color: '#020817',
    fontSize: '1.05rem',
    fontWeight: 700,
    cursor: 'pointer',
    transition: 'all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
    textTransform: 'uppercase',
    letterSpacing: '2px',
    boxShadow: `0 15px 50px ${color}60, 0 0 100px ${color}40`,
  }),
  configGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
    gap: '24px',
    marginBottom: '32px',
  },
  configCard: {
    background: 'rgba(255,255,255,0.03)',
    border: '1px solid rgba(255,255,255,0.08)',
    borderRadius: '16px',
    padding: '24px',
  },
  configLabel: {
    fontSize: '0.9rem',
    color: '#64748b',
    marginBottom: '8px',
  },
  configValue: {
    fontSize: '1.1rem',
    color: '#f8fafc',
    fontWeight: 600,
    marginBottom: '16px',
  },
  statusBadge: (status) => ({
    display: 'inline-flex',
    alignItems: 'center',
    gap: '8px',
    padding: '8px 16px',
    background: status === 'connected' ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
    border: `1px solid ${status === 'connected' ? '#10b981' : '#ef4444'}`,
    borderRadius: '20px',
    fontSize: '0.9rem',
    color: status === 'connected' ? '#10b981' : '#ef4444',
    fontWeight: 600,
  }),
  ticketTable: {
    width: '100%',
    borderCollapse: 'collapse',
    marginTop: '24px',
  },
  tableHeader: {
    background: 'rgba(255,255,255,0.03)',
    padding: '16px',
    textAlign: 'left',
    color: '#94a3b8',
    fontSize: '0.9rem',
    fontWeight: 600,
    borderBottom: '1px solid rgba(255,255,255,0.08)',
  },
  tableCell: {
    padding: '16px',
    color: '#f8fafc',
    fontSize: '0.95rem',
    borderBottom: '1px solid rgba(255,255,255,0.04)',
  },
  statusBadgeSmall: (status) => ({
    display: 'inline-block',
    padding: '6px 14px',
    background: status === 'open' ? 'rgba(245,158,11,0.15)' : status === 'resolved' ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
    border: `1px solid ${status === 'open' ? '#f59e0b' : status === 'resolved' ? '#10b981' : '#ef4444'}`,
    borderRadius: '20px',
    fontSize: '0.85rem',
    color: status === 'open' ? '#f59e0b' : status === 'resolved' ? '#10b981' : '#ef4444',
    fontWeight: 600,
  }),
  emptyState: {
    textAlign: 'center',
    padding: '60px 20px',
    color: '#64748b',
    fontSize: '1.1rem',
  },
  previewBox: {
    background: 'rgba(255,255,255,0.03)',
    border: '1px solid rgba(255,255,255,0.08)',
    borderRadius: '16px',
    padding: '24px',
    marginTop: '24px',
  },
  previewTitle: {
    fontSize: '1.1rem',
    fontWeight: 600,
    color: '#94a3b8',
    marginBottom: '16px',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  whatsappBubble: {
    background: '#075e54',
    borderRadius: '12px',
    padding: '16px',
    maxWidth: '80%',
    marginLeft: 'auto',
    position: 'relative',
  },
  characterCounter: (count, max) => ({
    textAlign: 'right',
    fontSize: '0.85rem',
    color: count > max ? '#ef4444' : '#64748b',
    marginTop: '8px',
  }),
};

// ============================================================================
// MAIN COMPONENT
// ============================================================================

export default function ChannelAgentSelector() {
  const [selectedChannel, setSelectedChannel] = useState(null);
  const [activeTab, setActiveTab] = useState('send');
  
  // Form states
  const [gmailForm, setGmailForm] = useState({ to: '', subject: '', message: '' });
  const [whatsappForm, setWhatsappForm] = useState({ phone: '', message: '' });
  const [webForm, setWebForm] = useState({ name: '', email: '', subject: '', category: 'technical', priority: 'medium', message: '' });
  
  // Mock ticket data
  const [tickets] = useState({
    gmail: [
      { id: 'TKT-001', from: 'customer@example.com', subject: 'Password reset help', status: 'open', time: '2h ago' },
      { id: 'TKT-002', from: 'user@company.com', subject: 'Integration issue', status: 'resolved', time: '5h ago' },
    ],
    whatsapp: [
      { id: 'TKT-003', from: '+92 300 1234567', subject: 'Quick question', status: 'open', time: '30m ago' },
    ],
    webform: [
      { id: 'TKT-004', from: 'client@business.com', subject: 'Feature request', status: 'escalated', time: '1d ago', category: 'feature', priority: 'high' },
    ],
  });

  const handleCardClick = (channelId) => {
    setSelectedChannel(selectedChannel === channelId ? null : channelId);
    setActiveTab('send');
  };

  const handleSubmit = async (e, channel) => {
    e.preventDefault();
    console.log(`Submitting ${channel} form...`);
    // Add your API call logic here
  };

  const renderGmailPanel = () => (
    <div style={styles.panel(CHANNELS.gmail)}>
      {/* Panel Header */}
      <div style={styles.panelHeader(CHANNELS.gmail)}>
        <div style={styles.panelTitle}>
          <span style={styles.panelIcon}>📧</span>
          <div>
            <div style={styles.panelName}>Gmail Agent</div>
            <div style={{ color: '#94a3b8', fontSize: '0.95rem' }}>Email Support Channel</div>
          </div>
        </div>
        <div style={styles.panelStatus}>
          <div style={styles.statusDot('active')}></div>
          <span style={styles.statusText}>Agent Active • Avg: 2.3s</span>
        </div>
      </div>

      {/* Tabs */}
      <div style={styles.tabs}>
        <button
          style={styles.tab(activeTab === 'send', CHANNELS.gmail.color)}
          onClick={() => setActiveTab('send')}
        >
          📬 Send Email
        </button>
        <button
          style={styles.tab(activeTab === 'config', CHANNELS.gmail.color)}
          onClick={() => setActiveTab('config')}
        >
          ⚙️ Configuration
        </button>
        <button
          style={styles.tab(activeTab === 'tickets', CHANNELS.gmail.color)}
          onClick={() => setActiveTab('tickets')}
        >
          📊 Email Tickets
        </button>
      </div>

      {/* Tab Content */}
      <div style={styles.tabContent}>
        {activeTab === 'send' && (
          <form onSubmit={(e) => handleSubmit(e, 'gmail')}>
            <div style={styles.inputGroup}>
              <label style={styles.label}>To:</label>
              <input
                type="email"
                style={styles.input(CHANNELS.gmail.color)}
                value={gmailForm.to}
                onChange={(e) => setGmailForm({ ...gmailForm, to: e.target.value })}
                placeholder="customer@example.com"
                required
              />
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Subject:</label>
              <input
                type="text"
                style={styles.input(CHANNELS.gmail.color)}
                value={gmailForm.subject}
                onChange={(e) => setGmailForm({ ...gmailForm, subject: e.target.value })}
                placeholder="Re: Your support request"
                required
              />
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Message:</label>
              <textarea
                style={styles.textarea(CHANNELS.gmail.color)}
                value={gmailForm.message}
                onChange={(e) => setGmailForm({ ...gmailForm, message: e.target.value })}
                placeholder="Dear Customer, Thank you for contacting FlowSync Support..."
                required
              />
              <div style={{ textAlign: 'right', color: '#64748b', fontSize: '0.85rem', marginTop: '8px' }}>
                Max: 500 words | Tone: Formal
              </div>
            </div>
            <button type="submit" style={styles.submitButton(CHANNELS.gmail.color)}>
              📧 Send via Gmail Agent
            </button>
          </form>
        )}

        {activeTab === 'config' && (
          <div>
            <div style={styles.configGrid}>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Connection Status</div>
                <div style={styles.statusBadge('connected')}>
                  <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#10b981' }}></div>
                  Connected
                </div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Gmail Address</div>
                <div style={styles.configValue}>support@yourcompany.com</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Credentials</div>
                <div style={{ color: '#10b981', fontWeight: 600 }}>✅ credentials.json</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Token Status</div>
                <div style={{ color: '#10b981', fontWeight: 600 }}>✅ token.json</div>
              </div>
            </div>
            <button style={{ ...styles.submitButton(CHANNELS.gmail.color), width: 'auto', padding: '16px 32px' }}>
              🔌 Test Connection
            </button>
            <div style={styles.previewBox}>
              <div style={styles.previewTitle}>📝 Response Format Preview</div>
              <div style={{ color: '#f8fafc', lineHeight: 1.8, fontStyle: 'italic' }}>
                "Dear [Customer],<br /><br />
                Thank you for contacting FlowSync Support. I understand you're reaching out about: [Subject]<br /><br />
                [Detailed response with steps]<br /><br />
                Best regards,<br />
                FlowSync Support Team"
              </div>
            </div>
          </div>
        )}

        {activeTab === 'tickets' && (
          <div>
            <table style={styles.ticketTable}>
              <thead>
                <tr>
                  <th style={styles.tableHeader}>Ticket ID</th>
                  <th style={styles.tableHeader}>From</th>
                  <th style={styles.tableHeader}>Subject</th>
                  <th style={styles.tableHeader}>Status</th>
                  <th style={styles.tableHeader}>Time</th>
                </tr>
              </thead>
              <tbody>
                {tickets.gmail.map((ticket) => (
                  <tr key={ticket.id}>
                    <td style={styles.tableCell}>{ticket.id}</td>
                    <td style={styles.tableCell}>{ticket.from}</td>
                    <td style={styles.tableCell}>{ticket.subject}</td>
                    <td style={styles.tableCell}>
                      <span style={styles.statusBadgeSmall(ticket.status)}>{ticket.status}</span>
                    </td>
                    <td style={styles.tableCell}>{ticket.time}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {tickets.gmail.length === 0 && (
              <div style={styles.emptyState}>No email tickets yet</div>
            )}
          </div>
        )}
      </div>
    </div>
  );

  const renderWhatsAppPanel = () => (
    <div style={styles.panel(CHANNELS.whatsapp)}>
      {/* Panel Header */}
      <div style={styles.panelHeader(CHANNELS.whatsapp)}>
        <div style={styles.panelTitle}>
          <span style={styles.panelIcon}>💬</span>
          <div>
            <div style={styles.panelName}>WhatsApp Agent</div>
            <div style={{ color: '#94a3b8', fontSize: '0.95rem' }}>Chat Support Channel</div>
          </div>
        </div>
        <div style={styles.panelStatus}>
          <div style={styles.statusDot('active')}></div>
          <span style={styles.statusText}>Agent Active • Avg: 1.8s</span>
        </div>
      </div>

      {/* Tabs */}
      <div style={styles.tabs}>
        <button
          style={styles.tab(activeTab === 'send', CHANNELS.whatsapp.color)}
          onClick={() => setActiveTab('send')}
        >
          💬 Send Message
        </button>
        <button
          style={styles.tab(activeTab === 'config', CHANNELS.whatsapp.color)}
          onClick={() => setActiveTab('config')}
        >
          ⚙️ Configuration
        </button>
        <button
          style={styles.tab(activeTab === 'tickets', CHANNELS.whatsapp.color)}
          onClick={() => setActiveTab('tickets')}
        >
          📊 WhatsApp Tickets
        </button>
      </div>

      {/* Tab Content */}
      <div style={styles.tabContent}>
        {activeTab === 'send' && (
          <form onSubmit={(e) => handleSubmit(e, 'whatsapp')}>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Phone Number:</label>
              <div style={{ display: 'flex', gap: '12px' }}>
                <span style={{
                  padding: '18px 22px',
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid rgba(255,255,255,0.08)',
                  borderRadius: '16px',
                  color: '#f8fafc',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}>
                  🇵🇰 +92
                </span>
                <input
                  type="tel"
                  style={{ ...styles.input(CHANNELS.whatsapp.color), flex: 1 }}
                  value={whatsappForm.phone}
                  onChange={(e) => setWhatsappForm({ ...whatsappForm, phone: e.target.value })}
                  placeholder="300 1234567"
                  required
                />
              </div>
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Message:</label>
              <textarea
                style={styles.textarea(CHANNELS.whatsapp.color)}
                value={whatsappForm.message}
                onChange={(e) => setWhatsappForm({ ...whatsappForm, message: e.target.value })}
                placeholder="Hi! Thanks for reaching out. How can I help you today?"
                maxLength={300}
                required
              />
              <div style={styles.characterCounter(whatsappForm.message.length, 300)}>
                {whatsappForm.message.length}/300 characters
                {whatsappForm.message.length > 300 && ' ⚠️ Over limit!'}
              </div>
            </div>
            <button type="submit" style={styles.submitButton(CHANNELS.whatsapp.color)}>
              💬 Send via WhatsApp Agent
            </button>

            {/* WhatsApp Preview */}
            {whatsappForm.message && (
              <div style={styles.previewBox}>
                <div style={styles.previewTitle}>💬 WhatsApp Preview</div>
                <div style={styles.whatsappBubble}>
                  <div style={{ color: '#fff', lineHeight: 1.5 }}>{whatsappForm.message}</div>
                  <div style={{ textAlign: 'right', color: '#869692', fontSize: '0.8rem', marginTop: '8px' }}>
                    {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} ✓✓
                  </div>
                </div>
              </div>
            )}
          </form>
        )}

        {activeTab === 'config' && (
          <div>
            <div style={styles.configGrid}>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Twilio Connection</div>
                <div style={styles.statusBadge('connected')}>
                  <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: '#10b981' }}></div>
                  Connected
                </div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Sandbox Number</div>
                <div style={styles.configValue}>+1 415 523 8886</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Account SID</div>
                <div style={styles.configValue}>AC************xyz</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Auto-Split Messages</div>
                <div style={{ color: '#10b981', fontWeight: 600 }}>✅ ON</div>
              </div>
            </div>
            <button style={{ ...styles.submitButton(CHANNELS.whatsapp.color), width: 'auto', padding: '16px 32px' }}>
              🔌 Test Connection
            </button>
            <div style={styles.previewBox}>
              <div style={styles.previewTitle}>📱 Sandbox Join Instructions</div>
              <div style={{ color: '#f8fafc', lineHeight: 1.8 }}>
                Send <strong style={{ color: CHANNELS.whatsapp.color }}>'join &lt;your-unique-word&gt;'</strong> to <strong>+1 415 523 8886</strong> on WhatsApp to test the integration.
              </div>
            </div>
          </div>
        )}

        {activeTab === 'tickets' && (
          <div>
            <table style={styles.ticketTable}>
              <thead>
                <tr>
                  <th style={styles.tableHeader}>Ticket ID</th>
                  <th style={styles.tableHeader}>Phone</th>
                  <th style={styles.tableHeader}>Message</th>
                  <th style={styles.tableHeader}>Status</th>
                  <th style={styles.tableHeader}>Time</th>
                </tr>
              </thead>
              <tbody>
                {tickets.whatsapp.map((ticket) => (
                  <tr key={ticket.id}>
                    <td style={styles.tableCell}>{ticket.id}</td>
                    <td style={styles.tableCell}>{ticket.from}</td>
                    <td style={styles.tableCell}>{ticket.subject}</td>
                    <td style={styles.tableCell}>
                      <span style={styles.statusBadgeSmall(ticket.status)}>{ticket.status}</span>
                    </td>
                    <td style={styles.tableCell}>{ticket.time}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {tickets.whatsapp.length === 0 && (
              <div style={styles.emptyState}>No WhatsApp tickets yet</div>
            )}
          </div>
        )}
      </div>
    </div>
  );

  const renderWebFormPanel = () => (
    <div style={styles.panel(CHANNELS.webform)}>
      {/* Panel Header */}
      <div style={styles.panelHeader(CHANNELS.webform)}>
        <div style={styles.panelTitle}>
          <span style={styles.panelIcon}>🌐</span>
          <div>
            <div style={styles.panelName}>Web Form Agent</div>
            <div style={{ color: '#94a3b8', fontSize: '0.95rem' }}>Ticket Support Channel</div>
          </div>
        </div>
        <div style={styles.panelStatus}>
          <div style={styles.statusDot('active')}></div>
          <span style={styles.statusText}>Agent Active • Avg: 3.1s</span>
        </div>
      </div>

      {/* Tabs */}
      <div style={styles.tabs}>
        <button
          style={styles.tab(activeTab === 'send', CHANNELS.webform.color)}
          onClick={() => setActiveTab('send')}
        >
          📝 Support Form
        </button>
        <button
          style={styles.tab(activeTab === 'config', CHANNELS.webform.color)}
          onClick={() => setActiveTab('config')}
        >
          ⚙️ Configuration
        </button>
        <button
          style={styles.tab(activeTab === 'tickets', CHANNELS.webform.color)}
          onClick={() => setActiveTab('tickets')}
        >
          📊 Web Tickets
        </button>
      </div>

      {/* Tab Content */}
      <div style={styles.tabContent}>
        {activeTab === 'send' && (
          <form onSubmit={(e) => handleSubmit(e, 'webform')}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '20px' }}>
              <div style={styles.inputGroup}>
                <label style={styles.label}>Name:</label>
                <input
                  type="text"
                  style={styles.input(CHANNELS.webform.color)}
                  value={webForm.name}
                  onChange={(e) => setWebForm({ ...webForm, name: e.target.value })}
                  placeholder="John Doe"
                  required
                />
              </div>
              <div style={styles.inputGroup}>
                <label style={styles.label}>Email:</label>
                <input
                  type="email"
                  style={styles.input(CHANNELS.webform.color)}
                  value={webForm.email}
                  onChange={(e) => setWebForm({ ...webForm, email: e.target.value })}
                  placeholder="john@example.com"
                  required
                />
              </div>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '20px' }}>
              <div style={styles.inputGroup}>
                <label style={styles.label}>Category:</label>
                <select
                  style={styles.input(CHANNELS.webform.color)}
                  value={webForm.category}
                  onChange={(e) => setWebForm({ ...webForm, category: e.target.value })}
                >
                  <option value="technical">Technical Support</option>
                  <option value="billing">Billing</option>
                  <option value="integration">Integration</option>
                  <option value="feature">Feature Request</option>
                </select>
              </div>
              <div style={styles.inputGroup}>
                <label style={styles.label}>Priority:</label>
                <select
                  style={styles.input(CHANNELS.webform.color)}
                  value={webForm.priority}
                  onChange={(e) => setWebForm({ ...webForm, priority: e.target.value })}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
              </div>
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Subject:</label>
              <input
                type="text"
                style={styles.input(CHANNELS.webform.color)}
                value={webForm.subject}
                onChange={(e) => setWebForm({ ...webForm, subject: e.target.value })}
                placeholder="How can we help?"
                required
              />
            </div>
            <div style={styles.inputGroup}>
              <label style={styles.label}>Message:</label>
              <textarea
                style={styles.textarea(CHANNELS.webform.color)}
                value={webForm.message}
                onChange={(e) => setWebForm({ ...webForm, message: e.target.value })}
                placeholder="Describe your issue in detail..."
                required
              />
            </div>
            <button type="submit" style={styles.submitButton(CHANNELS.webform.color)}>
              🚀 Launch Ticket
            </button>
          </form>
        )}

        {activeTab === 'config' && (
          <div>
            <div style={styles.configGrid}>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>API Endpoint</div>
                <div style={{ ...styles.configValue, fontSize: '0.9rem' }}>https://your-domain.com/support/submit</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>CORS Status</div>
                <div style={{ color: '#10b981', fontWeight: 600 }}>✅ Enabled</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Response Time Target</div>
                <div style={styles.configValue}>&lt; 5 minutes</div>
              </div>
              <div style={styles.configCard}>
                <div style={styles.configLabel}>Tone</div>
                <div style={styles.configValue}>Semi-formal</div>
              </div>
            </div>
            <div style={styles.previewBox}>
              <div style={styles.previewTitle}>📋 Embed Code</div>
              <div style={{
                background: 'rgba(0,0,0,0.3)',
                padding: '16px',
                borderRadius: '8px',
                fontFamily: 'monospace',
                color: '#10b981',
                marginBottom: '16px',
              }}>
                {`<iframe src="https://your-domain.com/support-form" 
        width="100%" height="600px" />`}
              </div>
              <button style={{ ...styles.submitButton(CHANNELS.webform.color), width: 'auto', padding: '12px 24px' }}>
                📋 Copy Embed Code
              </button>
            </div>
          </div>
        )}

        {activeTab === 'tickets' && (
          <div>
            <table style={styles.ticketTable}>
              <thead>
                <tr>
                  <th style={styles.tableHeader}>Ticket ID</th>
                  <th style={styles.tableHeader}>From</th>
                  <th style={styles.tableHeader}>Subject</th>
                  <th style={styles.tableHeader}>Category</th>
                  <th style={styles.tableHeader}>Priority</th>
                  <th style={styles.tableHeader}>Status</th>
                  <th style={styles.tableHeader}>Time</th>
                </tr>
              </thead>
              <tbody>
                {tickets.webform.map((ticket) => (
                  <tr key={ticket.id}>
                    <td style={styles.tableCell}>{ticket.id}</td>
                    <td style={styles.tableCell}>{ticket.from}</td>
                    <td style={styles.tableCell}>{ticket.subject}</td>
                    <td style={styles.tableCell}>{ticket.category}</td>
                    <td style={styles.tableCell}>
                      {ticket.priority === 'high' ? '🔴' : ticket.priority === 'medium' ? '🟡' : '🟢'}
                    </td>
                    <td style={styles.tableCell}>
                      <span style={styles.statusBadgeSmall(ticket.status)}>{ticket.status}</span>
                    </td>
                    <td style={styles.tableCell}>{ticket.time}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {tickets.webform.length === 0 && (
              <div style={styles.emptyState}>No web form tickets yet</div>
            )}
          </div>
        )}
      </div>
    </div>
  );

  return (
    <section style={styles.section}>
      <div style={styles.container}>
        {/* Section Title */}
        <h2 style={styles.sectionTitle}>Choose Your Support Channel</h2>
        <p style={styles.sectionSubtitle}>
          Select a channel to interact with our AI agents. Each channel has its own specialized agent with unique capabilities.
        </p>

        {/* Channel Cards */}
        <div style={styles.cardsGrid}>
          {Object.values(CHANNELS).map((channel) => (
            <div
              key={channel.id}
              style={styles.card(channel, selectedChannel === channel.id)}
              onClick={() => handleCardClick(channel.id)}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-4px)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = selectedChannel === channel.id ? 'translateY(-8px)' : 'translateY(0)';
              }}
            >
              <div style={styles.cardIcon(channel)}>{channel.icon}</div>
              <h3 style={styles.cardTitle}>{channel.name}</h3>
              <div style={styles.cardSubtitle}>{channel.subtitle}</div>
              <div style={styles.cardDescription}>{channel.description}</div>
              <div style={styles.cardWordLimit}>{channel.wordLimit}</div>
              <button style={styles.selectButton(channel, selectedChannel === channel.id)}>
                {selectedChannel === channel.id ? '✓ Selected' : 'Select'}
              </button>
            </div>
          ))}
        </div>

        {/* Dynamic Panel */}
        {selectedChannel === 'gmail' && renderGmailPanel()}
        {selectedChannel === 'whatsapp' && renderWhatsAppPanel()}
        {selectedChannel === 'webform' && renderWebFormPanel()}
      </div>
    </section>
  );
}
