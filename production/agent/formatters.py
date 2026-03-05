"""
FlowSync Channel Formatters

Response formatting utilities for email, WhatsApp, and web form channels.
"""

from typing import Optional
from dataclasses import dataclass
from enum import Enum


class Channel(str, Enum):
    """Supported communication channels."""
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    WEB_FORM = "web_form"


@dataclass
class ChannelConfig:
    """Configuration for each channel's formatting requirements."""
    max_words: Optional[int] = None
    max_chars: Optional[int] = None
    min_words: Optional[int] = None
    requires_greeting: bool = False
    requires_signature: bool = False
    tone: str = "professional"
    greeting_template: str = ""
    signature_template: str = ""


# Channel configurations
CHANNEL_CONFIGS = {
    Channel.EMAIL: ChannelConfig(
        max_words=500,
        max_chars=None,
        requires_greeting=True,
        requires_signature=True,
        tone="professional",
        greeting_template="Dear {name},",
        signature_template="Best regards,\nFlowSync Support Team",
    ),
    Channel.WHATSAPP: ChannelConfig(
        max_words=None,
        max_chars=300,
        requires_greeting=False,
        requires_signature=False,
        tone="casual",
        greeting_template="Hi {name}!",
        signature_template="",
    ),
    Channel.WEB_FORM: ChannelConfig(
        max_words=300,
        max_chars=None,
        min_words=100,
        requires_greeting=True,
        requires_signature=False,
        tone="semi-formal",
        greeting_template="Hello {name},",
        signature_template="",
    ),
}


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())


def count_chars(text: str) -> int:
    """Count characters in text."""
    return len(text)


def truncate_to_words(text: str, max_words: int) -> str:
    """Truncate text to maximum word count."""
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def truncate_to_chars(text: str, max_chars: int) -> str:
    """Truncate text to maximum character count."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars - 3] + "..."


def format_for_channel(
    response: str,
    channel: str,
    customer_name: str = "Valued Customer",
    ticket_id: Optional[str] = None,
    is_escalation: bool = False,
) -> dict:
    """
    Format a response for the specified channel.
    
    Args:
        response: Raw response text from the agent
        channel: Target channel (email, whatsapp, web_form)
        customer_name: Customer's name for personalization
        ticket_id: Optional ticket reference number
        is_escalation: Whether this is an escalation message
        
    Returns:
        Dictionary with formatted response and metadata:
        {
            "formatted_response": str,
            "character_count": int,
            "word_count": int,
            "meets_guidelines": bool,
            "truncated": bool,
            "channel": str,
        }
    """
    # Normalize channel
    channel = channel.lower().strip()
    channel_map = {
        "gmail": "email",
        "mail": "email",
        "wa": "whatsapp",
        "web": "web_form",
        "form": "web_form",
    }
    channel = channel_map.get(channel, channel)
    
    # Get channel configuration
    config = CHANNEL_CONFIGS.get(Channel(channel), CHANNEL_CONFIGS[Channel.WEB_FORM])
    
    # Track if we truncated
    truncated = False
    formatted = response
    
    # Apply channel-specific formatting
    if channel == "email":
        formatted = _format_email(formatted, customer_name, config, ticket_id, is_escalation)
    elif channel == "whatsapp":
        formatted = _format_whatsapp(formatted, customer_name, config, ticket_id, is_escalation)
    elif channel == "web_form":
        formatted = _format_web_form(formatted, customer_name, config, ticket_id, is_escalation)
    
    # Apply truncation if needed
    if config.max_chars and len(formatted) > config.max_chars:
        formatted = truncate_to_chars(formatted, config.max_chars)
        truncated = True
    
    if config.max_words and count_words(formatted) > config.max_words:
        formatted = truncate_to_words(formatted, config.max_words)
        truncated = True
    
    # Check if meets guidelines
    meets_guidelines = True
    word_count = count_words(formatted)
    char_count = count_chars(formatted)
    
    if config.max_chars and char_count > config.max_chars:
        meets_guidelines = False
    if config.max_words and word_count > config.max_words:
        meets_guidelines = False
    if config.min_words and word_count < config.min_words:
        meets_guidelines = False
    
    return {
        "formatted_response": formatted,
        "character_count": char_count,
        "word_count": word_count,
        "meets_guidelines": meets_guidelines,
        "truncated": truncated,
        "channel": channel,
    }


def _format_email(
    response: str,
    customer_name: str,
    config: ChannelConfig,
    ticket_id: Optional[str],
    is_escalation: bool,
) -> str:
    """Format response for email channel."""
    parts = []
    
    # Add greeting
    greeting = config.greeting_template.format(name=customer_name)
    parts.append(greeting)
    parts.append("")  # Empty line after greeting
    
    # Add ticket reference if escalation
    if is_escalation and ticket_id:
        parts.append(f"Ticket Reference: {ticket_id}")
        parts.append("")
    
    # Add response body
    parts.append(response)
    parts.append("")  # Empty line before signature
    
    # Add signature
    parts.append(config.signature_template)
    
    return "\n".join(parts)


def _format_whatsapp(
    response: str,
    customer_name: str,
    config: ChannelConfig,
    ticket_id: Optional[str],
    is_escalation: bool,
) -> str:
    """Format response for WhatsApp channel."""
    parts = []
    
    # Add optional greeting
    if customer_name and customer_name != "Valued Customer":
        greeting = config.greeting_template.format(name=customer_name)
        parts.append(greeting)
    
    # Add response (ensure it's concise)
    # WhatsApp messages should be short and conversational
    formatted_response = response.replace("\n", " ").strip()
    
    # If escalation, add ticket reference
    if is_escalation and ticket_id:
        formatted_response = f"Ticket: {ticket_id}. {formatted_response}"
    
    # Add help offer if not already present
    help_offers = ["let me know", "need more help", "further assistance", "any questions"]
    has_help_offer = any(phrase in formatted_response.lower() for phrase in help_offers)
    
    if not has_help_offer and not is_escalation:
        formatted_response += " Let me know if you need more help!"
    
    parts.append(formatted_response)
    
    return " ".join(parts)


def _format_web_form(
    response: str,
    customer_name: str,
    config: ChannelConfig,
    ticket_id: Optional[str],
    is_escalation: bool,
) -> str:
    """Format response for web form channel."""
    parts = []
    
    # Add greeting
    greeting = config.greeting_template.format(name=customer_name)
    parts.append(greeting)
    parts.append("")  # Empty line after greeting
    
    # Add ticket reference if available
    if ticket_id:
        parts.append(f"Ticket Reference: {ticket_id}")
        parts.append("")
    
    # Add response body with proper paragraph structure
    # Split on double newlines to preserve paragraphs
    paragraphs = response.split("\n\n")
    for para in paragraphs:
        para = para.strip()
        if para:
            parts.append(para)
            parts.append("")  # Empty line between paragraphs
    
    # Remove trailing empty line
    if parts and parts[-1] == "":
        parts.pop()
    
    return "\n".join(parts)


def format_for_channel_ascii(
    response: str,
    channel: str,
    customer_name: str = "Valued Customer",
    ticket_id: Optional[str] = None,
    is_escalation: bool = False,
) -> dict:
    """
    Format response with ASCII-only characters (for Windows terminal compatibility).
    
    Same as format_for_channel but ensures all characters are ASCII-safe.
    """
    result = format_for_channel(response, channel, customer_name, ticket_id, is_escalation)
    
    # Convert any non-ASCII characters to ASCII equivalents
    ascii_response = result["formatted_response"]
    ascii_replacements = {
        "—": "-",
        "–": "-",
        "…": "...",
        """: "'",
        """: "'",
        "–": "-",
        "•": "*",
        "→": "->",
        "✓": "[OK]",
        "×": "[X]",
        "★": "*",
        "❤": "<3",
    }
    
    for char, replacement in ascii_replacements.items():
        ascii_response = ascii_response.replace(char, replacement)
    
    # Remove any remaining non-ASCII characters
    ascii_response = ascii_response.encode("ascii", errors="replace").decode("ascii")
    
    result["formatted_response"] = ascii_response
    return result


def validate_response(
    formatted_response: str,
    channel: str,
) -> dict:
    """
    Validate a formatted response meets channel requirements.
    
    Args:
        formatted_response: The formatted response text
        channel: Target channel
        
    Returns:
        Validation result:
        {
            "valid": bool,
            "errors": list[str],
            "warnings": list[str],
            "word_count": int,
            "char_count": int,
        }
    """
    errors = []
    warnings = []
    
    config = CHANNEL_CONFIGS.get(Channel(channel), CHANNEL_CONFIGS[Channel.WEB_FORM])
    word_count = count_words(formatted_response)
    char_count = count_chars(formatted_response)
    
    # Check hard limits
    if config.max_chars and char_count > config.max_chars:
        errors.append(f"Character count ({char_count}) exceeds limit ({config.max_chars})")
    
    if config.max_words and word_count > config.max_words:
        errors.append(f"Word count ({word_count}) exceeds limit ({config.max_words})")
    
    # Check soft limits
    if config.min_words and word_count < config.min_words:
        warnings.append(f"Word count ({word_count}) below recommended minimum ({config.min_words})")
    
    # Check for required elements
    if config.requires_greeting:
        if not any(formatted_response.startswith(g) for g in ["Dear", "Hello", "Hi"]):
            warnings.append("Missing greeting")
    
    if config.requires_signature:
        if "regards" not in formatted_response.lower() and "team" not in formatted_response.lower():
            warnings.append("Missing signature")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "word_count": word_count,
        "char_count": char_count,
    }
