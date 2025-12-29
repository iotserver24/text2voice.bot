#!/usr/bin/env python3
"""
Setup script for Enhanced TTS Bot
Helps users configure their environment and API keys
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file from template"""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_file.exists():
        print("⚠️  .env file already exists!")
        overwrite = input("Do you want to overwrite it? (y/N): ").lower()
        if overwrite != 'y':
            return
    
    if env_example.exists():
        content = env_example.read_text()
        env_file.write_text(content)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your API credentials")
    else:
        print("❌ .env.example file not found!")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'telethon',
        'requests',
        'python-dotenv',
        'boto3',
        'google-cloud-texttospeech',
        'azure-cognitiveservices-speech',
        'discord.py'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n📦 Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies are installed!")
    return True

def check_env_vars():
    """Check if required environment variables are set"""
    print("\n🔍 Checking environment variables...")
    
    required_vars = ['API_ID', 'API_HASH', 'BOT_TOKEN']
    optional_vars = [
        'GOOGLE_TTS_API_KEY',
        'AZURE_SPEECH_ENDPOINT',
        'AZURE_SPEECH_API_KEY',
        'AWS_ACCESS_KEY',
        'AWS_SECRET_KEY',
        'DISCORD_TOKEN'
    ]
    
    missing_required = []
    missing_optional = []
    
    for var in required_vars:
        if os.environ.get(var):
            print(f"✅ {var}")
        else:
            print(f"❌ {var} (Required)")
            missing_required.append(var)
    
    for var in optional_vars:
        if os.environ.get(var):
            print(f"✅ {var}")
        else:
            print(f"⚠️  {var} (Optional)")
            missing_optional.append(var)
    
    if missing_required:
        print(f"\n❌ Missing required variables: {', '.join(missing_required)}")
        print("Please set these in your .env file")
        return False
    
    if missing_optional:
        print(f"\n⚠️  Optional variables not set: {', '.join(missing_optional)}")
        print("These are optional but enable additional features")
    
    print("\n✅ Environment variables configured!")
    return True

def main():
    """Main setup function"""
    print("🚀 Enhanced TTS Bot Setup")
    print("=" * 40)
    
    # Step 1: Create .env file
    print("\n📝 Step 1: Environment Configuration")
    create_env_file()
    
    # Step 2: Check dependencies
    print("\n📦 Step 2: Dependencies Check")
    deps_ok = check_dependencies()
    
    # Step 3: Check environment variables
    print("\n🔐 Step 3: Environment Variables")
    env_ok = check_env_vars()
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 Setup Summary:")
    
    if deps_ok and env_ok:
        print("✅ Setup complete! You can now run the bot:")
        print("   Telegram Bot: python main.py")
        print("   Discord Bot: python discord_bot.py")
    else:
        print("❌ Setup incomplete. Please fix the issues above.")
        sys.exit(1)

if __name__ == '__main__':
    main()
