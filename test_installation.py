"""
Installation Test Script
Verifies that all dependencies are properly installed
"""

import sys

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing module imports...")
    
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe version: {mp.__version__}")
    except ImportError as e:
        print(f"✗ MediaPipe import failed: {e}")
        return False
    
    try:
        import pygame
        print(f"✓ Pygame version: {pygame.version.ver}")
    except ImportError as e:
        print(f"✗ Pygame import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✓ NumPy version: {np.__version__}")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    return True

def test_camera():
    """Test camera access"""
    print("\nTesting camera access...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("✗ Camera not accessible")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret and frame is not None:
            print("✓ Camera is working")
            print(f"  Frame size: {frame.shape[1]}x{frame.shape[0]}")
            return True
        else:
            print("✗ Camera detected but cannot capture frames")
            return False
            
    except Exception as e:
        print(f"✗ Camera test failed: {e}")
        return False

def test_mediapipe():
    """Test MediaPipe face detection"""
    print("\nTesting MediaPipe face detection...")
    
    try:
        import mediapipe as mp
        import cv2
        import numpy as np
        
        mp_face_mesh = mp.solutions.face_mesh
        face_mesh = mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Create a test image (simple face-like pattern)
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Process the test image
        results = face_mesh.process(test_image)
        
        print("✓ MediaPipe face mesh initialized successfully")
        return True
        
    except Exception as e:
        print(f"✗ MediaPipe test failed: {e}")
        return False

def test_pygame():
    """Test Pygame initialization"""
    print("\nTesting Pygame...")
    
    try:
        import pygame
        
        pygame.init()
        
        # Test display
        screen = pygame.display.set_mode((100, 100))
        pygame.display.set_caption("Test")
        
        # Test font
        font = pygame.font.Font(None, 36)
        
        # Test clock
        clock = pygame.time.Clock()
        
        pygame.quit()
        
        print("✓ Pygame initialized successfully")
        return True
        
    except Exception as e:
        print(f"✗ Pygame test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Eye-Controlled Shooter Game - Installation Test")
    print("=" * 50)
    
    print(f"Python version: {sys.version}")
    print()
    
    tests = [
        ("Module Imports", test_imports),
        ("Camera Access", test_camera),
        ("MediaPipe", test_mediapipe),
        ("Pygame", test_pygame)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 20)
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("TEST RESULTS")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
        print("Your system is ready to run the Eye-Controlled Shooter Game!")
        print("\nTo start the game, run:")
        print("  python eye_shooter_game.py")
        print("Or double-click: launch_game.bat")
    else:
        print("❌ SOME TESTS FAILED")
        print("Please resolve the issues above before running the game.")
        print("\nTroubleshooting tips:")
        print("1. Run: pip install -r requirements.txt")
        print("2. Check camera permissions")
        print("3. Ensure webcam is not in use by other applications")
    
    print("\nPress Enter to exit...")
    input()

if __name__ == "__main__":
    main()