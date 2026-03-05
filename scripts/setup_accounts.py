"""
FlowSync Customer Success FTE - Account Setup Wizard

Interactive script to configure real Gmail, WhatsApp, and other accounts.
Run: python scripts/setup_accounts.py
"""

import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# Colors for terminal
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}  {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")

def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")

def get_input(prompt, default=None, secure=False):
    """Get user input with optional default."""
    if default:
        full_prompt = f"{prompt} [{default}]: "
    else:
        full_prompt = f"{prompt}: "
    
    value = input(full_prompt).strip()
    return value if value else default

def check_env_file():
    """Check if .env file exists."""
    env_path = Path('.env')
    
    if env_path.exists():
        print_info("Found existing .env file")
        overwrite = input("Overwrite existing configuration? (y/n): ").lower()
        if overwrite != 'y':
            print_info("Keeping existing configuration")
            load_dotenv()
            return False
    
    return True

def setup_gemini():
    """Configure Gemini API."""
    print_header("Step 1: Gemini API Configuration")
    
    print_info("Get your API key from: https://makersuite.google.com/app/apikey")
    print()
    
    api_key = get_input("Enter Gemini API Key")
    
    if not api_key:
        print_error("API key is required")
        return None
    
    # Test the key (basic validation)
    if len(api_key) < 20:
        print_warning("API key seems short, but continuing...")
    
    print_success("Gemini API configured")
    
    return {
        'GEMINI_API_KEY': api_key,
        'GEMINI_MODEL': 'gemini-2.0-flash',
        'GEMINI_BASE_URL': 'https://generativelanguage.googleapis.com/v1beta/openai/'
    }

def setup_gmail():
    """Configure Gmail API."""
    print_header("Step 2: Gmail Configuration")
    
    print_info("Gmail integration requires Google Cloud Service Account")
    print()
    print("Setup steps:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project")
    print("3. Enable Gmail API")
    print("4. Create Service Account")
    print("5. Download JSON key")
    print()
    
    skip = get_input("Skip Gmail setup for now? (y/n)", "y")
    if skip.lower() == 'y':
        print_info("Gmail setup skipped")
        return {}
    
    print()
    print_info("Paste your Service Account JSON credentials:")
    print("(Single line or multi-line, we'll parse it)")
    
    try:
        credentials_input = input("Credentials: ").strip()
        
        # Try to parse as JSON
        try:
            credentials = json.loads(credentials_input)
            credentials_str = json.dumps(credentials)
        except json.JSONDecodeError:
            # Might be multi-line, try reading more
            credentials_str = credentials_input
        
        support_email = get_input("Support Email Address", "support@yourcompany.com")
        
        print_success("Gmail configured")
        
        return {
            'GMAIL_API_CREDENTIALS': credentials_str,
            'GMAIL_SUPPORT_EMAIL': support_email
        }
    except Exception as e:
        print_warning(f"Gmail setup skipped due to error: {e}")
        return {}

def setup_twilio():
    """Configure Twilio WhatsApp."""
    print_header("Step 3: Twilio WhatsApp Configuration")
    
    print_info("Twilio is required for WhatsApp integration")
    print()
    print("Setup steps:")
    print("1. Sign up at https://www.twilio.com/")
    print("2. Go to Messaging → Try it out → WhatsApp")
    print("3. Follow instructions to join sandbox")
    print("4. Copy Account SID and Auth Token")
    print()
    
    skip = get_input("Skip WhatsApp setup for now? (y/n)", "y")
    if skip.lower() == 'y':
        print_info("WhatsApp setup skipped")
        return {}
    
    account_sid = get_input("Twilio Account SID")
    auth_token = get_input("Twilio Auth Token")
    whatsapp_number = get_input("WhatsApp Number", "+14155238886")
    
    if not account_sid or not auth_token:
        print_warning("Missing credentials, skipping WhatsApp")
        return {}
    
    print_success("Twilio WhatsApp configured")
    
    return {
        'TWILIO_ACCOUNT_SID': account_sid,
        'TWILIO_AUTH_TOKEN': auth_token,
        'TWILIO_WHATSAPP_NUMBER': whatsapp_number
    }

def setup_database():
    """Configure database."""
    print_header("Step 4: Database Configuration")
    
    print_info("PostgreSQL database connection")
    print()
    
    db_user = get_input("Database User", "fte_user")
    db_password = get_input("Database Password", "fte_password")
    db_host = get_input("Database Host", "localhost")
    db_port = get_input("Database Port", "5432")
    db_name = get_input("Database Name", "fte_db")
    
    database_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    
    print_success("Database configured")
    
    return {
        'DATABASE_URL': database_url,
        'DATABASE_POOL_SIZE': '10'
    }

def setup_kafka():
    """Configure Kafka."""
    print_header("Step 5: Kafka Configuration")
    
    print_info("Kafka message queue configuration")
    print()
    
    kafka_host = get_input("Kafka Host", "localhost")
    kafka_port = get_input("Kafka Port", "9092")
    
    bootstrap_servers = f"{kafka_host}:{kafka_port}"
    
    print_success("Kafka configured")
    
    return {
        'KAFKA_BOOTSTRAP_SERVERS': bootstrap_servers,
        'KAFKA_TOPIC_MESSAGES': 'customer-messages',
        'KAFKA_TOPIC_RESPONSES': 'agent-responses',
        'KAFKA_TOPIC_METRICS': 'agent-metrics',
        'KAFKA_TOPIC_ESCALATIONS': 'agent-escalations'
    }

def save_env(config):
    """Save configuration to .env file."""
    print_header("Saving Configuration")
    
    env_content = "# FlowSync Customer Success FTE - Environment Configuration\n"
    env_content += "# Auto-generated by setup_accounts.py\n\n"
    
    for key, value in config.items():
        if value:
            env_content += f"{key}={value}\n"
    
    env_path = Path('.env')
    
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        # Set secure permissions on Unix systems
        if os.name != 'nt':
            os.chmod(env_path, 0o600)
        
        print_success(f"Configuration saved to {env_path.absolute()}")
        print_info("Keep this file secure - it contains sensitive credentials!")
        
        return True
    except Exception as e:
        print_error(f"Failed to save configuration: {e}")
        return False

def verify_setup():
    """Verify the setup."""
    print_header("Verifying Setup")
    
    load_dotenv()
    
    checks = [
        ('GEMINI_API_KEY', 'Gemini API'),
        ('DATABASE_URL', 'Database'),
        ('KAFKA_BOOTSTRAP_SERVERS', 'Kafka'),
    ]
    
    optional = [
        ('TWILIO_ACCOUNT_SID', 'Twilio WhatsApp'),
        ('GMAIL_API_CREDENTIALS', 'Gmail API'),
    ]
    
    print("Required Configuration:")
    for key, name in checks:
        if os.getenv(key):
            print_success(f"{name}: Configured")
        else:
            print_error(f"{name}: Missing")
    
    print("\nOptional Configuration:")
    for key, name in optional:
        if os.getenv(key):
            print_success(f"{name}: Configured")
        else:
            print_info(f"{name}: Not configured")
    
    print()

def main():
    """Main setup wizard."""
    print_header("FlowSync Customer Success FTE - Account Setup Wizard")
    
    print("This wizard will help you configure:")
    print("  • Gemini API (AI agent)")
    print("  • Gmail API (email channel)")
    print("  • Twilio WhatsApp (WhatsApp channel)")
    print("  • PostgreSQL (database)")
    print("  • Kafka (message queue)")
    print()
    
    # Check for existing .env
    if not check_env_file():
        verify_setup()
        return
    
    # Collect configuration
    config = {}
    
    # Required
    gemini_config = setup_gemini()
    if gemini_config:
        config.update(gemini_config)
    
    config.update(setup_database())
    config.update(setup_kafka())
    
    # Optional
    config.update(setup_gmail())
    config.update(setup_twilio())
    
    # Save
    if save_env(config):
        verify_setup()
        
        print_header("Next Steps")
        print("1. Review .env file and update any values if needed")
        print("2. Start the services:")
        print("   docker-compose up -d postgres kafka")
        print("3. Start the API server:")
        print("   python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000")
        print("4. Open dashboard:")
        print("   http://localhost:8000")
        print()
        print_success("Setup complete!")
    else:
        print_error("Setup failed. Please check errors above.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print_error(f"Setup failed: {e}")
        sys.exit(1)
