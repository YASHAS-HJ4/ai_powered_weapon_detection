"""
camera.py - Complete Video Camera Handler with Weapon Detection
Handles video streaming, frame capture, and real-time weapon detection
"""

import cv2
from app.detection import WeaponDetector
from config import Config
import threading
import time
import os
from datetime import datetime

class VideoCamera:
    def __init__(self):
        """Initialize video camera with error handling"""
        try:
            self.video = cv2.VideoCapture(Config.CAMERA_INDEX)
            
            if not self.video.isOpened():
                print("⚠️ Warning: Could not open camera. Trying alternative...")
                self.video = cv2.VideoCapture(0)
                
            # Set camera properties
            self.video.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
            self.video.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
            self.video.set(cv2.CAP_PROP_FPS, 30)
            
            # Verify camera is working
            ret, frame = self.video.read()
            if not ret:
                raise Exception("Camera is not returning frames")
                
            print(f"✓ Camera initialized successfully")
            print(f"  Resolution: {Config.CAMERA_WIDTH}x{Config.CAMERA_HEIGHT}")
            
        except Exception as e:
            print(f"✗ Camera initialization error: {e}")
            self.video = None
            raise
        
        # Initialize detector
        try:
            self.detector = WeaponDetector()
            print("✓ Weapon detector initialized")
        except Exception as e:
            print(f"✗ Detector initialization error: {e}")
            raise
        
        # Detection state
        self.current_detections = []
        self.last_detection_time = None
        self.frame_count = 0
        self.detection_count = 0
        
        # Thread lock for safe access
        self.lock = threading.Lock()
        
        # Performance tracking
        self.fps = 0
        self.last_fps_time = time.time()
        
        # Detection image saving
        if Config.SAVE_DETECTION_IMAGES:
            os.makedirs(Config.DETECTION_IMAGES_PATH, exist_ok=True)
        
    def __del__(self):
        """Release camera on deletion"""
        if self.video is not None and self.video.isOpened():
            self.video.release()
            print("✓ Camera released")
    
    def get_frame(self):
        """
        Get current frame with weapon detection
        Returns JPEG encoded frame
        """
        if self.video is None or not self.video.isOpened():
            print("✗ Camera is not available")
            return None
            
        success, frame = self.video.read()
        
        if not success:
            print("✗ Failed to read frame from camera")
            return None
        
        # Increment frame counter
        self.frame_count += 1
        
        # Calculate FPS every 30 frames
        if self.frame_count % 30 == 0:
            current_time = time.time()
            self.fps = 30 / (current_time - self.last_fps_time)
            self.last_fps_time = current_time
        
        # Run weapon detection
        try:
            annotated_frame, detections = self.detector.detect_weapons(frame)
            
            # Update detection state
            with self.lock:
                self.current_detections = detections
                if detections:
                    self.last_detection_time = time.time()
                    self.detection_count += 1
                    
                    # Save detection image if enabled
                    if Config.SAVE_DETECTION_IMAGES:
                        self._save_detection_image(annotated_frame, detections)
            
            # Add FPS counter to frame
            cv2.putText(annotated_frame, f"FPS: {self.fps:.1f}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            
            # Add detection counter
            if detections:
                cv2.putText(annotated_frame, f"WEAPONS DETECTED: {len(detections)}", 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.7, (0, 0, 255), 2)
                
        except Exception as e:
            print(f"✗ Detection error: {e}")
            annotated_frame = frame
            detections = []
        
        # Encode frame as JPEG
        try:
            ret, jpeg = cv2.imencode('.jpg', annotated_frame, 
                                    [cv2.IMWRITE_JPEG_QUALITY, 85])
            
            if ret:
                return jpeg.tobytes()
            else:
                print("✗ Failed to encode frame")
                return None
                
        except Exception as e:
            print(f"✗ Frame encoding error: {e}")
            return None
    
    def get_detections(self):
        """Get current detections (thread-safe)"""
        with self.lock:
            return self.current_detections.copy()
    
    def get_stats(self):
        """Get camera and detection statistics"""
        with self.lock:
            return {
                'fps': round(self.fps, 2),
                'frame_count': self.frame_count,
                'detection_count': self.detection_count,
                'last_detection': self.last_detection_time
            }
    
    def _save_detection_image(self, frame, detections):
        """Save frame when weapon is detected"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"detection_{timestamp}.jpg"
            filepath = os.path.join(Config.DETECTION_IMAGES_PATH, filename)
            cv2.imwrite(filepath, frame)
            print(f"✓ Detection image saved: {filename}")
        except Exception as e:
            print(f"✗ Failed to save detection image: {e}")
    
    def restart_camera(self):
        """Restart camera connection"""
        try:
            if self.video is not None:
                self.video.release()
            
            self.video = cv2.VideoCapture(Config.CAMERA_INDEX)
            self.video.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
            self.video.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
            
            print("✓ Camera restarted successfully")
            return True
        except Exception as e:
            print(f"✗ Camera restart failed: {e}")
            return False


def gen_frames(camera):
    """
    Generator function for video streaming
    Yields JPEG frames in multipart format for Flask streaming
    """
    frame_count = 0
    error_count = 0
    max_errors = 10  # Maximum consecutive errors before stopping
    
    while True:
        try:
            frame = camera.get_frame()
            
            if frame:
                frame_count += 1
                error_count = 0  # Reset error counter on success
                
                # Yield frame in multipart format
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
                
                # Small delay to prevent overwhelming the system
                time.sleep(0.01)  # 10ms delay (100 FPS max)
                
            else:
                error_count += 1
                print(f"⚠️ Frame generation error (count: {error_count})")
                
                if error_count >= max_errors:
                    print("✗ Too many consecutive errors. Stopping stream.")
                    break
                
                # Wait before retrying
                time.sleep(0.1)
                
        except GeneratorExit:
            print("✓ Video stream closed by client")
            break
            
        except Exception as e:
            error_count += 1
            print(f"✗ Stream error: {e}")
            
            if error_count >= max_errors:
                print("✗ Stream terminated due to errors")
                break
                
            time.sleep(0.1)
    
    print(f"✓ Stream ended. Total frames: {frame_count}")


# Utility functions for camera management
def test_camera(camera_index=0):
    """
    Test if camera is working
    Returns: True if camera works, False otherwise
    """
    try:
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        return ret and frame is not None
        
    except Exception as e:
        print(f"Camera test failed: {e}")
        return False


def list_available_cameras(max_cameras=5):
    """
    List all available cameras
    Returns: List of working camera indices
    """
    available = []
    
    for i in range(max_cameras):
        if test_camera(i):
            available.append(i)
            print(f"✓ Camera {i} is available")
        else:
            print(f"✗ Camera {i} is not available")
    
    return available


if __name__ == "__main__":
    """Test camera functionality"""
    print("="*50)
    print("Testing Camera Module")
    print("="*50)
    
    # List available cameras
    print("\nSearching for cameras...")
    cameras = list_available_cameras()
    
    if cameras:
        print(f"\n✓ Found {len(cameras)} camera(s): {cameras}")
        
        # Test VideoCamera class
        print("\nInitializing VideoCamera...")
        try:
            cam = VideoCamera()
            print("✓ VideoCamera initialized successfully")
            
            # Capture a few test frames
            print("\nCapturing test frames...")
            for i in range(5):
                frame = cam.get_frame()
                if frame:
                    print(f"✓ Frame {i+1} captured ({len(frame)} bytes)")
                else:
                    print(f"✗ Frame {i+1} failed")
                time.sleep(0.1)
            
            # Show stats
            stats = cam.get_stats()
            print(f"\nCamera Stats:")
            print(f"  FPS: {stats['fps']}")
            print(f"  Frames: {stats['frame_count']}")
            print(f"  Detections: {stats['detection_count']}")
            
            del cam
            print("\n✓ Camera released successfully")
            
        except Exception as e:
            print(f"\n✗ VideoCamera test failed: {e}")
    else:
        print("\n✗ No cameras found!")
    
    print("\n" + "="*50)