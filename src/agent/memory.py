"""
Conversation Memory Module for FlowSync Customer Success AI Agent.

Handles conversation history, state tracking, sentiment trends,
and cross-channel customer identification.
"""

import json
import os
from datetime import datetime
from typing import Optional
from pathlib import Path


class ConversationMemory:
    """
    Manages conversation history and state for customer interactions.
    
    Stores data in JSON file for persistence (to be replaced with PostgreSQL in Phase 2).
    """
    
    def __init__(self, memory_file: Optional[str] = None):
        """
        Initialize conversation memory.
        
        Args:
            memory_file: Path to JSON file for storage. Defaults to memory.json
        """
        if memory_file is None:
            memory_file = str(Path(__file__).parent / "memory.json")
        
        self.memory_file = Path(memory_file)
        self._ensure_memory_file()
    
    def _ensure_memory_file(self):
        """Create memory file if it doesn't exist."""
        if not self.memory_file.exists():
            self._save_data({"conversations": {}, "customers": {}})
    
    def _load_data(self) -> dict:
        """Load data from memory file."""
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"conversations": {}, "customers": {}}
    
    def _save_data(self, data: dict):
        """Save data to memory file."""
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    
    def _get_customer_id(self, email: str, phone: str = "", name: str = "") -> str:
        """
        Get or create customer ID based on email, phone, or name.
        
        Email is primary identifier, phone is secondary (WhatsApp), name is fallback.
        
        Args:
            email: Customer email address
            phone: Customer phone number
            name: Customer name
            
        Returns:
            Unique customer ID string
        """
        if email:
            return f"email:{email.lower().strip()}"
        elif phone:
            return f"phone:{phone.strip()}"
        elif name:
            return f"name:{name.lower().strip()}"
        else:
            return f"anonymous:{datetime.now().isoformat()}"
    
    def get_customer_profile(self, customer_id: str) -> Optional[dict]:
        """
        Get customer profile with all conversation history.
        
        Args:
            customer_id: Customer identifier
            
        Returns:
            Customer profile dict or None if not found
        """
        data = self._load_data()
        return data["customers"].get(customer_id)
    
    def get_or_create_customer(self, email: str, phone: str = "", name: str = "") -> dict:
        """
        Get existing customer or create new profile.
        
        Args:
            email: Customer email address
            phone: Customer phone number  
            name: Customer name
            
        Returns:
            Customer profile dict
        """
        customer_id = self._get_customer_id(email, phone, name)
        data = self._load_data()
        
        if customer_id in data["customers"]:
            return data["customers"][customer_id]
        
        # Create new customer profile
        profile = {
            "customer_id": customer_id,
            "email": email,
            "phone": phone,
            "name": name,
            "channels_used": [],
            "total_conversations": 0,
            "total_messages": 0,
            "escalation_count": 0,
            "created_at": datetime.now().isoformat(),
            "last_contacted": datetime.now().isoformat(),
        }
        
        data["customers"][customer_id] = profile
        self._save_data(data)
        
        return profile
    
    def update_customer_channels(self, customer_id: str, channel: str):
        """
        Track which channels a customer has used.
        
        Args:
            customer_id: Customer identifier
            channel: Channel name (email, whatsapp, web_form)
        """
        data = self._load_data()
        
        if customer_id in data["customers"]:
            if channel not in data["customers"][customer_id]["channels_used"]:
                data["customers"][customer_id]["channels_used"].append(channel)
            self._save_data(data)
    
    def get_conversation_history(self, customer_id: str, limit: int = 10) -> list:
        """
        Get recent conversation history for a customer.
        
        Args:
            customer_id: Customer identifier
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversation dicts, most recent first
        """
        data = self._load_data()
        
        # Get all conversations for this customer
        customer_conversations = []
        for conv_id, conv in data["conversations"].items():
            if conv.get("customer_id") == customer_id:
                customer_conversations.append(conv)
        
        # Sort by last_updated, most recent first
        customer_conversations.sort(
            key=lambda x: x.get("last_updated", ""), 
            reverse=True
        )
        
        return customer_conversations[:limit]
    
    def get_active_conversation(self, customer_id: str) -> Optional[dict]:
        """
        Get the most recent open conversation for a customer.
        
        Args:
            customer_id: Customer identifier
            
        Returns:
            Active conversation dict or None
        """
        data = self._load_data()
        
        for conv_id, conv in data["conversations"].items():
            if (conv.get("customer_id") == customer_id and 
                conv.get("resolution_status") == "open"):
                return conv
        
        return None
    
    def create_conversation(self, customer_id: str, channel: str, 
                           initial_message: dict) -> dict:
        """
        Create a new conversation for a customer.
        
        Args:
            customer_id: Customer identifier
            channel: Channel name
            initial_message: First message dict
            
        Returns:
            New conversation dict
        """
        data = self._load_data()
        
        conv_id = f"conv_{customer_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        conversation = {
            "conversation_id": conv_id,
            "customer_id": customer_id,
            "channel": channel,
            "messages": [initial_message],
            "sentiment_history": [initial_message.get("sentiment", "neutral")],
            "topics_discussed": list(initial_message.get("topics", [])),
            "resolution_status": "open",
            "escalated": False,
            "escalation_reason": None,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
        }
        
        data["conversations"][conv_id] = conversation
        
        # Update customer stats
        if customer_id in data["customers"]:
            data["customers"][customer_id]["total_conversations"] += 1
            data["customers"][customer_id]["total_messages"] += 1
            data["customers"][customer_id]["last_contacted"] = datetime.now().isoformat()
            if channel not in data["customers"][customer_id]["channels_used"]:
                data["customers"][customer_id]["channels_used"].append(channel)
        
        self._save_data(data)
        
        return conversation
    
    def add_message_to_conversation(self, conversation_id: str, message: dict):
        """
        Add a message to an existing conversation.
        
        Args:
            conversation_id: Conversation identifier
            message: Message dict to add
        """
        data = self._load_data()
        
        if conversation_id in data["conversations"]:
            conv = data["conversations"][conversation_id]
            conv["messages"].append(message)
            
            # Update sentiment history
            if "sentiment" in message:
                conv["sentiment_history"].append(message["sentiment"])
            
            # Update topics
            topics = message.get("topics", [])
            for topic in topics:
                if topic not in conv["topics_discussed"]:
                    conv["topics_discussed"].append(topic)
            
            conv["last_updated"] = datetime.now().isoformat()
            
            # Update customer message count
            customer_id = conv["customer_id"]
            if customer_id in data["customers"]:
                data["customers"][customer_id]["total_messages"] += 1
                data["customers"][customer_id]["last_contacted"] = datetime.now().isoformat()
            
            self._save_data(data)
    
    def analyze_sentiment_trend(self, customer_id: str, window: int = 5) -> dict:
        """
        Analyze sentiment trend over recent messages.
        
        Args:
            customer_id: Customer identifier
            window: Number of recent messages to analyze
            
        Returns:
            Dict with trend analysis:
            - trend: "improving", "stable", "deteriorating"
            - sentiment_scores: list of numeric scores
            - escalation_recommended: bool
        """
        sentiment_map = {
            "positive": 5,
            "neutral": 3,
            "concerned": 2,
            "frustrated": 1,
            "urgent": 1,
            "angry": 0,
        }
        
        # Get recent conversations
        conversations = self.get_conversation_history(customer_id, limit=5)
        
        all_sentiments = []
        for conv in conversations:
            all_sentiments.extend(conv.get("sentiment_history", []))
        
        # Take last N sentiments
        recent_sentiments = all_sentiments[-window:]
        
        if len(recent_sentiments) < 2:
            return {
                "trend": "insufficient_data",
                "sentiment_scores": [],
                "escalation_recommended": False,
                "message_count": len(recent_sentiments),
            }
        
        # Convert to scores
        scores = [sentiment_map.get(s, 3) for s in recent_sentiments]
        
        # Calculate trend (compare first half to second half)
        mid = len(scores) // 2
        first_half_avg = sum(scores[:mid]) / mid if mid > 0 else 3
        second_half_avg = sum(scores[mid:]) / (len(scores) - mid) if len(scores) - mid > 0 else 3
        
        # Determine trend
        if second_half_avg >= first_half_avg + 0.5:
            trend = "improving"
        elif second_half_avg <= first_half_avg - 0.5:
            trend = "deteriorating"
        else:
            trend = "stable"
        
        # Recommend escalation if deteriorating over 3+ messages
        escalation_recommended = (
            trend == "deteriorating" and 
            len(scores) >= 3 and
            scores[-1] <= 2  # Current sentiment is concerned or worse
        )
        
        return {
            "trend": trend,
            "sentiment_scores": scores,
            "escalation_recommended": escalation_recommended,
            "message_count": len(recent_sentiments),
            "first_half_avg": first_half_avg,
            "second_half_avg": second_half_avg,
        }
    
    def mark_conversation_resolved(self, conversation_id: str):
        """
        Mark a conversation as resolved.
        
        Args:
            conversation_id: Conversation identifier
        """
        data = self._load_data()
        
        if conversation_id in data["conversations"]:
            data["conversations"][conversation_id]["resolution_status"] = "solved"
            data["conversations"][conversation_id]["last_updated"] = datetime.now().isoformat()
            self._save_data(data)
    
    def mark_conversation_escalated(self, conversation_id: str, reason: str):
        """
        Mark a conversation as escalated.
        
        Args:
            conversation_id: Conversation identifier
            reason: Reason for escalation
        """
        data = self._load_data()
        
        if conversation_id in data["conversations"]:
            conv = data["conversations"][conversation_id]
            conv["resolution_status"] = "escalated"
            conv["escalated"] = True
            conv["escalation_reason"] = reason
            conv["last_updated"] = datetime.now().isoformat()
            self._save_data(data)
            
            # Update customer escalation count
            customer_id = conv["customer_id"]
            if customer_id in data["customers"]:
                data["customers"][customer_id]["escalation_count"] += 1
                self._save_data(data)
    
    def get_customer_summary(self, customer_id: str) -> dict:
        """
        Get a summary of customer's interaction history.
        
        Args:
            customer_id: Customer identifier
            
        Returns:
            Summary dict with key stats
        """
        profile = self.get_customer_profile(customer_id)
        if not profile:
            return {}
        
        conversations = self.get_conversation_history(customer_id)
        
        # Calculate stats
        total_messages = sum(len(c.get("messages", [])) for c in conversations)
        escalated_count = sum(1 for c in conversations if c.get("escalated"))
        solved_count = sum(1 for c in conversations if c.get("resolution_status") == "solved")
        
        # Get sentiment trend
        sentiment_trend = self.analyze_sentiment_trend(customer_id)
        
        return {
            "customer_id": customer_id,
            "name": profile.get("name", ""),
            "email": profile.get("email", ""),
            "phone": profile.get("phone", ""),
            "channels_used": profile.get("channels_used", []),
            "total_conversations": len(conversations),
            "total_messages": total_messages,
            "escalation_count": profile.get("escalation_count", 0),
            "solved_count": solved_count,
            "sentiment_trend": sentiment_trend.get("trend", "unknown"),
            "sentiment_escalation_recommended": sentiment_trend.get("escalation_recommended", False),
            "last_contacted": profile.get("last_contacted", ""),
        }
    
    def clear_memory(self):
        """Clear all memory (useful for testing)."""
        self._save_data({"conversations": {}, "customers": {}})
    
    def export_conversation(self, conversation_id: str) -> Optional[dict]:
        """
        Export a full conversation for external use.
        
        Args:
            conversation_id: Conversation identifier
            
        Returns:
            Full conversation dict or None
        """
        data = self._load_data()
        return data["conversations"].get(conversation_id)
