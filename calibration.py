"""
Eye Tracking Calibration Utility
Helps users test and optimize their eye tracking setup
"""

import cv2
import numpy as np
import mediapipe as mp
import math
import time

class EyeCalibration:
    """Calibration utility for eye tracking"""
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Eye landmark indices
        self.LEFT_EYE_EAR_INDICES = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_EAR_INDICES = [362, 385, 387, 263, 373, 380]
        
        # Calibration data
        self.ear_values = []
        self.gaze_values = []
        self.blink_count = 0
        self.start_time = time.time()
        
    def calculate_ear(self, eye_landmarks):
        """Calculate Eye Aspect Ratio"""
        A = math.dist(eye_landmarks[1], eye_landmarks[5])
        B = math.dist(eye_landmarks[2], eye_landmarks[4])
        C = math.dist(eye_landmarks[0], eye_landmarks[3])
        ear = (A + B) / (2.0 * C)
        return ear
    
    def get_gaze_direction(self, left_iris, right_iris, left_eye_center, right_eye_center):
        """Get gaze direction"""
        left_offset = left_iris[0] - left_eye_center[0]
        right_offset = right_iris[0] - right_eye_center[0]
        avg_offset = (left_offset + right_offset) / 2
        return avg_offset
    
    def draw_instructions(self, frame):
        """Draw calibration instructions on frame"""
        height, width = frame.shape[:2]
        
        # Background for text
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (width - 10, 150), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Instructions
        instructions = [
            "Eye Tracking Calibration",
            "1. Look straight ahead",
            "2. Look left and right",
            "3. Blink naturally",
            "Press 'q' to quit, 'r' to reset stats"
        ]
        
        for i, instruction in enumerate(instructions):
            y = 30 + i * 25
            cv2.putText(frame, instruction, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, (255, 255, 255), 2)
    
    def draw_statistics(self, frame, ear_left, ear_right, gaze_offset):
        """Draw real-time statistics"""
        height, width = frame.shape[:2]
        
        # Statistics background
        overlay = frame.copy()
        cv2.rectangle(overlay, (width - 300, 10), (width - 10, 200), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Current values
        stats = [
            f"Left EAR: {ear_left:.3f}",
            f"Right EAR: {ear_right:.3f}",
            f"Avg EAR: {(ear_left + ear_right) / 2:.3f}",
            f"Gaze Offset: {gaze_offset:.3f}",
            f"Blinks: {self.blink_count}",
            f"Time: {int(time.time() - self.start_time)}s"
        ]
        
        for i, stat in enumerate(stats):
            y = 35 + i * 25
            cv2.putText(frame, stat, (width - 290, y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (255, 255, 255), 1)
        
        # EAR threshold line
        ear_avg = (ear_left + ear_right) / 2
        threshold = 0.25
        
        if ear_avg < threshold:
            cv2.putText(frame, "BLINK DETECTED!", (width - 290, 180), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            self.blink_count += 1
    
    def draw_gaze_indicator(self, frame, gaze_offset):
        """Draw gaze direction indicator"""
        height, width = frame.shape[:2]
        
        # Gaze indicator
        center_x = width // 2
        indicator_y = height - 50
        
        # Draw zones
        zone_width = width // 3
        cv2.rectangle(frame, (0, indicator_y - 20), (zone_width, indicator_y + 20), (100, 100, 100), 2)
        cv2.rectangle(frame, (zone_width, indicator_y - 20), (2 * zone_width, indicator_y + 20), (100, 100, 100), 2)
        cv2.rectangle(frame, (2 * zone_width, indicator_y - 20), (width, indicator_y + 20), (100, 100, 100), 2)
        
        # Zone labels
        cv2.putText(frame, "LEFT", (zone_width // 2 - 30, indicator_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "CENTER", (zone_width + zone_width // 2 - 40, indicator_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "RIGHT", (2 * zone_width + zone_width // 2 - 35, indicator_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Current gaze position
        threshold = 0.02
        if gaze_offset < -threshold:
            gaze_zone = 0  # Left
            color = (0, 255, 255)
        elif gaze_offset > threshold:
            gaze_zone = 2  # Right
            color = (0, 255, 255)
        else:
            gaze_zone = 1  # Center
            color = (0, 255, 0)
        
        # Highlight active zone
        zone_start = gaze_zone * zone_width
        zone_end = (gaze_zone + 1) * zone_width
        cv2.rectangle(frame, (zone_start, indicator_y - 20), (zone_end, indicator_y + 20), color, -1)
        cv2.rectangle(frame, (zone_start, indicator_y - 20), (zone_end, indicator_y + 20), (255, 255, 255), 2)
    
    def run_calibration(self):
        """Run the calibration process"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Eye Tracking Calibration Started")
        print("Follow the on-screen instructions")
        print("Press 'q' to quit, 'r' to reset statistics")
        
        last_ear = 0.3  # Initialize with open eye value
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame horizontally
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process frame
            results = self.face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                face_landmarks = results.multi_face_landmarks[0]
                
                # Get eye landmarks
                left_eye_landmarks = []
                right_eye_landmarks = []
                
                for idx in self.LEFT_EYE_EAR_INDICES:
                    landmark = face_landmarks.landmark[idx]
                    left_eye_landmarks.append((landmark.x, landmark.y))
                
                for idx in self.RIGHT_EYE_EAR_INDICES:
                    landmark = face_landmarks.landmark[idx]
                    right_eye_landmarks.append((landmark.x, landmark.y))
                
                # Calculate EAR
                left_ear = self.calculate_ear(left_eye_landmarks)
                right_ear = self.calculate_ear(right_eye_landmarks)
                
                # Get gaze direction
                left_iris = face_landmarks.landmark[468]
                right_iris = face_landmarks.landmark[473]
                left_eye_center = face_landmarks.landmark[33]
                right_eye_center = face_landmarks.landmark[362]
                
                gaze_offset = self.get_gaze_direction(
                    (left_iris.x, left_iris.y),
                    (right_iris.x, right_iris.y),
                    (left_eye_center.x, left_eye_center.y),
                    (right_eye_center.x, right_eye_center.y)
                )
                
                # Store calibration data
                self.ear_values.append((left_ear + right_ear) / 2)
                self.gaze_values.append(gaze_offset)
                
                # Keep only recent values
                if len(self.ear_values) > 100:
                    self.ear_values.pop(0)
                if len(self.gaze_values) > 100:
                    self.gaze_values.pop(0)
                
                # Draw visualizations
                self.draw_statistics(frame, left_ear, right_ear, gaze_offset)
                self.draw_gaze_indicator(frame, gaze_offset)
                
                # Draw face mesh (optional)
                self.mp_drawing.draw_landmarks(
                    frame, face_landmarks, self.mp_face_mesh.FACEMESH_CONTOURS,
                    None, self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1)
                )
            
            # Draw instructions
            self.draw_instructions(frame)
            
            # Show frame
            cv2.imshow('Eye Tracking Calibration', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.ear_values.clear()
                self.gaze_values.clear()
                self.blink_count = 0
                self.start_time = time.time()
                print("Statistics reset")
        
        # Show final statistics
        if self.ear_values and self.gaze_values:
            avg_ear = sum(self.ear_values) / len(self.ear_values)
            min_ear = min(self.ear_values)
            max_ear = max(self.ear_values)
            
            avg_gaze = sum(self.gaze_values) / len(self.gaze_values)
            gaze_range = max(self.gaze_values) - min(self.gaze_values)
            
            print("\n" + "="*50)
            print("CALIBRATION RESULTS")
            print("="*50)
            print(f"Average EAR: {avg_ear:.3f}")
            print(f"EAR Range: {min_ear:.3f} - {max_ear:.3f}")
            print(f"Recommended blink threshold: {avg_ear * 0.8:.3f}")
            print(f"Average gaze offset: {avg_gaze:.3f}")
            print(f"Gaze range: {gaze_range:.3f}")
            print(f"Total blinks detected: {self.blink_count}")
            print(f"Calibration time: {int(time.time() - self.start_time)} seconds")
            print("\nRecommendations:")
            if avg_ear < 0.2:
                print("- Your eyes appear small in the camera, move closer")
            elif avg_ear > 0.4:
                print("- Your eyes appear large in the camera, move further away")
            else:
                print("- Eye size looks good!")
            
            if gaze_range < 0.05:
                print("- Limited gaze range detected, try looking more extremely left/right")
            else:
                print("- Good gaze range detected!")
        
        cap.release()
        cv2.destroyAllWindows()

def main():
    """Main calibration function"""
    calibration = EyeCalibration()
    calibration.run_calibration()

if __name__ == "__main__":
    main()