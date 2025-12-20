from app import app

if __name__ == '__main__':
    print("="*50)
    print("🚀 AI Weapon Detection System Starting...")
    print("="*50)
    print("📹 Opening webcam...")
    print("🤖 Loading AI model...")
    print("🌐 Starting Flask server...")
    print("="*50)
    print("✓ Open browser and go to: http://localhost:5000")
    print("="*50)
    
    app.run(debug=True, threaded=True, host='0.0.0.0', port=5000)