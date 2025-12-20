"""
detection.py - Enhanced Weapon Detection with Better Filtering
"""

import cv2
from ultralytics import YOLO
from datetime import datetime
from config import Config


class WeaponDetector:
    def __init__(self, model_path=None):
        """Initialize YOLO model and detection settings."""
        if model_path is None:
            model_path = getattr(Config, "MODEL_PATH", "yolov8n.pt")
            
        try:
            self.model = YOLO(model_path)
            print(f"✓ Loaded model from: {model_path}")
            print(f"  Model classes: {list(self.model.names.values())}")
        except Exception as e:
            print(f"✗ Error loading model: {e}")
            print("ℹ Falling back to YOLOv8n default model")
            self.model = YOLO("yolov8n.pt")

        # Load configuration with defaults
        self.confidence_threshold = getattr(Config, "CONFIDENCE_THRESHOLD", 0.5)
        self.weapon_classes = getattr(Config, "WEAPON_CLASSES", ["gun", "knife", "pistol", "rifle"])
        self.box_color = getattr(Config, "BOX_COLOR", (0, 255, 0))
        self.box_thickness = getattr(Config, "BOX_THICKNESS", 2)
        
        # COCO dataset weapon class IDs
        # knife=43, scissors=76, etc.
        self.coco_weapon_ids = [43, 76]  # knife, scissors
        
        print(f"  Confidence threshold: {self.confidence_threshold}")
        print(f"  Weapon classes to detect: {self.weapon_classes}")

    def detect_weapons(self, frame):
        """
        Runs YOLO detection on a single frame.
        Returns:
            annotated_frame, detections_list
        """
        detections = []

        if frame is None:
            print("✗ Frame is None")
            return frame, detections

        try:
            # Run YOLO inference with verbose=False to reduce console spam
            results = self.model(frame, conf=self.confidence_threshold, verbose=False)

            for r in results:
                # Check if boxes exist
                if r.boxes is None or len(r.boxes) == 0:
                    continue
                    
                for box in r.boxes:
                    # Extract coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])

                    # Confidence & class
                    conf = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.model.names.get(class_id, "unknown")

                    # Check if it's a weapon
                    is_weapon = False
                    
                    # Method 1: Check by class ID (for COCO model)
                    if class_id in self.coco_weapon_ids:
                        is_weapon = True
                    
                    # Method 2: Check by class name (more flexible for custom models)
                    if any(w in class_name.lower() for w in self.weapon_classes):
                        is_weapon = True

                    if is_weapon:
                        # Print to console for debugging
                        print(f"🚨 WEAPON DETECTED: {class_name} ({conf*100:.1f}%) at [{x1},{y1},{x2},{y2}]")

                        # Draw bounding box (GREEN)
                        cv2.rectangle(frame, (x1, y1), (x2, y2),
                                      self.box_color, self.box_thickness)

                        # Label text with percentage
                        label = f"{class_name.upper()}: {conf*100:.1f}%"
                        (tw, th), _ = cv2.getTextSize(label,
                                                      cv2.FONT_HERSHEY_SIMPLEX,
                                                      0.7, 2)

                        # Label background (GREEN)
                        cv2.rectangle(frame, (x1, y1 - th - 10),
                                      (x1 + tw + 10, y1),
                                      self.box_color, -1)

                        # Put label text (BLACK for contrast)
                        cv2.putText(frame, label, (x1 + 5, y1 - 5),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.7, (0, 0, 0), 2)
                        
                        # Add "ALERT" text below bounding box
                        cv2.putText(frame, "⚠ WEAPON ALERT!", (x1, y2 + 25),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.6, (0, 0, 255), 2)

                        # Save detection
                        detection_data = {
                            "class": class_name,
                            "confidence": float(conf),  # Ensure it's a standard float
                            "bbox": [x1, y1, x2, y2],
                            "timestamp": datetime.now().isoformat()
                        }
                        detections.append(detection_data)

            return frame, detections

        except Exception as e:
            print(f"✗ Detection error: {e}")
            import traceback
            traceback.print_exc()
            return frame, []

    def is_weapon_detected(self, detections):
        """Return True if any weapon detected."""
        return len(detections) > 0


# Test function
if __name__ == "__main__":
    print("="*60)
    print("Testing Weapon Detector")
    print("="*60)
    
    detector = WeaponDetector()
    cap = cv2.VideoCapture(0)
    
    print("\n✓ Press 'q' to quit")
    print("  Hold a knife or scissors in front of camera\n")
    
    frame_count = 0
    detection_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("✗ Failed to read frame")
            break
        
        frame_count += 1
        
        # Detect weapons
        annotated_frame, detections = detector.detect_weapons(frame)
        
        # Count detections
        if detections:
            detection_count += len(detections)
            print(f"Frame {frame_count}: {len(detections)} weapon(s) detected")
        
        # Add frame counter
        cv2.putText(annotated_frame, f"Frame: {frame_count}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show frame
        cv2.imshow('Weapon Detection Test', annotated_frame)
        
        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n✓ Test completed")
    print(f"  Total frames: {frame_count}")
    print(f"  Total detections: {detection_count}")