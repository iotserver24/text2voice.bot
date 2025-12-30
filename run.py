#!/usr/bin/env python3
"""
Enhanced TTS Bot Launcher
Run both Telegram and Discord bots simultaneously
"""

import os
import sys
import threading
import time
from functions import check_service_availability

def run_telegram_bot():
    """Run the Telegram bot"""
    print("🤖 Starting Telegram bot...")
    try:
        from main import main as telegram_main
        telegram_main()
    except Exception as e:
        print(f"❌ Telegram bot error: {e}")

def run_discord_bot():
    """Run the Discord bot"""
    print("💬 Starting Discord bot...")
    try:
        from discord_bot import main as discord_main
        discord_main()
    except Exception as e:
        print(f"❌ Discord bot error: {e}")

def check_environment():
    """Check if required environment variables are set"""
    telegram_ready = bool(os.getenv('API_ID') and os.getenv('API_HASH') and os.getenv('BOT_TOKEN'))
    discord_ready = bool(os.getenv('DISCORD_TOKEN'))

    print("🔍 Environment Check:")
    print(f"  Telegram: {'✅' if telegram_ready else '❌'}")
    print(f"  Discord: {'✅' if discord_ready else '❌'}")
    print()

    # Check optional TTS providers
    google_ready = bool(os.getenv('GOOGLE_APPLICATION_CREDENTIALS'))
    azure_ready = bool(os.getenv('AZURE_SPEECH_KEY'))

    if google_ready:
        print("  Google Cloud TTS: ✅")
    if azure_ready:
        print("  Azure Speech Services: ✅")

    return telegram_ready, discord_ready

def main():
    """Main launcher function"""
    print("🎙️ Enhanced Multi-Provider TTS Bot Launcher")
    print("=" * 50)

    # Check environment variables
    telegram_ready, discord_ready = check_environment()

    # Check TTS provider availability
    if not check_service_availability():
        print("⚠️ Warning: No TTS providers available. Please configure at least one provider.")
        return

    if not telegram_ready and not discord_ready:
        print("❌ Neither Telegram nor Discord bots are configured. Please set environment variables.")
        print("📝 See .env.example for required variables.")
        return

    # Start bots in separate threads
    threads = []

    if telegram_ready:
        telegram_thread = threading.Thread(target=run_telegram_bot, daemon=True)
        threads.append(telegram_thread)

    if discord_ready:
        discord_thread = threading.Thread(target=run_discord_bot, daemon=True)
        threads.append(discord_thread)

    # Start all threads
    for thread in threads:
        thread.start()

    print("🚀 All bots started successfully!")
    print("Press Ctrl+C to stop all bots")

    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down bots...")
        sys.exit(0)

if __name__ == "__main__":
    main()