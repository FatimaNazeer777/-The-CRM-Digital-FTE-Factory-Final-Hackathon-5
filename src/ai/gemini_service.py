"""
FlowSync Gemini AI Service
Provides AI-powered response generation and sentiment analysis
"""

import os
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

from config import gemini_client, GEMINI_MODEL

load_dotenv()


class GeminiService:
    """Service for interacting with Google Gemini AI"""

    def __init__(self):
        self.client = gemini_client
        self.model = os.getenv("GEMINI_MODEL", GEMINI_MODEL)
        self.enabled = os.getenv("ENABLE_AI_RESPONSES", "true").lower() == "true"

    async def generate_response(
        self,
        channel: str,
        subject: str,
        message: str,
        customer_name: str,
        conversation_history: Optional[List[Dict]] = None,
        knowledge_base_context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate AI response for customer message

        Returns:
            dict: {
                'response': str,
                'confidence': float,
                'suggested_action': str,
                'requires_escalation': bool
            }
        """
        if not self.enabled:
            return self._get_fallback_response(channel, subject, message)

        try:
            # Build prompt
            prompt = self._build_prompt(
                channel=channel,
                subject=subject,
                message=message,
                customer_name=customer_name,
                conversation_history=conversation_history,
                knowledge_base_context=knowledge_base_context
            )

            # Call Gemini API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500
            )

            ai_response = response.choices[0].message.content

            # Parse response
            return self._parse_ai_response(ai_response, channel)

        except Exception as e:
            print(f"[ERROR] Gemini API error: {e}")
            return self._get_fallback_response(channel, subject, message)

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI agent"""
        return """You are FlowSync AI Customer Success Agent. Your role is to:
1. Provide helpful, accurate, and empathetic responses to customer inquiries
2. Maintain a professional yet friendly tone
3. Resolve issues when possible, or escalate when necessary
4. Follow company guidelines and policies

FlowSync Products:
- FlowSync Core: Project management dashboard
- FlowSync Automate: Workflow automation builder
- FlowSync Connect: Integration hub
- FlowSync Analytics: Advanced reporting

Pricing:
- Starter: $12/user/month
- Professional: $24/user/month
- Enterprise: $49/user/month

Support Hours:
- Standard: Monday-Friday, 9 AM - 6 PM EST
- Enterprise: 24/7 priority support

Always:
- Acknowledge the customer's concern
- Provide clear, actionable solutions
- Offer additional help
- Keep responses concise but complete"""

    def _build_prompt(
        self,
        channel: str,
        subject: str,
        message: str,
        customer_name: str,
        conversation_history: Optional[List[Dict]] = None,
        knowledge_base_context: Optional[str] = None
    ) -> str:
        """Build the prompt for the AI"""
        prompt = f"""Customer: {customer_name}
Channel: {channel}
Subject: {subject}
Message: {message}
"""

        if conversation_history:
            prompt += "\nConversation History:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = "Customer" if msg.get('role') == 'user' else "Agent"
                prompt += f"{role}: {msg.get('content', '')}\n"

        if knowledge_base_context:
            prompt += f"\nRelevant Knowledge Base:\n{knowledge_base_context}\n"

        prompt += """
Generate a response following these guidelines:
1. Start with a friendly greeting
2. Acknowledge the specific issue
3. Provide a clear solution or next steps
4. Offer additional assistance
5. End professionally

Format your response as JSON:
{
    "response": "Your customer-facing response here",
    "confidence": 0.95,
    "suggested_action": "none|follow_up|escalate",
    "requires_escalation": false,
    "sentiment": "positive|neutral|negative|urgent",
    "category": "billing|technical|account|general"
}"""

        return prompt

    def _parse_ai_response(self, ai_response: str, channel: str) -> Dict[str, Any]:
        """Parse the AI response into structured format"""
        import json
        import re

        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', ai_response)
            if json_match:
                parsed = json.loads(json_match.group())
                return {
                    'response': self._format_response_for_channel(
                        parsed.get('response', ai_response),
                        channel
                    ),
                    'confidence': parsed.get('confidence', 0.8),
                    'suggested_action': parsed.get('suggested_action', 'none'),
                    'requires_escalation': parsed.get('requires_escalation', False),
                    'sentiment': parsed.get('sentiment', 'neutral'),
                    'category': parsed.get('category', 'general')
                }
        except:
            pass

        # Fallback parsing
        return {
            'response': self._format_response_for_channel(ai_response, channel),
            'confidence': 0.7,
            'suggested_action': 'none',
            'requires_escalation': False,
            'sentiment': 'neutral',
            'category': 'general'
        }

    def _format_response_for_channel(self, response: str, channel: str) -> str:
        """Format response based on channel"""
        if channel == 'whatsapp':
            # Shorter, more casual for WhatsApp
            lines = response.split('\n')
            return lines[0] if lines else response

        elif channel == 'gmail':
            # Formal email format
            return f"""{response}

Best regards,
FlowSync Support Team"""

        else:  # webform
            return response

    def _get_fallback_response(self, channel: str, subject: str, message: str) -> Dict[str, Any]:
        """Get fallback response when AI is unavailable"""
        responses = {
            'gmail': f"""Dear Customer,

Thank you for contacting FlowSync Support regarding: {subject}

We have received your message and our team will respond within 24 hours.

Reference: {subject}

Best regards,
FlowSync Support Team""",

            'whatsapp': f"Hi! Thanks for reaching out about '{subject}'. We've received your message and will help you shortly! 🚀",

            'webform': f"""Hello,

Thank you for contacting FlowSync.

We've received your request regarding: {subject}

Our team will respond within 24 hours.

Best regards,
FlowSync Support"""
        }

        return {
            'response': responses.get(channel, responses['webform']),
            'confidence': 0.5,
            'suggested_action': 'follow_up',
            'requires_escalation': False,
            'sentiment': 'neutral',
            'category': 'general'
        }

    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of a message"""
        try:
            prompt = f"""Analyze the sentiment of this customer message:

"{text}"

Return JSON:
{{
    "sentiment": "positive|neutral|negative|urgent",
    "confidence": 0.95,
    "urgency_level": 5,
    "keywords": ["keyword1", "keyword2"],
    "emotions": ["frustrated", "hopeful"]
}}"""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a sentiment analysis expert. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )

            import json
            import re

            ai_response = response.choices[0].message.content
            json_match = re.search(r'\{[\s\S]*\}', ai_response)

            if json_match:
                return json.loads(json_match.group())

        except Exception as e:
            print(f"[ERROR] Sentiment analysis error: {e}")

        # Fallback sentiment analysis
        text_lower = text.lower()
        urgent_words = ['urgent', 'asap', 'emergency', 'critical', 'broken', 'not working']
        negative_words = ['angry', 'frustrated', 'disappointed', 'terrible', 'worst']
        positive_words = ['great', 'awesome', 'love', 'thank', 'happy', 'excellent']

        urgency = sum(1 for word in urgent_words if word in text_lower)
        negativity = sum(1 for word in negative_words if word in text_lower)
        positivity = sum(1 for word in positive_words if word in text_lower)

        if urgency > 0:
            sentiment = 'urgent'
        elif negativity > positivity:
            sentiment = 'negative'
        elif positivity > negativity:
            sentiment = 'positive'
        else:
            sentiment = 'neutral'

        return {
            'sentiment': sentiment,
            'confidence': 0.6,
            'urgency_level': min(10, urgency * 3 + negativity),
            'keywords': [],
            'emotions': []
        }

    async def search_knowledge_base(
        self,
        query: str,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search knowledge base for relevant articles"""
        try:
            prompt = f"""Search for knowledge base articles relevant to: "{query}"
Category: {category or 'any'}

Return up to 3 relevant article summaries as JSON array:
[
    {{
        "title": "Article Title",
        "summary": "Brief summary",
        "relevance": 0.95
    }}
]"""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a knowledge base search expert. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=400
            )

            import json
            import re

            ai_response = response.choices[0].message.content
            json_match = re.search(r'\[[\s\S]*\]', ai_response)

            if json_match:
                return json.loads(json_match.group())

        except Exception as e:
            print(f"[ERROR] Knowledge base search error: {e}")

        return []


# Global service instance
gemini_service = GeminiService()


# Convenience functions
async def generate_ai_response(
    channel: str,
    subject: str,
    message: str,
    customer_name: str,
    **kwargs
) -> Dict[str, Any]:
    """Generate AI response for customer message"""
    return await gemini_service.generate_response(
        channel=channel,
        subject=subject,
        message=message,
        customer_name=customer_name,
        **kwargs
    )


async def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Analyze sentiment of a message"""
    return await gemini_service.analyze_sentiment(text)


async def search_knowledge_base(query: str, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Search knowledge base"""
    return await gemini_service.search_knowledge_base(query, category)
