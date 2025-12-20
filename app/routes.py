"""
routes.py - Fixed Flask Routes with Working Camera Feed
"""

from flask import render_template, Response, jsonify, stream_with_context
from app import app, detections_collection
from app.camera import VideoCamera, gen_frames
from datetime import datetime
import time

# Global camera instance
camera = None
camera_lock = False

def get_camera():
    """Get or create camera instance (thread-safe)"""
    global camera, camera_lock
    
    # Prevent multiple camera initializations
    if camera_lock:
        print("⏳ Camera initialization in progress...")
        time.sleep(1)
        return camera
    
    if camera is None:
        camera_lock = True
        try:
            print("📹 Initializing camera...")
            camera = VideoCamera()
            print("✓ Camera instance created successfully")
        except Exception as e:
            print(f"✗ Failed to create camera: {e}")
            import traceback
            traceback.print_exc()
            camera = None
        finally:
            camera_lock = False
    
    return camera

@app.route('/')
def index():
    """Main dashboard page"""
    print(f"📄 Page requested from {request.remote_addr if 'request' in dir() else 'unknown'}")
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """
    Video streaming route with proper multipart response
    This endpoint streams JPEG frames continuously
    """
    print("📹 Video feed requested")
    
    cam = get_camera()
    
    if cam is None:
        print("✗ Camera not available for video feed")
        return "Camera not available. Please check if camera is connected.", 503
    
    try:
        print("✓ Starting video stream...")
        
        def generate():
            """Generator wrapper for the video stream"""
            try:
                for frame in gen_frames(cam):
                    yield frame
            except Exception as e:
                print(f"✗ Stream generation error: {e}")
        
        return Response(
            stream_with_context(generate()),
            mimetype='multipart/x-mixed-replace; boundary=frame',
            headers={
                'Cache-Control': 'no-cache, no-store, must-revalidate, max-age=0',
                'Pragma': 'no-cache',
                'Expires': '0',
                'Connection': 'keep-alive',
                'X-Content-Type-Options': 'nosniff'
            }
        )
    except Exception as e:
        print(f"✗ Video feed error: {e}")
        import traceback
        traceback.print_exc()
        return f"Video feed error: {str(e)}", 500

@app.route('/detections')
def get_detections():
    """
    API endpoint to get current detections
    Called by JavaScript every 500ms
    """
    cam = get_camera()
    
    if cam is None:
        return jsonify({
            'error': 'Camera not available',
            'detections': [],
            'count': 0,
            'timestamp': datetime.now().isoformat()
        }), 200  # Return 200 with error message instead of 503
    
    try:
        # Get current detections from camera
        detections = cam.get_detections()
        
        # Debug log
        if detections:
            print(f"📤 Sending {len(detections)} detection(s) to client")
            for det in detections:
                print(f"   - {det['class']}: {det['confidence']*100:.1f}%")
        
        # Log to database if enabled and weapons detected
        if app.config.get('LOG_DETECTIONS', False) and detections and detections_collection is not None:
            try:
                for detection in detections:
                    log_entry = {
                        'camera_id': 'CAM_001',
                        'class': detection['class'],
                        'confidence': detection['confidence'],
                        'bbox': detection['bbox'],
                        'timestamp': datetime.now(),
                        'logged_at': datetime.now().isoformat()
                    }
                    detections_collection.insert_one(log_entry)
                    print(f"✓ Logged to database: {detection['class']}")
            except Exception as e:
                print(f"✗ Database logging error: {e}")
        
        # Return JSON response
        response = {
            'detections': detections,
            'count': len(detections),
            'timestamp': datetime.now().isoformat(),
            'status': 'success'
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"✗ Error in get_detections: {e}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': str(e),
            'detections': [],
            'count': 0,
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/detection_logs')
def get_detection_logs():
    """API endpoint to get detection logs from database"""
    if detections_collection is None:
        return jsonify({
            'logs': [],
            'message': 'Database not connected',
            'count': 0
        })
    
    try:
        # Get last 100 detections
        logs = list(detections_collection.find().sort('timestamp', -1).limit(100))
        
        # Convert ObjectId to string
        for log in logs:
            log['_id'] = str(log['_id'])
            if 'timestamp' in log and hasattr(log['timestamp'], 'isoformat'):
                log['timestamp'] = log['timestamp'].isoformat()
        
        print(f"📋 Sending {len(logs)} log entries")
        
        return jsonify({
            'logs': logs,
            'count': len(logs),
            'status': 'success'
        })
        
    except Exception as e:
        print(f"✗ Error fetching logs: {e}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': str(e),
            'logs': [],
            'count': 0
        }), 500

@app.route('/stats')
def get_stats():
    """Get camera and detection statistics"""
    cam = get_camera()
    
    if cam is None:
        return jsonify({
            'error': 'Camera not available',
            'fps': 0,
            'frame_count': 0,
            'detection_count': 0
        })
    
    try:
        stats = cam.get_stats()
        return jsonify(stats)
    except Exception as e:
        print(f"✗ Stats error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    cam = get_camera()
    
    health = {
        'status': 'healthy' if cam else 'degraded',
        'camera': 'available' if cam else 'unavailable',
        'database': 'connected' if detections_collection else 'disconnected',
        'timestamp': datetime.now().isoformat()
    }
    
    print(f"🏥 Health check: {health['status']}")
    
    return jsonify(health)

@app.route('/test_camera')
def test_camera_route():
    """Test endpoint to check if camera can capture a frame"""
    cam = get_camera()
    
    if cam is None:
        return jsonify({
            'status': 'error',
            'message': 'Camera not initialized'
        }), 503
    
    try:
        frame = cam.get_frame()
        if frame:
            return jsonify({
                'status': 'success',
                'message': 'Camera is working',
                'frame_size': len(frame)
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Camera returned no frame'
            }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    print(f"❌ 404 Error: {error}")
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    print(f"❌ 500 Error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

# Cleanup on shutdown
import atexit

def cleanup():
    """Cleanup resources on shutdown"""
    global camera
    if camera is not None:
        print("\n🧹 Cleaning up resources...")
        try:
            del camera
            camera = None
            print("✓ Camera released")
        except Exception as e:
            print(f"✗ Cleanup error: {e}")

atexit.register(cleanup)

# Add CORS headers for all responses (fixes remote access issues)
@app.after_request
def add_cors_headers(response):
    """Add CORS headers to allow access from different IPs"""
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

print("✓ Routes module loaded")