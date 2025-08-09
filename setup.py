"""
Setup script for Eye-Controlled Shooter Game
Handles dependency installation and basic system checks
"""

import subprocess
import sys
import os
import cv2

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required packages"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False

def check_camera():
    """Check if camera is available"""
    print("Checking camera access...")
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("⚠ Warning: Camera not detected or not accessible")
            print("Please ensure your webcam is connected and not in use by other applications")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print("✓ Camera is working properly")
            return True
        else:
            print("⚠ Warning: Camera detected but unable to capture frames")
            return False
    except Exception as e:
        print(f"Error checking camera: {e}")
        return False

def create_launcher():
    """Create a launcher script"""
    launcher_content = """@echo off
echo Starting Eye-Controlled Shooter Game...
python eye_shooter_game.py
pause
"""
    
    try:
        with open("launch_game.bat", "w") as f:
            f.write(launcher_content)
        print("✓ Created launch_game.bat for easy startup")
    except Exception as e:
        print(f"Warning: Could not create launcher: {e}")

def main():
    """Main setup function"""
    print("=" * 50)
    print("Eye-Controlled Shooter Game Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    # Install dependencies
    if not install_dependencies():
        input("Press Enter to exit...")
        return
    
    # Check camera
    camera_ok = check_camera()
    
    # Create launcher
    create_launcher()
    
    print("\n" + "=" * 50)
    print("Setup Complete!")
    print("=" * 50)
    
    if camera_ok:
        print("✓ All systems ready!")
        print("\nTo start the game:")
        print("1. Run: python eye_shooter_game.py")
        print("2. Or double-click: launch_game.bat")
    else:
        print("⚠ Setup complete but camera issues detected")
        print("Please resolve camera issues before playing")
    
    print("\nGame Controls:")
    print("- Look around to aim")
    print("- Blink to shoot")
    print("- Press SPACE to start")
    print("- Press ESC to quit")
    
    input("\nPress Enter to exit setup...")

if __name__ == "__main__":
    main()