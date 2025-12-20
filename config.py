import os

class Config:
    # Flask settings
    SECRET_KEY = 'your-secret-key'
    
    # Model settings
    MODEL_PATH = 'models/yolov8n.pt'
    CONFIDENCE_THRESHOLD = 0.5  # Lower this if not detecting
    
    # Camera settings
    CAMERA_INDEX = 0  # Try 1, 2 if 0 doesn't work
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    # Detection settings
    WEAPON_CLASSES = ['knife', 'gun', 'pistol', 'rifle', 'scissors']
    BOX_COLOR = (0, 255, 0)  # Green
    TEXT_COLOR = (0, 255, 0)
    BOX_THICKNESS = 2
    
    # Database settings (optional)
    MONGO_URI = 'mongodb://localhost:27017/'
    DATABASE_NAME = 'weapon_detection'
    
    # Logging
    LOG_DETECTIONS = True
    SAVE_DETECTION_IMAGES = True
    DETECTION_IMAGES_PATH = 'app/static/detections/'