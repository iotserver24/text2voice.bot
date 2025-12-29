#!/usr/bin/env python3
"""
Enhanced TTS Bot Runner
Supports both Telegram and Discord bots
"""

import os
import sys
import argparse
import logging
from config import Config

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_telegram_bot():
    """Run the Telegram bot"""
    logger.info("Starting Telegram bot...")
    try:
        from main import main
        main()
    except ImportError as e:
        logger.error(f"Failed to import Telegram bot: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Telegram bot error: {e}")
        sys.exit(1)

def run_discord_bot():
    """Run the Discord bot"""
    logger.info("Starting Discord bot...")
    try:
        from discord_bot import run_discord_bot
        run_discord_bot()
    except ImportError as e:
        logger.error(f"Failed to import Discord bot: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Discord bot error: {e}")
        sys.exit(1)

def run_both():
    """Run both Telegram and Discord bots"""
    logger.info("Starting both Telegram and Discord bots...")
    import threading
    
    # Start Telegram bot in a separate thread
    telegram_thread = threading.Thread(target=run_telegram_bot)
    telegram_thread.daemon = True
    telegram_thread.start()
    
    # Start Discord bot in main thread
    run_discord_bot()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Enhanced TTS Bot Runner')
    parser.add_argument(
        '--platform', '-p',
        choices=['telegram', 'discord', 'both'],
        default='telegram',
        help='Platform to run the bot on (default: telegram)'
    )
    
    args = parser.parse_args()
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    # Run the appropriate bot
    if args.platform == 'telegram':
        run_telegram_bot()
    elif args.platform == 'discord':
        run_discord_bot()
    elif args.platform == 'both':
        run_both()

if __name__ == '__main__':
    main()
