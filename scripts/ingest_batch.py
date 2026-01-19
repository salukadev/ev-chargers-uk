import os
import json
import requests
from datetime import datetime
from google.cloud import storage

# Configuration
TFL_APP_ID = os.getenv("TFL_APP_ID")
TFL_APP_KEY = os.getenv("TFL_APP_KEY")
GCP_BUCKET_NAME = os.getenv("GCP_BUCKET_NAME")
GCP_PROJECT = os.getenv("GCP_PROJECT")

# TfL "Unified API" Endpoint for EV Chargers
URL = os.getenv("API_ENDPOINT")

def upload_to_gcs(data, destination_blob_name):
    """Uploads a string/bytes to a GCS bucket."""
    storage_client = storage.Client(project=GCP_PROJECT)
    bucket = storage_client.bucket(GCP_BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)
    
    blob.upload_from_string(data, content_type='application/json')
    print(f"File uploaded to gs://{GCP_BUCKET_NAME}/{destination_blob_name}")

def remove_dollar_type(obj):
    """
    Recursively traverses the dictionary/list and removes any key named "$type".
    Modifies the object in-place.
    """
    if isinstance(obj, dict):
        # 1. Remove the key if it exists
        obj.pop("$type", None)
        
        # 2. Recurse into all other values
        for key, value in obj.items():
            remove_dollar_type(value)
            
    elif isinstance(obj, list):
        # 3. If it's a list (like additionalProperties), recurse into every item
        for item in obj:
            remove_dollar_type(item)
    
    return obj

def run_extraction():
    print("Fetching data from TfL Unified API...")
    
    params = {}
    if TFL_APP_ID and TFL_APP_KEY:
        params = {'app_key': TFL_APP_KEY}

    response = requests.get(URL, params=params)
    response.raise_for_status()
    
    raw_data = response.json()
    print(f"Retrieved {len(raw_data)} charging locations.")

    # --- DATA CLEANING STEP ---
    # BigQuery cannot handle keys starting with '$'.
    # We must remove '$type' from every record.
    # --- RECURSIVE CLEANING ---
    # This will walk through the entire tree structure 
    # and delete "$type" from the root, additionalProperties, children, etc.
    clean_data = remove_dollar_type(raw_data)
        # --------------------------

    # Generate filename based on today's date (Partitioning Key)
    today = datetime.now().strftime("%Y-%m-%d")
    filename = f"raw/tfl_chargers/{today}/chargers.json"
    
    # Convert to Newline Delimited JSON (NDJSON) for BigQuery compatibility
    # BigQuery loves NDJSON better than a single large JSON array
    if isinstance(clean_data, list):
        ndjson = "\n".join([json.dumps(r) for r in clean_data])
    else:
        ndjson = json.dumps(clean_data)
    
    upload_to_gcs(ndjson, filename)

if __name__ == "__main__":
    run_extraction()