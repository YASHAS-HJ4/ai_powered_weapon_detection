from flask import Flask
from pymongo import MongoClient
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Initialize MongoDB client
try:
    mongo_client = MongoClient(app.config['MONGO_URI'])
    db = mongo_client[app.config['DATABASE_NAME']]
    detections_collection = db['detections']
    print("✓ MongoDB connected successfully")
except Exception as e:
    print(f"✗ MongoDB connection failed: {e}")
    db = None
    detections_collection = None

from app import routes