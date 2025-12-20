"""
diagnose_camera.py - Complete Camera and System Diagnostics
Run this to find and fix camera issues

Usage: python diagnose_camera.py
"""

import sys
import os

def print_header(title):
    """Print section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_opencv():
    """Test OpenCV installation"""
    print_header("1. Testing OpenCV Installation")
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.__version__}")
        return True
    except ImportError:
        print("✗ OpenCV not installed")
        print("  Install with: pip install opencv-python")
        return False
    except Exception as e:
        print(f"✗ OpenCV error: {e}")
        return False

def test_camera_indices():
    """Test all possible camera indices"""
    print_header("2. Scanning for Available Cameras")
    
    try:
        import cv2
    except ImportError:
        print("✗ OpenCV not available, skipping camera test")
        return []
    
    available_cameras = []
    
    print("\n  Scanning camera indices 0-4...")
    for i in range(5):
        print(f"\n  Testing camera index {i}...", end=" ")
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    h, w = frame.shape[:2]
                    print(f"✓ WORKING (Resolution: {w}x{h})")
                    available_cameras.append(i)
                else:
                    print("✗ Opens but no frames")
                cap.release()
            else:
                print("✗ Cannot open")
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\n  Summary: Found {len(available_cameras)} working camera(s)")
    if available_cameras:
        print(f"  Camera indices: {available_cameras}")
        print(f"\n  💡 Use CAMERA_INDEX = {available_cameras[0]} in config.py")
    else:
        print("  ⚠️  No cameras detected!")
        print("  Possible causes:")
        print("    - Camera not connected")
        print("    - Another app is using the camera")
        print("    - Missing camera drivers")
        print("    - Camera disabled in system settings")
    
    return available_cameras

def test_camera_properties(cam_index=0):
    """Test camera properties"""
    print_header("3. Testing Camera Properties")
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(cam_index)
        
        if not cap.isOpened():
            print(f"✗ Cannot open camera {cam_index}")
            return False
        
        # Get current properties
        width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        print(f"\n  Current Settings:")
        print(f"    Resolution: {int(width)}x{int(height)}")
        print(f"    FPS: {fps if fps > 0 else 'Unknown'}")
        
        # Try to set properties
        print(f"\n  Testing Property Changes...")
        print(f"    Setting resolution to 640x480...")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Verify changes
        new_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        new_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        new_fps = cap.get(cv2.CAP_PROP_FPS)
        
        print(f"\n  After Changes:")
        print(f"    Resolution: {int(new_width)}x{int(new_height)}")
        print(f"    FPS: {new_fps if new_fps > 0 else 'Unknown'}")
        
        if new_width == 640 and new_height == 480:
            print(f"\n  ✓ Camera accepts 640x480 resolution")
        else:
            print(f"\n  ⚠️  Camera doesn't support 640x480")
            print(f"     Using: {int(new_width)}x{int(new_height)} instead")
        
        cap.release()
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_frame_capture(cam_index=0, num_frames=10):
    """Test capturing multiple frames"""
    print_header("4. Testing Frame Capture")
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(cam_index)
        
        if not cap.isOpened():
            print(f"✗ Cannot open camera {cam_index}")
            return False
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print(f"\n  Capturing {num_frames} test frames...")
        
        success_count = 0
        fail_count = 0
        
        for i in range(num_frames):
            ret, frame = cap.read()
            if ret and frame is not None:
                success_count += 1
                h, w = frame.shape[:2]
                print(f"    Frame {i+1:2d}: ✓ Shape: {w}x{h}, Size: {frame.nbytes} bytes")
            else:
                fail_count += 1
                print(f"    Frame {i+1:2d}: ✗ Failed to capture")
        
        cap.release()
        
        print(f"\n  Results: {success_count}/{num_frames} frames captured successfully")
        
        if success_count == num_frames:
            print("  ✓ All frames captured successfully!")
            return True
        elif success_count > 0:
            print("  ⚠️  Some frames failed (might be intermittent)")
            return True
        else:
            print("  ✗ No frames captured")
            return False
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_yolo_model():
    """Test YOLO model loading"""
    print_header("5. Testing YOLO Model")
    
    try:
        from ultralytics import YOLO
        print("  ✓ Ultralytics YOLO imported successfully")
        
        # Check for model files
        model_paths = [
            'models/yolov8n.pt',
            'models/best.pt',
            'yolov8n.pt'
        ]
        
        print("\n  Searching for model files...")
        model_found = False
        
        for path in model_paths:
            if os.path.exists(path):
                print(f"    ✓ Found: {path}")
                try:
                    print(f"    Loading model...")
                    model = YOLO(path)
                    print(f"    ✓ Model loaded successfully!")
                    
                    # Show model info
                    class_names = list(model.names.values())
                    print(f"\n  Model Information:")
                    print(f"    Total classes: {len(class_names)}")
                    print(f"    Sample classes: {class_names[:10]}")
                    
                    # Check for weapon classes
                    weapon_classes = ['knife', 'scissors', 'gun', 'pistol', 'rifle']
                    found_weapons = [w for w in weapon_classes if w in class_names]
                    
                    if found_weapons:
                        print(f"\n  Weapon classes found: {found_weapons}")
                    else:
                        print(f"\n  ℹ️  No specific weapon classes in model")
                        print(f"     COCO model has: knife (ID 43), scissors (ID 76)")
                    
                    model_found = True
                    break
                    
                except Exception as e:
                    print(f"    ✗ Failed to load {path}: {e}")
            else:
                print(f"    ✗ Not found: {path}")
        
        if not model_found:
            print("\n  ⚠️  No model found, attempting download...")
            try:
                model = YOLO('yolov8n.pt')
                print("  ✓ Downloaded yolov8n.pt successfully")
                print("\n  💡 Move to models folder:")
                print("     mkdir models")
                print("     move yolov8n.pt models/")
                model_found = True
            except Exception as e:
                print(f"  ✗ Download failed: {e}")
        
        return model_found
        
    except ImportError:
        print("  ✗ ultralytics not installed")
        print("\n  Install with:")
        print("    pip install ultralytics")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_detection_on_frame(cam_index=0):
    """Test weapon detection on a live frame"""
    print_header("6. Testing Weapon Detection")
    
    try:
        import cv2
        from ultralytics import YOLO
        
        # Load model
        print("  Loading YOLO model...")
        if os.path.exists('models/yolov8n.pt'):
            model = YOLO('models/yolov8n.pt')
            print("  ✓ Loaded: models/yolov8n.pt")
        elif os.path.exists('yolov8n.pt'):
            model = YOLO('yolov8n.pt')
            print("  ✓ Loaded: yolov8n.pt")
        else:
            print("  Downloading model...")
            model = YOLO('yolov8n.pt')
            print("  ✓ Model downloaded")
        
        # Open camera
        print(f"\n  Opening camera {cam_index}...")
        cap = cv2.VideoCapture(cam_index)
        
        if not cap.isOpened():
            print("  ✗ Cannot open camera")
            return False
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Capture frame
        print("  Capturing test frame...")
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            print("  ✗ Failed to capture frame")
            return False
        
        print(f"  ✓ Frame captured: {frame.shape}")
        
        # Run detection
        print("\n  Running object detection...")
        results = model(frame, conf=0.5, verbose=False)
        
        total_detections = 0
        for r in results:
            if r.boxes is not None:
                total_detections = len(r.boxes)
        
        print(f"  ✓ Detection completed: {total_detections} object(s) detected")
        
        # List all detected objects
        if total_detections > 0:
            print("\n  Detected Objects:")
            for r in results:
                if r.boxes is not None:
                    for box in r.boxes:
                        class_id = int(box.cls[0])
                        class_name = model.names.get(class_id, 'unknown')
                        conf = float(box.conf[0])
                        print(f"    - {class_name}: {conf*100:.1f}%")
        
        # Check specifically for weapons
        weapon_classes = ['knife', 'scissors', 'gun', 'pistol', 'rifle']
        weapon_ids = [43, 76]  # knife, scissors in COCO
        
        weapons_found = 0
        print("\n  Checking for weapons...")
        
        for r in results:
            if r.boxes is not None:
                for box in r.boxes:
                    class_id = int(box.cls[0])
                    class_name = model.names.get(class_id, 'unknown')
                    
                    if class_id in weapon_ids or any(w in class_name.lower() for w in weapon_classes):
                        conf = float(box.conf[0])
                        print(f"  🚨 WEAPON DETECTED: {class_name} ({conf*100:.1f}%)")
                        weapons_found += 1
        
        if weapons_found == 0:
            print("  ℹ️  No weapons detected in frame")
            print("     (This is normal if no weapon is visible)")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_flask_imports():
    """Test Flask and app imports"""
    print_header("7. Testing Flask Application")
    
    try:
        # Test Flask
        import flask
        print(f"  ✓ Flask version: {flask.__version__}")
        
        # Test config
        try:
            from config import Config
            print("  ✓ Config imported")
            print(f"\n  Config Settings:")
            print(f"    MODEL_PATH: {getattr(Config, 'MODEL_PATH', 'NOT SET')}")
            print(f"    CAMERA_INDEX: {getattr(Config, 'CAMERA_INDEX', 'NOT SET')}")
            print(f"    CONFIDENCE_THRESHOLD: {getattr(Config, 'CONFIDENCE_THRESHOLD', 'NOT SET')}")
        except ImportError as e:
            print(f"  ✗ Config import failed: {e}")
            return False
        
        # Test app
        try:
            from app import app
            print("\n  ✓ Flask app imported")
        except ImportError as e:
            print(f"\n  ✗ Flask app import failed: {e}")
            return False
        
        # Test modules
        try:
            from app.camera import VideoCamera
            print("  ✓ VideoCamera imported")
        except ImportError as e:
            print(f"  ✗ VideoCamera import failed: {e}")
            return False
        
        try:
            from app.detection import WeaponDetector
            print("  ✓ WeaponDetector imported")
        except ImportError as e:
            print(f"  ✗ WeaponDetector import failed: {e}")
            return False
        
        print("\n  ✓ All Flask components imported successfully")
        return True
        
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        print("\n  Install missing packages:")
        print("    pip install flask")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_structure():
    """Check if all required files exist"""
    print_header("8. Checking File Structure")
    
    required_files = [
        'config.py',
        'run.py',
        'requirements.txt',
        'app/__init__.py',
        'app/routes.py',
        'app/camera.py',
        'app/detection.py',
        'app/templates/index.html',
        'app/static/css/style.css',
        'app/static/js/main.js'
    ]
    
    required_dirs = [
        'app',
        'app/templates',
        'app/static',
        'app/static/css',
        'app/static/js',
        'models'
    ]
    
    print("\n  Checking directories...")
    missing_dirs = []
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"    ✓ {dir_path}/")
        else:
            print(f"    ✗ {dir_path}/ (MISSING)")
            missing_dirs.append(dir_path)
    
    print("\n  Checking files...")
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"    ✓ {file_path} ({size} bytes)")
        else:
            print(f"    ✗ {file_path} (MISSING)")
            missing_files.append(file_path)
    
    if missing_dirs or missing_files:
        print("\n  ⚠️  Missing files/directories detected!")
        if missing_dirs:
            print("\n  Create missing directories:")
            for d in missing_dirs:
                print(f"    mkdir {d}")
        if missing_files:
            print("\n  Missing files:")
            for f in missing_files:
                print(f"    - {f}")
        return False
    else:
        print("\n  ✓ All required files and directories present")
        return True

def generate_report(results):
    """Generate diagnostic report"""
    print_header("DIAGNOSTIC REPORT")
    
    print("\n  Test Results:")
    print("  " + "-"*56)
    
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        status_color = "" if passed else ""
        print(f"    {test_name:<35} {status}")
    
    print("  " + "-"*56)
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    
    print(f"\n  Summary: {passed_tests}/{total_tests} tests passed")
    
    # Overall status
    if passed_tests == total_tests:
        print("\n  " + "🎉"*20)
        print("  ✓ ALL TESTS PASSED! System is ready.")
        print("  " + "🎉"*20)
        print("\n  Next Steps:")
        print("    1. Run server: python run.py")
        print("    2. Open browser: http://localhost:5000")
        print("    3. Hold a knife in front of camera to test detection")
        
    else:
        print("\n  ⚠️  SOME TESTS FAILED")
        print("\n  Common Solutions:")
        
        if not results.get('OpenCV', True):
            print("\n    📦 Install OpenCV:")
            print("       pip install opencv-python")
        
        if not results.get('Camera Available', True):
            print("\n    📹 Camera Issues:")
            print("       - Close other apps using camera (Zoom, Teams, etc.)")
            print("       - Check camera is connected")
            print("       - Try different CAMERA_INDEX in config.py")
        
        if not results.get('YOLO Model', True):
            print("\n    🤖 Install YOLO:")
            print("       pip install ultralytics")
        
        if not results.get('Flask Imports', True):
            print("\n    🌐 Install Flask dependencies:")
            print("       pip install -r requirements.txt")
        
        print("\n    📝 For detailed help, review the error messages above.")

def main():
    """Run all diagnostic tests"""
    print("\n" + "🔧 "*25)
    print("     AI WEAPON DETECTION - SYSTEM DIAGNOSTICS")
    print("🔧 "*25)
    
    print("\n  This tool will check:")
    print("    1. OpenCV installation")
    print("    2. Camera availability")
    print("    3. Camera properties")
    print("    4. Frame capture")
    print("    5. YOLO model")
    print("    6. Detection functionality")
    print("    7. Flask application")
    print("    8. File structure")
    
    input("\n  Press Enter to start diagnostics...")
    
    results = {}
    
    # Run all tests
    results['OpenCV'] = test_opencv()
    
    # Test file structure
    results['File Structure'] = test_file_structure()
    
    # Camera tests
    cameras = test_camera_indices()
    results['Camera Available'] = len(cameras) > 0
    
    if cameras:
        cam_index = cameras[0]
        results['Camera Properties'] = test_camera_properties(cam_index)
        results['Frame Capture'] = test_frame_capture(cam_index, 5)
        
        # Model and detection tests
        results['YOLO Model'] = test_yolo_model()
        results['Detection'] = test_detection_on_frame(cam_index)
    else:
        print("\n  ⚠️  No cameras found. Skipping camera-dependent tests.")
        results['YOLO Model'] = test_yolo_model()
    
    # Flask tests
    results['Flask Imports'] = test_flask_imports()
    
    # Generate report
    generate_report(results)
    
    print("\n" + "="*60)
    print("  Diagnostics Complete!")
    print("="*60)
    
    # Save report to file
    try:
        with open('diagnostic_report.txt', 'w') as f:
            f.write("AI Weapon Detection - Diagnostic Report\n")
            f.write("="*60 + "\n\n")
            for test_name, passed in results.items():
                status = "PASS" if passed else "FAIL"
                f.write(f"{test_name}: {status}\n")
            f.write(f"\nTotal: {sum(results.values())}/{len(results)} passed\n")
        print("\n  📄 Report saved to: diagnostic_report.txt")
    except:
        pass
    
    print()

if __name__ == "__main__":
    main()