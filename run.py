#!/usr/bin/env python3
"""
Multi-Provider TTS Bot Launcher
Run both Telegram and Discord bots from a single script
"""

import os
import sys
import subprocess
import threading
import time
from dotenv import load_dotenv

load_dotenv()

def run_telegram_bot():
    """Run the Telegram bot"""
    print("🚀 Starting Telegram bot...")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Telegram bot failed: {e}")
    except KeyboardInterrupt:
        print("\n🛑 Telegram bot stopped")

def run_discord_bot():
    """Run the Discord bot"""
    print("🚀 Starting Discord bot...")
    try:
        subprocess.run([sys.executable, "discord_bot.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Discord bot failed: {e}")
    except KeyboardInterrupt:
        print("\n🛑 Discord bot stopped")

def main():
    """Main launcher function"""
    print("🤖 Multi-Provider TTS Bot Launcher")
    print("=" * 40)
    
    # Check which bots are configured
    telegram_ready = all([
        os.getenv('API_ID'),
        os.getenv('API_HASH'),
        os.getenv('BOT_TOKEN')
    ])
    
    discord_ready = os.getenv('DISCORD_TOKEN') is not None
    
    if not telegram_ready and not discord_ready:
        print("❌ No bot tokens found!")
        print("Please configure your .env file with at least one bot's credentials.")
        sys.exit(1)
    
    print("🔍 Configuration Status:")
    if telegram_ready:
        print("  ✅ Telegram bot: Ready")
    else:
        print("  ❌ Telegram bot: Not configured")
    
    if discord_ready:
        print("  ✅ Discord bot: Ready")
    else:
        print("  ❌ Discord bot: Not configured")
    
    print("\n🚀 Starting bots...")
    
    # Create threads for each bot
    threads = []
    
    if telegram_ready:
        telegram_thread = threading.Thread(target=run_telegram_bot)
        telegram_thread.daemon = True
        threads.append(telegram_thread)
    
    if discord_ready:
        discord_thread = threading.Thread(target=run_discord_bot)
        discord_thread.daemon = True
        threads.append(discord_thread)
    
    # Start all threads
    for thread in threads:
        thread.start()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down bots...")
        sys.exit(0)

if __name__ == '__main__':
    main()
