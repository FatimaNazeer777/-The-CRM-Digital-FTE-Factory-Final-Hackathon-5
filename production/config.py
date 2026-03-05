"""
FlowSync Production Configuration

Environment variables and settings for the customer success agent.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://flowsync:password@localhost:5432/flowsync")
DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "10"))

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC_MESSAGES = os.getenv("KAFKA_TOPIC_MESSAGES", "customer-messages")
KAFKA_TOPIC_METRICS = os.getenv("KAFKA_TOPIC_METRICS", "agent-metrics")

# Channel Configuration
GMAIL_API_CREDENTIALS = os.getenv("GMAIL_API_CREDENTIALS", "")
WHATSAPP_API_KEY = os.getenv("WHATSAPP_API_KEY", "")
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_ID", "")

# Agent Configuration
AGENT_MAX_RETRIES = int(os.getenv("AGENT_MAX_RETRIES", "3"))
AGENT_TIMEOUT_SECONDS = int(os.getenv("AGENT_TIMEOUT_SECONDS", "30"))
SENTIMENT_ESCALATION_THRESHOLD = float(os.getenv("SENTIMENT_ESCALATION_THRESHOLD", "0.3"))

# Performance Configuration
MAX_CONCURRENT_CONVERSATIONS = int(os.getenv("MAX_CONCURRENT_CONVERSATIONS", "100"))
RESPONSE_TIME_TARGET_MS = int(os.getenv("RESPONSE_TIME_TARGET_MS", "2000"))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "json")
