"""
Configuration file for Eye-Controlled Shooter Game
Modify these values to customize the game experience
"""

# Screen Settings
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Game Mechanics
BULLET_SPEED = 10
TARGET_SPEED = 3
MAX_TARGETS = 5
GAME_DURATION = 60  # seconds
TARGET_SIZE = 50
CROSSHAIR_SIZE = 30

# Eye Tracking Settings
EAR_THRESHOLD = 0.25  # Lower values = more sensitive blink detection
BLINK_FRAMES = 3      # Number of frames required to confirm a blink
GAZE_THRESHOLD = 0.02 # Sensitivity for gaze direction detection

# Camera Settings
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Difficulty Presets
DIFFICULTY_EASY = {
    'BULLET_SPEED': 8,
    'TARGET_SPEED': 2,
    'MAX_TARGETS': 3,
    'GAME_DURATION': 90,
    'EAR_THRESHOLD': 0.3
}

DIFFICULTY_NORMAL = {
    'BULLET_SPEED': 10,
    'TARGET_SPEED': 3,
    'MAX_TARGETS': 5,
    'GAME_DURATION': 60,
    'EAR_THRESHOLD': 0.25
}

DIFFICULTY_HARD = {
    'BULLET_SPEED': 12,
    'TARGET_SPEED': 4,
    'MAX_TARGETS': 7,
    'GAME_DURATION': 45,
    'EAR_THRESHOLD': 0.2
}

# Current difficulty (change this to switch difficulty)
CURRENT_DIFFICULTY = DIFFICULTY_NORMAL