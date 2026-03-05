# Channel Agent Selector - Usage Guide

## 📁 File Location
```
src/web-form/ChannelAgentSelector.jsx
```

## 🚀 Quick Start

### 1. Import the Component

```jsx
import ChannelAgentSelector from './src/web-form/ChannelAgentSelector';
```

### 2. Use in Your App

```jsx
function App() {
  return (
    <div className="app">
      <Navbar />
      <Hero />
      
      {/* Add the Channel Selector between Hero and Requirements */}
      <ChannelAgentSelector />
      
      <Requirements />
      <Footer />
    </div>
  );
}
```

### 3. Full Example with Existing UI

```jsx
import React from 'react';
import ChannelAgentSelector from './src/web-form/ChannelAgentSelector';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import Requirements from './components/Requirements';

export default function App() {
  return (
    <>
      <Navbar />
      <Hero />
      
      {/* Channel Agent Selector Section */}
      <ChannelAgentSelector />
      
      <Requirements />
    </>
  );
}
```

## 🎨 Features

### 3 Channel Cards
- **Gmail** 📧 - Email support with formal tone (500 words max)
- **WhatsApp** 💬 - Chat support with casual tone (300 chars max)
- **Web Form** 🌐 - Ticket support with semi-formal tone (300 words max)

### Interactive Panels
Each channel opens a dedicated panel with 3 tabs:

1. **Send** - Compose and send messages
2. **Configuration** - View connection status and settings
3. **Tickets** - View recent tickets for that channel

### Design Features
- ✨ Glassmorphism styling
- 🎯 Channel-specific color themes
- 📱 Mobile responsive (cards stack on mobile)
- 🎭 Smooth animations and transitions
- 💫 Hover effects and glow states

## 🎨 Channel Colors

| Channel | Color | Hex Code |
|---------|-------|----------|
| Gmail | Google Red | `#ea4335` |
| WhatsApp | WhatsApp Green | `#25d366` |
| Web Form | Purple | `#7c3aed` |

## 📊 Props (Optional)

The component works without any props, but you can customize:

```jsx
<ChannelAgentSelector
  onChannelSelect={(channel) => console.log('Selected:', channel)}
  onMessageSend={(channel, data) => console.log('Sent:', data)}
  customTickets={{ gmail: [...], whatsapp: [...], webform: [...] }}
/>
```

## 🔌 API Integration

### Update these functions to connect to your backend:

```jsx
// In ChannelAgentSelector.jsx

const handleSubmit = async (e, channel) => {
  e.preventDefault();
  
  let formData;
  if (channel === 'gmail') {
    formData = gmailForm;
  } else if (channel === 'whatsapp') {
    formData = whatsappForm;
  } else {
    formData = webForm;
  }
  
  try {
    const response = await fetch(`/webhooks/${channel}/test`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formData),
    });
    
    const result = await response.json();
    console.log('Success:', result);
    
    // Show success notification
  } catch (error) {
    console.error('Error:', error);
    // Show error notification
  }
};
```

## 📱 Mobile Responsive

The component automatically adapts:
- **Desktop**: 3 cards in a row
- **Tablet**: 2 cards, then 1 below
- **Mobile**: 1 card per row (stacked)

## 🎭 Animations

All animations are CSS-based for performance:
- Card hover: `translateY(-4px)`
- Card select: `translateY(-8px)` + glow
- Panel slide: `reveal-up` keyframe
- Tab switch: `fade-in` keyframe

## 🧪 Testing

### Test the component:

```jsx
// In your test file
import { render, screen, fireEvent } from '@testing-library/react';
import ChannelAgentSelector from './src/web-form/ChannelAgentSelector';

test('renders channel cards', () => {
  render(<ChannelAgentSelector />);
  
  expect(screen.getByText('Gmail')).toBeInTheDocument();
  expect(screen.getByText('WhatsApp')).toBeInTheDocument();
  expect(screen.getByText('Web Form')).toBeInTheDocument();
});

test('opens panel when card clicked', () => {
  render(<ChannelAgentSelector />);
  
  fireEvent.click(screen.getByText('Select'));
  
  expect(screen.getByText('Send Email')).toBeInTheDocument();
});
```

## 🎨 Customization

### Change colors:

```jsx
// In the CHANNELS object
const CHANNELS = {
  gmail: {
    ...
    color: '#your-custom-color',
  },
  // ...
};
```

### Add more channels:

```jsx
const CHANNELS = {
  // ... existing channels
  telegram: {
    id: 'telegram',
    name: 'Telegram',
    icon: '✈️',
    subtitle: 'Instant Messaging',
    // ... rest of config
  },
};
```

## 📝 Notes

- All styles are inline (no external CSS needed)
- Component uses React hooks (useState)
- No external dependencies besides React
- Works with React 16.8+

## 🐛 Troubleshooting

### Panel not opening?
- Check that `selectedChannel` state is updating
- Verify onClick handler is firing

### Styles not applying?
- Ensure you're using a CSS-in-JS compatible setup
- Check for conflicting global styles

### Mobile not responsive?
- Verify grid-template-columns is using auto-fit
- Check minmax value (should be 320px)

## 📄 License

Created for FlowSync CRM - Hackathon 5
Author: Fatima Nazeer
