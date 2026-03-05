"""
FlowSync Web Form Channel Handler

Handles incoming submissions from the web support form.
Validates and normalizes form data for processing.
"""

import os
import re
import html
from datetime import datetime
from typing import Optional, Dict, Any, Tuple, List
from dotenv import load_dotenv

try:
    from pydantic import BaseModel, EmailStr, Field, validator
    PYDANTIC_AVAILABLE = True
except ImportError:
    PYDANTIC_AVAILABLE = False
    # Fallback without pydantic
    BaseModel = object
    EmailStr = str
    Field = lambda *args, **kwargs: None
    
    def validator(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

load_dotenv()


# =============================================================================
# Pydantic Models (if available)
# =============================================================================

if PYDANTIC_AVAILABLE:
    class WebFormSubmission(BaseModel):
        """
        Pydantic model for web form submission validation.
        """
        name: str = Field(..., min_length=1, max_length=255)
        email: EmailStr
        subject: str = Field(..., min_length=1, max_length=500)
        message: str = Field(..., min_length=10, max_length=2000)
        priority: str = Field(default="medium")
        company: Optional[str] = Field(default=None, max_length=255)
        phone: Optional[str] = Field(default=None, max_length=50)
        
        @validator("priority")
        def validate_priority(cls, v):
            valid_priorities = ["low", "medium", "high", "urgent"]
            if v.lower() not in valid_priorities:
                return "medium"
            return v.lower()
        
        @validator("message")
        def validate_message_content(cls, v):
            # Check for suspicious patterns
            suspicious_patterns = [
                r"<script",
                r"javascript:",
                r"on\w+\s*=",
                r"<iframe",
                r"<object",
                r"<embed",
            ]
            for pattern in suspicious_patterns:
                if re.search(pattern, v, re.IGNORECASE):
                    raise ValueError("Invalid content detected")
            return v
else:
    # Fallback class without pydantic
    class WebFormSubmission:
        """
        Simple data class for web form submission (fallback without pydantic).
        """
        def __init__(self, name: str, email: str, subject: str, 
                     message: str, priority: str = "medium",
                     company: str = None, phone: str = None):
            self.name = name
            self.email = email
            self.subject = subject
            self.message = message
            self.priority = priority
            self.company = company
            self.phone = phone


# =============================================================================
# Web Form Handler
# =============================================================================

class WebFormHandler:
    """
    Handler for web support form submissions.
    
    Validates and normalizes form data for processing.
    """
    
    # Validation constants
    MIN_MESSAGE_LENGTH = 10
    MAX_MESSAGE_LENGTH = 2000
    MAX_SUBJECT_LENGTH = 500
    MAX_NAME_LENGTH = 255
    
    # Suspicious patterns (XSS, injection attempts)
    SUSPICIOUS_PATTERNS = [
        r"<script[^>]*>",
        r"</script>",
        r"javascript:",
        r"on\w+\s*=",  # onclick=, onerror=, etc.
        r"<iframe[^>]*>",
        r"<object[^>]*>",
        r"<embed[^>]*>",
        r"<link[^>]*>",
        r"expression\s*\(",
        r"vbscript:",
        r"data:text/html",
    ]
    
    def __init__(self):
        """
        Initialize web form handler.
        
        No external API needed - receives data directly.
        """
        self.support_email = os.getenv("WEB_FORM_SUPPORT_EMAIL", "support@flowsync.io")
        self.webhook_url = os.getenv("WEB_FORM_WEBHOOK_URL", "")
    
    async def process_submission(self, submission: WebFormSubmission) -> dict:
        """
        Validate and normalize the form submission.
        
        Args:
            submission: WebFormSubmission object or dict
            
        Returns:
            Normalized message dict with:
            - channel: "web_form"
            - customer_email: str
            - customer_name: str
            - subject: str
            - message: str
            - priority: str
            - timestamp: str
        """
        # Convert to dict if it's a Pydantic model
        if hasattr(submission, "dict"):
            data = submission.dict()
        elif hasattr(submission, "__dict__"):
            data = submission.__dict__
        else:
            data = submission
        
        # Extract and sanitize fields
        name = self.sanitize_input(data.get("name", "Valued Customer"))
        email = data.get("email", "").strip().lower()
        subject = self.sanitize_input(data.get("subject", "No Subject"))
        message = self.sanitize_input(data.get("message", ""))
        priority = data.get("priority", "medium").lower()
        
        # Validate priority
        valid_priorities = ["low", "medium", "high", "urgent"]
        if priority not in valid_priorities:
            priority = "medium"
        
        return {
            "channel": "web_form",
            "customer_email": email,
            "customer_name": name,
            "subject": subject,
            "message": message,
            "priority": priority,
            "timestamp": datetime.now().isoformat(),
            "metadata": {
                "company": data.get("company"),
                "phone": data.get("phone"),
            }
        }
    
    def validate_submission(self, submission: WebFormSubmission) -> Tuple[bool, List[str]]:
        """
        Validate a web form submission.
        
        Args:
            submission: WebFormSubmission object or dict
            
        Returns:
            Tuple of (is_valid: bool, errors: list)
        """
        errors = []
        
        # Convert to dict
        if hasattr(submission, "dict"):
            data = submission.dict()
        elif hasattr(submission, "__dict__"):
            data = submission.__dict__
        else:
            data = submission
        
        # Validate name
        name = data.get("name", "").strip()
        if not name:
            errors.append("Name is required")
        elif len(name) > self.MAX_NAME_LENGTH:
            errors.append(f"Name must be under {self.MAX_NAME_LENGTH} characters")
        
        # Validate email
        email = data.get("email", "").strip()
        if not email:
            errors.append("Email is required")
        elif not self._is_valid_email(email):
            errors.append("Invalid email format")
        
        # Validate subject
        subject = data.get("subject", "").strip()
        if not subject:
            errors.append("Subject is required")
        elif len(subject) > self.MAX_SUBJECT_LENGTH:
            errors.append(f"Subject must be under {self.MAX_SUBJECT_LENGTH} characters")
        
        # Validate message
        message = data.get("message", "").strip()
        if not message:
            errors.append("Message is required")
        elif len(message) < self.MIN_MESSAGE_LENGTH:
            errors.append(f"Message must be at least {self.MIN_MESSAGE_LENGTH} characters")
        elif len(message) > self.MAX_MESSAGE_LENGTH:
            errors.append(f"Message must be under {self.MAX_MESSAGE_LENGTH} characters")
        
        # Check for suspicious content
        if message and self._contains_suspicious_content(message):
            errors.append("Message contains invalid content")
        
        # Validate priority
        priority = data.get("priority", "medium").lower()
        valid_priorities = ["low", "medium", "high", "urgent"]
        if priority not in valid_priorities:
            errors.append(f"Priority must be one of: {', '.join(valid_priorities)}")
        
        return (len(errors) == 0, errors)
    
    def sanitize_input(self, text: str) -> str:
        """
        Sanitize user input.
        
        Removes HTML tags, strips dangerous characters, normalizes whitespace.
        
        Args:
            text: Raw input text
            
        Returns:
            Sanitized text
        """
        if not text:
            return ""
        
        # Decode HTML entities
        text = html.unescape(text)
        
        # Remove HTML tags
        text = re.sub(r"<[^>]*>", "", text)
        
        # Remove dangerous characters/sequences
        text = re.sub(r"[<>\"'`]", "", text)
        
        # Remove null bytes and control characters
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email format."""
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return bool(re.match(pattern, email))
    
    def _contains_suspicious_content(self, text: str) -> bool:
        """Check if text contains suspicious patterns."""
        text_lower = text.lower()
        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False
    
    def detect_priority_from_content(self, message: str, subject: str = "") -> str:
        """
        Detect priority level from message content.
        
        Args:
            message: Message body
            subject: Optional subject line
            
        Returns:
            Detected priority: low, medium, high, or urgent
        """
        text = f"{subject} {message}".lower()
        
        # Urgent indicators
        urgent_keywords = [
            "urgent", "emergency", "asap", "immediately", "right now",
            "critical", "down", "outage", "broken", "not working",
            "can't work", "blocked", "deadline", "losing money",
        ]
        for keyword in urgent_keywords:
            if keyword in text:
                return "urgent"
        
        # High priority indicators
        high_keywords = [
            "important", "priority", "soon", "today", "this week",
            "enterprise", "paying customer", "escalate", "manager",
        ]
        for keyword in high_keywords:
            if keyword in text:
                return "high"
        
        # Low priority indicators
        low_keywords = [
            "question", "curious", "wondering", "when you get a chance",
            "feedback", "suggestion", "feature request",
        ]
        for keyword in low_keywords:
            if keyword in text:
                return "low"
        
        return "medium"


# =============================================================================
# Testing Utilities
# =============================================================================

def create_mock_web_form_submission(
    name: str = "Test User",
    email: str = "test@example.com",
    subject: str = "Test Subject",
    message: str = "This is a test message for the web form handler.",
    priority: str = "medium",
    company: str = None,
    phone: str = None,
) -> dict:
    """
    Create a mock web form submission for testing.
    
    Args:
        name: Customer name
        email: Customer email
        subject: Form subject
        message: Form message
        priority: Priority level
        company: Optional company name
        phone: Optional phone number
        
    Returns:
        Dict matching WebFormSubmission structure
    """
    return {
        "name": name,
        "email": email,
        "subject": subject,
        "message": message,
        "priority": priority,
        "company": company,
        "phone": phone,
    }


def create_malicious_web_form_submission() -> dict:
    """
    Create a malicious submission for testing validation.
    
    Returns:
        Dict with XSS/injection attempts
    """
    return {
        "name": "<script>alert('xss')</script>",
        "email": "test@example.com",
        "subject": "Test",
        "message": """Normal text
        <script>alert('xss')</script>
        <img src=x onerror=alert('xss')>
        javascript:alert('xss')
        <iframe src="evil.com"></iframe>
        """,
        "priority": "high",
    }


# =============================================================================
# Direct Testing
# =============================================================================

if __name__ == "__main__":
    import asyncio
    import json
    
    async def test_web_form_handler():
        """Test web form handler with mock data."""
        handler = WebFormHandler()
        
        # Test 1: Valid submission
        print("=== Test 1: Valid Submission ===")
        valid_submission = create_mock_web_form_submission(
            name="John Customer",
            email="john@example.com",
            subject="Help with password reset",
            message="Hi, I forgot my password and the reset email isn't coming through. I've checked spam. Can you help?",
            priority="high",
        )
        
        is_valid, errors = handler.validate_submission(valid_submission)
        print(f"Valid: {is_valid}")
        print(f"Errors: {errors}")
        
        result = await handler.process_submission(valid_submission)
        print("\nNormalized Output:")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        # Test 2: Malicious submission
        print("\n=== Test 2: Malicious Submission ===")
        malicious = create_malicious_web_form_submission()
        
        is_valid, errors = handler.validate_submission(malicious)
        print(f"Valid: {is_valid}")
        print(f"Errors: {errors}")
        
        # Test 3: Sanitization
        print("\n=== Test 3: Input Sanitization ===")
        dirty_input = "<script>alert('xss')</script>Hello   World<script>"
        clean = handler.sanitize_input(dirty_input)
        print(f"Input:  {dirty_input}")
        print(f"Output: {clean}")
        
        # Test 4: Priority detection
        print("\n=== Test 4: Priority Detection ===")
        test_cases = [
            ("URGENT: System down!", "Can't work, everything is broken"),
            ("Question about features", "Just wondering if you have X"),
            ("Feedback", "Great product, would love to see Y"),
            ("Integration help", "Need help with Salesforce sync"),
        ]
        
        for subject, message in test_cases:
            priority = handler.detect_priority_from_content(message, subject)
            print(f"  '{subject[:30]}...' -> {priority}")
        
        # Test 5: Invalid email
        print("\n=== Test 5: Invalid Email ===")
        invalid_email = create_mock_web_form_submission(
            email="not-an-email",
        )
        is_valid, errors = handler.validate_submission(invalid_email)
        print(f"Valid: {is_valid}")
        print(f"Errors: {errors}")
        
        # Test 6: Message too short
        print("\n=== Test 6: Message Too Short ===")
        short_message = create_mock_web_form_submission(
            message="Too short",
        )
        is_valid, errors = handler.validate_submission(short_message)
        print(f"Valid: {is_valid}")
        print(f"Errors: {errors}")
    
    asyncio.run(test_web_form_handler())
