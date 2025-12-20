# download_weapon_model.py

from roboflow import Roboflow
import os

# NOTE:
# Go to https://roboflow.com/ > Login > Settings > API Key
# Replace YOUR_API_KEY with your actual key.
rf = Roboflow(api_key="Ggq5vxoWg4AGLQs23xm5")

project = rf.workspace("darshan-wiz79").project("knife-detection-hgvy2-z4nqf")
dataset = project.version(1).download("yolov8")


print("✓ Weapon detection model & dataset downloaded successfully!")
print(f"Files saved at: {dataset.location}")
