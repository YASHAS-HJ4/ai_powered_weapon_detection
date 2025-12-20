from pymongo import MongoClient

try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
    db = client["weapon_detection_db"]
    collection = db["detection_logs"]

    print("✔ Connected to MongoDB")

    # Insert sample log
    sample_log = {
        "timestamp": "2025-02-20T14:32:10",
        "weapon": "knife",
        "confidence": 0.87,
        "frame_id": 1245,
        "image_path": "logs/weapon_1245.jpg",
        "camera_id": "CAM1",
        "location": "Main Entrance"
    }

    collection.insert_one(sample_log)
    print("✔ Sample log inserted")

    # Read logs
    for log in collection.find():
        print("Log:", log)

except Exception as e:
    print("✗ Error:", e)

