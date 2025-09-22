#!/usr/bin/env python3
"""
Simple Snake Game Launcher
Installs pygame if needed and runs the game
"""

import subprocess
import sys
import os

def install_pygame():
    """Install pygame using pip"""
    print("Installing pygame...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
        print("✅ pygame installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install pygame")
        return False

def check_pygame():
    """Check if pygame is available"""
    try:
        import pygame
        return True
    except ImportError:
        return False

def main():
    """Main launcher function"""
    print("🐍 Python Snake Game Launcher")
    print("=" * 40)
    
    # Check if pygame is available
    if not check_pygame():
        print("pygame not found. Installing...")
        if not install_pygame():
            print("Cannot run game without pygame. Please install manually:")
            print("pip install pygame")
            return
    
    # Run the game
    print("🎮 Starting Snake Game...")
    try:
        # Import and run the game
        from snake_game import main as run_game
        run_game()
    except Exception as e:
        print(f"❌ Error running game: {e}")
        print("Make sure all files are in the correct location.")

if __name__ == "__main__":
    main()