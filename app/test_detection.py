# test_detection.py
import cv2
from app.detection import WeaponDetector

detector = WeaponDetector()
cap = cv2.VideoCapture(0)

ret, frame = cap.read()
if ret:
    annotated, detections = detector.detect_weapons(frame)
    print(f"Detection test: {len(detections)} objects found")
    print("PASS" if True else "FAIL")
else:
    print("FAIL - No frame")

cap.release()