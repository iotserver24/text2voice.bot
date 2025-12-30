#!/usr/bin/env python3
"""
Enhanced TTS Bot Launcher
Easy script to run different components of the TTS bot system.
"""

import sys
import argparse
import os
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import telethon
        import requests
        import fastapi
        print("✅ Core requirements satisfied")
        return True
    except ImportError as e:
        print(f"❌ Missing requirement: {e}")
        print("Please install requirements with: pip install -r requirements.txt")
        return False

def run_telegram_bot():
    """Run the enhanced Telegram bot"""
    print("🚀 Starting Enhanced Telegram Bot...")
    try:
        from enhanced_main import main
        main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

def run_discord_bot():
    """Run the Discord bot"""
    print("🚀 Starting Discord Bot...")
    try:
        from discord_bot import main
        main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

def run_api_server():
    """Run the REST API server"""
    print("🚀 Starting API Server...")
    try:
        from api_server import main
        main()
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

def run_legacy_bot():
    """Run the original legacy bot for compatibility"""
    print("🚀 Starting Legacy Telegram Bot...")
    try:
        from main import main as legacy_main
        legacy_main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

def show_status():
    """Show current configuration status"""
    print("🔍 TTS Bot Status Check\n")

    # Check config file
    config_file = Path("config.json")
    if config_file.exists():
        print("✅ Configuration file found")
    else:
        print("⚠️  Configuration file not found (using environment variables)")

    # Check environment variables
    env_vars = [
        'TELEGRAM_API_ID',
        'TELEGRAM_API_HASH',
        'TELEGRAM_BOT_TOKEN',
        'DISCORD_BOT_TOKEN',
        'OPENAI_API_KEY',
        'GOOGLE_APPLICATION_CREDENTIALS'
    ]

    print("\n📋 Environment Variables:")
    for var in env_vars:
        value = os.environ.get(var)
        if value:
            masked_value = value[:4] + "*" * (len(value) - 8) + value[-4:] if len(value) > 8 else "****"
            print(f"  ✅ {var}: {masked_value}")
        else:
            print(f"  ❌ {var}: Not set")

    # Test imports
    print("\n📦 Package Status:")
    packages = [
        ('telethon', 'Telegram Bot'),
        ('discord', 'Discord Bot'),
        ('fastapi', 'API Server'),
        ('google.cloud.texttospeech', 'Google TTS'),
        ('openai', 'OpenAI TTS'),
        ('boto3', 'AWS Polly'),
        ('azure.cognitiveservices.speech', 'Azure Speech')
    ]

    for package, feature in packages:
        try:
            __import__(package)
            print(f"  ✅ {feature}: Available")
        except ImportError:
            print(f"  ❌ {feature}: Not installed")

def main():
    """Main launcher function"""
    parser = argparse.ArgumentParser(
        description="Enhanced TTS Bot Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python launcher.py telegram     # Run Telegram bot
  python launcher.py discord      # Run Discord bot
  python launcher.py api          # Run API server
  python launcher.py status       # Show status
  python launcher.py legacy       # Run original bot
        """
    )

    parser.add_argument(
        'component',
        choices=['telegram', 'discord', 'api', 'legacy', 'status'],
        help='Component to run'
    )

    parser.add_argument(
        '--check',
        action='store_true',
        help='Check requirements before running'
    )

    args = parser.parse_args()

    if args.check and not check_requirements():
        sys.exit(1)

    if args.component == 'telegram':
        run_telegram_bot()
    elif args.component == 'discord':
        run_discord_bot()
    elif args.component == 'api':
        run_api_server()
    elif args.component == 'legacy':
        run_legacy_bot()
    elif args.component == 'status':
        show_status()
    else:
        print("Unknown component. Use --help for options.")

if __name__ == "__main__":
    main()