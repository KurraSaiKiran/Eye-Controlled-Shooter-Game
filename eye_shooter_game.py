"""
Eye-Controlled Shooter Game
A hands-free shooter game controlled by eye movements and blinks
Uses MediaPipe for face detection and OpenCV for computer vision
"""

import cv2
import pygame
import numpy as np
import mediapipe as mp
import math
import random
import time
import sys
from typing import Tuple, List, Optional

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
CROSSHAIR_SIZE = 30
BULLET_SPEED = 10
TARGET_SIZE = 50
TARGET_SPEED = 3
MAX_TARGETS = 5
GAME_DURATION = 60  # seconds

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Eye Aspect Ratio (EAR) threshold for blink detection
EAR_THRESHOLD = 0.25
BLINK_FRAMES = 3

class EyeTracker:
    """Handles eye tracking and blink detection using MediaPipe"""
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Eye landmark indices for MediaPipe Face Mesh
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Specific indices for EAR calculation
        self.LEFT_EYE_EAR_INDICES = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_EAR_INDICES = [362, 385, 387, 263, 373, 380]
        
        # Iris tracking indices
        self.LEFT_IRIS_INDICES = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS_INDICES = [473, 474, 475, 476, 477]
        
        self.blink_counter = 0
        self.blink_detected = False
        
    def calculate_ear(self, eye_landmarks: List[Tuple[float, float]]) -> float:
        """Calculate Eye Aspect Ratio for blink detection"""
        # Vertical eye landmarks
        A = math.dist(eye_landmarks[1], eye_landmarks[5])
        B = math.dist(eye_landmarks[2], eye_landmarks[4])
        
        # Horizontal eye landmark
        C = math.dist(eye_landmarks[0], eye_landmarks[3])
        
        # EAR formula
        ear = (A + B) / (2.0 * C)
        return ear
    
    def get_gaze_direction(self, left_iris: Tuple[float, float], right_iris: Tuple[float, float], 
                          left_eye_center: Tuple[float, float], right_eye_center: Tuple[float, float]) -> str:
        """Determine gaze direction based on iris position relative to eye center"""
        # Calculate iris offset from eye center for each eye
        left_offset = left_iris[0] - left_eye_center[0]
        right_offset = right_iris[0] - right_eye_center[0]
        
        # Average the offsets
        avg_offset = (left_offset + right_offset) / 2
        
        # Adjusted threshold for better detection
        threshold = 0.015
        
        # Debug print to help troubleshoot
        print(f"Left iris: {left_iris[0]:.4f}, Left center: {left_eye_center[0]:.4f}, Left offset: {left_offset:.4f}")
        print(f"Right iris: {right_iris[0]:.4f}, Right center: {right_eye_center[0]:.4f}, Right offset: {right_offset:.4f}")
        print(f"Average offset: {avg_offset:.4f}")
        
        if avg_offset < -threshold:
            print("-> LEFT")
            return "left"
        elif avg_offset > threshold:
            print("-> RIGHT")
            return "right"
        else:
            print("-> CENTER")
            return "center"
    
    def process_frame(self, frame: np.ndarray) -> Tuple[Optional[str], bool]:
        """Process video frame and return gaze direction and blink status"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return None, False
        
        face_landmarks = results.multi_face_landmarks[0]
        h, w = frame.shape[:2]
        
        # Extract eye landmarks
        left_eye_landmarks = []
        right_eye_landmarks = []
        
        for idx in self.LEFT_EYE_EAR_INDICES:
            landmark = face_landmarks.landmark[idx]
            left_eye_landmarks.append((landmark.x, landmark.y))
        
        for idx in self.RIGHT_EYE_EAR_INDICES:
            landmark = face_landmarks.landmark[idx]
            right_eye_landmarks.append((landmark.x, landmark.y))
        
        # Calculate EAR for both eyes
        left_ear = self.calculate_ear(left_eye_landmarks)
        right_ear = self.calculate_ear(right_eye_landmarks)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Blink detection
        if avg_ear < EAR_THRESHOLD:
            self.blink_counter += 1
        else:
            if self.blink_counter >= BLINK_FRAMES:
                self.blink_detected = True
            self.blink_counter = 0
        
        # Get iris positions for gaze tracking
        left_iris = face_landmarks.landmark[468]  # Left iris center
        right_iris = face_landmarks.landmark[473]  # Right iris center
        
        # Get eye centers by calculating midpoint between inner and outer corners
        left_eye_inner = face_landmarks.landmark[133]  # Left eye inner corner
        left_eye_outer = face_landmarks.landmark[33]   # Left eye outer corner
        right_eye_inner = face_landmarks.landmark[362] # Right eye inner corner  
        right_eye_outer = face_landmarks.landmark[263] # Right eye outer corner
        
        # Calculate actual eye centers
        left_eye_center_x = (left_eye_inner.x + left_eye_outer.x) / 2
        left_eye_center_y = (left_eye_inner.y + left_eye_outer.y) / 2
        right_eye_center_x = (right_eye_inner.x + right_eye_outer.x) / 2
        right_eye_center_y = (right_eye_inner.y + right_eye_outer.y) / 2
        
        gaze_direction = self.get_gaze_direction(
            (left_iris.x, left_iris.y),
            (right_iris.x, right_iris.y),
            (left_eye_center_x, left_eye_center_y),
            (right_eye_center_x, right_eye_center_y)
        )
        
        # Check if blink was detected
        blink_occurred = self.blink_detected
        if self.blink_detected:
            self.blink_detected = False
        
        return gaze_direction, blink_occurred

class Bullet:
    """Bullet class for projectiles"""
    
    def __init__(self, x: float, y: float, direction: str):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = BULLET_SPEED
        self.radius = 5
        
        # Set bullet trajectory based on direction
        if direction == "left":
            self.dx = -self.speed * 0.7  # Diagonal left-up
            self.dy = -self.speed * 0.7
        elif direction == "right":
            self.dx = self.speed * 0.7   # Diagonal right-up
            self.dy = -self.speed * 0.7
        else:  # center - straight up
            self.dx = 0.0
            self.dy = -self.speed
    
    def update(self):
        """Update bullet position"""
        self.x += self.dx
        self.y += self.dy
    
    def is_off_screen(self) -> bool:
        """Check if bullet is off screen"""
        return (self.x < 0 or self.x > SCREEN_WIDTH or 
                self.y < 0 or self.y > SCREEN_HEIGHT)
    
    def draw(self, screen):
        """Draw bullet on screen"""
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)

class Target:
    """Target class for enemies"""
    
    def __init__(self):
        self.x = random.randint(TARGET_SIZE, SCREEN_WIDTH - TARGET_SIZE)
        self.y = random.randint(50, 200)  # Spawn in upper area
        self.size = TARGET_SIZE
        self.speed = random.uniform(1, TARGET_SPEED)
        self.direction = random.choice([-1, 1])
        self.color = RED
    
    def update(self):
        """Update target position"""
        self.x += self.speed * self.direction
        
        # Bounce off walls
        if self.x <= self.size or self.x >= SCREEN_WIDTH - self.size:
            self.direction *= -1
    
    def draw(self, screen):
        """Draw target on screen"""
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size // 4)
    
    def check_collision(self, bullet: Bullet) -> bool:
        """Check collision with bullet"""
        distance = math.sqrt((self.x - bullet.x) ** 2 + (self.y - bullet.y) ** 2)
        return distance < (self.size // 2 + bullet.radius)

class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Eye-Controlled Shooter Game")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.game_active = False
        self.score = 0
        self.shots_fired = 0
        self.start_time = 0
        self.game_time = GAME_DURATION
        
        # Game objects
        self.bullets = []
        self.targets = []
        self.crosshair_x = SCREEN_WIDTH // 2
        self.crosshair_y = SCREEN_HEIGHT - 100
        
        # Eye tracking
        self.eye_tracker = EyeTracker()
        self.camera = None
        self.gaze_direction = "center"
        
        # Font for UI
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        # Initialize camera
        self.init_camera()
    
    def init_camera(self):
        """Initialize camera for eye tracking"""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                print("Error: Could not open camera")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            return True
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def update_crosshair_position(self):
        """Update crosshair position based on gaze direction"""
        if self.gaze_direction == "left":
            self.crosshair_x = SCREEN_WIDTH // 4
        elif self.gaze_direction == "right":
            self.crosshair_x = 3 * SCREEN_WIDTH // 4
        else:  # center
            self.crosshair_x = SCREEN_WIDTH // 2
    
    def spawn_target(self):
        """Spawn a new target"""
        if len(self.targets) < MAX_TARGETS:
            self.targets.append(Target())
    
    def update_bullets(self):
        """Update all bullets"""
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
    
    def update_targets(self):
        """Update all targets"""
        for target in self.targets:
            target.update()
    
    def check_collisions(self):
        """Check collisions between bullets and targets"""
        for bullet in self.bullets[:]:
            for target in self.targets[:]:
                if target.check_collision(bullet):
                    self.bullets.remove(bullet)
                    self.targets.remove(target)
                    self.score += 10
                    break
    
    def draw_crosshair(self):
        """Draw crosshair"""
        # Draw crosshair lines
        pygame.draw.line(self.screen, GREEN, 
                        (self.crosshair_x - CROSSHAIR_SIZE, self.crosshair_y),
                        (self.crosshair_x + CROSSHAIR_SIZE, self.crosshair_y), 3)
        pygame.draw.line(self.screen, GREEN,
                        (self.crosshair_x, self.crosshair_y - CROSSHAIR_SIZE),
                        (self.crosshair_x, self.crosshair_y + CROSSHAIR_SIZE), 3)
        
        # Draw center dot
        pygame.draw.circle(self.screen, GREEN, (self.crosshair_x, self.crosshair_y), 5)
    
    def draw_ui(self):
        """Draw user interface elements"""
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Shots fired
        shots_text = self.font.render(f"Shots: {self.shots_fired}", True, WHITE)
        self.screen.blit(shots_text, (10, 50))
        
        # Time remaining
        time_remaining = max(0, self.game_time - (time.time() - self.start_time))
        time_text = self.font.render(f"Time: {int(time_remaining)}", True, WHITE)
        self.screen.blit(time_text, (10, 90))
        
        # Gaze direction indicator
        gaze_text = self.font.render(f"Gaze: {self.gaze_direction}", True, WHITE)
        self.screen.blit(gaze_text, (SCREEN_WIDTH - 200, 10))
        
        # Instructions
        if not self.game_active:
            instruction_text = self.font.render("Look around to aim, blink to shoot!", True, WHITE)
            text_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
            self.screen.blit(instruction_text, text_rect)
            
            start_text = self.font.render("Press SPACE to start or ESC to quit", True, WHITE)
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 140))
            self.screen.blit(start_text, start_rect)
    
    def draw_game_over(self):
        """Draw game over screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render("GAME OVER", True, WHITE)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        
        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(final_score_text, score_rect)
        
        accuracy = (self.score // 10) / max(1, self.shots_fired) * 100 if self.shots_fired > 0 else 0
        accuracy_text = self.font.render(f"Accuracy: {accuracy:.1f}%", True, WHITE)
        accuracy_rect = accuracy_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
        self.screen.blit(accuracy_text, accuracy_rect)
        
        restart_text = self.font.render("Press SPACE to play again or ESC to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(restart_text, restart_rect)
    
    def reset_game(self):
        """Reset game state"""
        self.score = 0
        self.shots_fired = 0
        self.bullets.clear()
        self.targets.clear()
        self.start_time = time.time()
        self.game_active = True
    
    def process_eye_tracking(self):
        """Process eye tracking input"""
        if self.camera is None:
            return
        
        ret, frame = self.camera.read()
        if not ret:
            return
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process frame for eye tracking
        gaze_direction, blink_detected = self.eye_tracker.process_frame(frame)
        
        if gaze_direction:
            self.gaze_direction = gaze_direction
            self.update_crosshair_position()
        
        # Handle blink (shoot)
        if blink_detected and self.game_active:
            bullet = Bullet(self.crosshair_x, self.crosshair_y, self.gaze_direction)
            self.bullets.append(bullet)
            self.shots_fired += 1
        
        # Display camera feed (optional - comment out for better performance)
        cv2.imshow("Eye Tracking", frame)
        cv2.waitKey(1)
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    if not self.game_active:
                        self.reset_game()
    
    def update_game(self):
        """Update game logic"""
        if not self.game_active:
            return
        
        # Check if game time is up
        if time.time() - self.start_time >= self.game_time:
            self.game_active = False
            return
        
        # Spawn targets randomly
        if random.random() < 0.02:  # 2% chance per frame
            self.spawn_target()
        
        # Update game objects
        self.update_bullets()
        self.update_targets()
        self.check_collisions()
    
    def draw(self):
        """Draw everything on screen"""
        self.screen.fill(BLACK)
        
        # Draw game objects
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        for target in self.targets:
            target.draw(self.screen)
        
        # Draw crosshair
        self.draw_crosshair()
        
        # Draw UI
        self.draw_ui()
        
        # Draw game over screen if needed
        if not self.game_active and self.start_time > 0:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        print("Eye-Controlled Shooter Game")
        print("Look around to aim, blink to shoot!")
        print("Press SPACE to start, ESC to quit")
        
        while self.running:
            # Process eye tracking
            self.process_eye_tracking()
            
            # Handle events
            self.handle_events()
            
            # Update game
            self.update_game()
            
            # Draw everything
            self.draw()
            
            # Control frame rate
            self.clock.tick(FPS)
        
        # Cleanup
        if self.camera:
            self.camera.release()
        cv2.destroyAllWindows()
        pygame.quit()

def main():
    """Main function"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()