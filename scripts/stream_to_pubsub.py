import os
import time
import json
import random
from datetime import datetime
from google.cloud import pubsub_v1
from google.cloud import storage
import sys


from dotenv import load_dotenv


env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(env_path)


PROJECT_ID = os.getenv("GCP_PROJECT") 
BUCKET_NAME = os.getenv("GCP_BUCKET_NAME")
TOPIC_ID = "ev-charger-status"

publisher = pubsub_v1.PublisherClient()
storage_client = storage.Client()

def get_latest_charger_ids():
    print(f"Connecting to GCS Bucket: {BUCKET_NAME}...")
    
    try:
        bucket = storage_client.bucket(BUCKET_NAME)
        blobs = list(bucket.list_blobs(prefix="raw/tfl_chargers/"))
        
        # Find the correct file
        json_blobs = [b for b in blobs if b.name.endswith("chargers.json")]
        
        if not json_blobs:
            print("No chargers.json found. Using fallback IDs.")
            sys.exit(1)

        latest_blob = sorted(json_blobs, key=lambda x: x.name)[-1]
        print(f"Downloading from: {latest_blob.name}")
        
        content = latest_blob.download_as_text()
        
        # --- FIX: HANDLE NDJSON (Line-by-Line) ---
        ids = []
        for line in content.strip().split('\n'):
            if line.strip():  # Skip empty lines
                try:
                    data = json.loads(line)
                    ids.append(data['id'])
                except json.JSONDecodeError:
                    continue # Skip broken lines

        print(f"Loaded {len(ids)} Real IDs from GCS.")
        
        # Safety check: ensure we actually got IDs
        if not ids:
            print("No IDs found. Exiting")
            sys.exit(1)
            
        return ids

    except Exception as e:
        print(f"GCS Error: {e}")

def generate_stream():
    ids = get_latest_charger_ids()
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
    print(f"Streaming to Pub/Sub: {topic_path}")

    while True:
        charger_id = random.choice(ids)
        status = random.choice(["Available", "In_Use", "In_Use", "OutOfOrder"])
        
        payload = {
            "charger_id": charger_id,
            "status": status,
            "current_load_kw": round(random.uniform(7.0, 50.0), 2) if status == "In_Use" else 0.0,
            "voltage": 230,
            "event_timestamp": datetime.utcnow().isoformat()
        }

        data_str = json.dumps(payload).encode("utf-8")
        publisher.publish(topic_path, data_str)
        
        print(f"Sent: {charger_id} -> {status}")
        time.sleep(0.2)

if __name__ == "__main__":
    if not PROJECT_ID or not BUCKET_NAME:
        print("Error: Could not find GCP_PROJECT or GCP_BUCKET_NAME in your .env file.")
    else:
        generate_stream()