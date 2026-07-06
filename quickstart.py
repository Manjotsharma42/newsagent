"""
Quick start and setup script for the multi-language news agent.
Run this first to validate your setup and get started quickly.
"""

import os
import sys
import io
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def check_env_file():
    """Check if .env file exists and guide user to create it"""
    if not os.path.exists('.env'):
        print("\n⚠️  .env file not found!")
        print("Creating .env from .env.example...\n")
        
        if os.path.exists('.env.example'):
            with open('.env.example', 'r') as f:
                content = f.read()
            with open('.env', 'w') as f:
                f.write(content)
            print("✅ .env file created!")
            print("📝 Please edit .env and add your API keys:")
            print("   - NEWSAPI_KEY (get from https://newsapi.org)")
            print("   - OPENAI_API_KEY (get from https://platform.openai.com)\n")
            return False
        else:
            print("❌ .env.example not found!")
            return False
    return True


def check_requirements():
    """Check if all required packages are installed"""
    print("\n🔍 Checking dependencies...")
    
    required_packages = [
        'requests',
        'openai',
        'schedule',
        'dotenv'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt\n")
        return False
    
    print("✅ All dependencies installed!\n")
    return True


def validate_config():
    """Validate configuration"""
    from utils import print_validation_report
    
    print("\n🔐 Validating configuration...")
    print_validation_report()


def print_quick_start():
    """Print quick start guide"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║         🚀 MULTI-LANGUAGE NEWS AI AGENT - QUICK START         ║
╚════════════════════════════════════════════════════════════════╝

📦 PROJECT SETUP COMPLETE!

Next Steps:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣  GET YOUR API KEYS
   • NewsAPI: https://newsapi.org (free tier available)
   • OpenAI: https://platform.openai.com/account/api-keys

2️⃣  CONFIGURE YOUR ENVIRONMENT
   • Edit .env file with your API keys
   • Set delivery methods (email, database, etc.)
   • Set schedule interval (default: 60 minutes)

3️⃣  TRY YOUR FIRST RUN
   python "news ai agent.py" --run-once
   
   This will:
   ✓ Fetch top 5 articles from NewsAPI
   ✓ Summarize each article with GPT
   ✓ Translate to 8 languages
   ✓ Display results in console

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 COMMON COMMANDS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Run once (test):
  python "news ai agent.py" --run-once

Run with specific category:
  python "news ai agent.py" --run-once --category technology

Run on schedule (continuous):
  python "news ai agent.py" --schedule

Run on schedule with email delivery:
  # Configure email in .env first, then:
  python "news ai agent.py" --schedule

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️  CONFIGURATION FILE LOCATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• .env ..................... API keys & credentials
• config.py ................ Core settings
• news ai agent.py ......... Main application
• utils.py ................. Helper functions
• README.md ................ Full documentation

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 TIPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Start with console output (cheapest for testing)
• Use gpt-3.5-turbo to save on API costs
• Check logs for any issues: LOG_LEVEL=DEBUG in .env
• Save processed articles to database for later review
• Set up email delivery for daily digest summaries

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📖 LEARN MORE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Read README.md for:
• Detailed configuration guide
• Advanced usage examples
• Troubleshooting tips
• Security best practices
• Performance optimization

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 SUPPORTED NEWS CATEGORIES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• general (default)      • business      • entertainment
• health                 • science       • sports
• technology

Example:
  python "news ai agent.py" --run-once --category business

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌍 SUPPORTED LANGUAGES (8 total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

English • Spanish • French • German • Italian • Portuguese • Japanese • Chinese

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ You're ready to go! Start with: python "news ai agent.py" --run-once
    """)


def main():
    """Run quick start checks and setup"""
    print("\n" + "="*60)
    print("  MULTI-LANGUAGE NEWS AI AGENT - SETUP")
    print("="*60)
    
    # Check .env file
    env_ok = check_env_file()
    
    # Check requirements
    req_ok = check_requirements()
    
    # Validate config if possible
    try:
        validate_config()
    except Exception as e:
        print(f"⚠️  Could not validate config: {e}")
    
    # Print quick start guide
    print_quick_start()
    
    if not env_ok:
        print("\n⚠️  Please set up your .env file before running the agent!")
        sys.exit(1)
    
    if not req_ok:
        print("\n⚠️  Please install required packages first!")
        print("    Run: pip install -r requirements.txt")
        sys.exit(1)
    
    print("\n✅ Setup looks good! Ready to run the agent.\n")


if __name__ == "__main__":
    main()
