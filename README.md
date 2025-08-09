# Eye-Controlled Shooter Game

A hands-free shooter game that uses computer vision to track eye movements and blinks for aiming and shooting. Perfect for accessibility and an innovative gaming experience!

## Features

- **Eye Tracking**: Real-time gaze detection using MediaPipe Face Mesh
- **Blink Detection**: Shoot by blinking using Eye Aspect Ratio (EAR) calculation
- **Smooth Gameplay**: 60 FPS with responsive controls
- **Score System**: Track hits, shots fired, and accuracy
- **Accessibility**: Fully hands-free operation
- **Visual Feedback**: Real-time crosshair movement and game statistics

## Requirements

- Python 3.7 or higher
- Webcam (built-in or external)
- Good lighting conditions for optimal eye tracking

## Installation

1. **Clone or download this repository**
   ```bash
   cd "Eye-Controlled Shooter Game"
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the game**
   ```bash
   python eye_shooter_game.py
   ```

## How to Play

### Controls
- **Aiming**: Look left, center, or right to move the crosshair
- **Shooting**: Blink to fire bullets
- **Start Game**: Press SPACE to begin
- **Quit**: Press ESC to exit

### Game Mechanics
1. **Calibration**: The game automatically detects your eye movements
2. **Aiming**: Your gaze direction controls the crosshair position:
   - Look left → Crosshair moves to left zone
   - Look center → Crosshair stays in center
   - Look right → Crosshair moves to right zone
3. **Shooting**: A single blink fires one bullet in the crosshair's direction
4. **Targets**: Red circular targets spawn randomly and move horizontally
5. **Scoring**: Hit targets to increase your score (10 points per hit)
6. **Timer**: You have 60 seconds to achieve the highest score possible

### Tips for Best Performance
- **Lighting**: Ensure good, even lighting on your face
- **Camera Position**: Position your webcam at eye level
- **Distance**: Sit 2-3 feet away from the camera
- **Calibration**: Look around naturally to help the system learn your eye movements
- **Blinking**: Use deliberate, clear blinks to shoot

## Technical Details

### Eye Tracking Technology
- **MediaPipe Face Mesh**: Advanced facial landmark detection
- **468 facial landmarks**: Precise eye and iris tracking
- **Real-time processing**: 30 FPS eye tracking with 60 FPS gameplay

### Blink Detection Algorithm
- **Eye Aspect Ratio (EAR)**: Mathematical formula to detect eye closure
- **Threshold-based**: EAR < 0.25 indicates a blink
- **Frame counting**: Requires 3+ consecutive frames for reliable detection

### Gaze Direction Mapping
- **Iris Position**: Tracks iris center relative to eye corners
- **Three Zones**: Left, center, right gaze detection
- **Offset Calculation**: Uses horizontal iris displacement

## Code Structure

```
eye_shooter_game.py
├── EyeTracker class      # Eye tracking and blink detection
├── Bullet class          # Projectile mechanics
├── Target class          # Enemy target behavior
└── Game class            # Main game logic and rendering
```

### Key Classes

- **EyeTracker**: Handles MediaPipe integration, EAR calculation, and gaze detection
- **Bullet**: Manages bullet physics and collision detection
- **Target**: Controls enemy spawning, movement, and collision
- **Game**: Main game loop, rendering, and state management

## Troubleshooting

### Camera Issues
- **No camera detected**: Check if your webcam is connected and not used by other applications
- **Poor tracking**: Ensure good lighting and clean camera lens
- **Permission denied**: Grant camera access permissions to Python

### Performance Issues
- **Low FPS**: Close other applications using the camera
- **Lag in detection**: Reduce lighting complexity or move closer to camera
- **False blinks**: Adjust EAR_THRESHOLD in the code (default: 0.25)

### Calibration Tips
- **Inconsistent aiming**: Look around naturally for a few seconds to calibrate
- **Crosshair not moving**: Ensure your full face is visible in the camera
- **Shooting not working**: Try more deliberate, slower blinks

## Customization

### Game Settings (in eye_shooter_game.py)
```python
# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800

# Game difficulty
BULLET_SPEED = 10
TARGET_SPEED = 3
MAX_TARGETS = 5
GAME_DURATION = 60  # seconds

# Eye tracking sensitivity
EAR_THRESHOLD = 0.25  # Lower = more sensitive blink detection
BLINK_FRAMES = 3      # Frames required for blink confirmation
```

### Visual Customization
- Modify colors in the color constants section
- Adjust crosshair size with `CROSSHAIR_SIZE`
- Change target appearance in the `Target.draw()` method

## Accessibility Features

This game is designed with accessibility in mind:
- **Hands-free operation**: No keyboard or mouse required during gameplay
- **Visual feedback**: Clear crosshair and UI elements
- **Adjustable sensitivity**: Customizable blink and gaze thresholds
- **Simple controls**: Intuitive eye-based interaction

## Future Enhancements

Potential improvements for future versions:
- **Difficulty levels**: Adjustable game speed and target behavior
- **Sound effects**: Audio feedback for hits and game events
- **Multiplayer**: Competitive eye-tracking gameplay
- **Calibration wizard**: Guided setup for optimal tracking
- **Statistics tracking**: Long-term performance analytics
- **Custom crosshairs**: Different crosshair styles and colors

## Dependencies

- **OpenCV**: Computer vision and camera handling
- **MediaPipe**: Advanced face and eye landmark detection
- **Pygame**: Game engine and graphics rendering
- **NumPy**: Mathematical operations and array handling

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Ensure all dependencies are properly installed
3. Verify your camera is working with other applications
4. Try adjusting lighting conditions

---

**Enjoy your hands-free gaming experience!** 🎮👁️