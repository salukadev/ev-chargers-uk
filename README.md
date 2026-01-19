# EV Charger Network Data Pipeline

This project implements an end-to-end data pipeline for EV charger analytics. It includes a batch processing layer using Airflow & dbt, and a real-time streaming layer using Google Pub/Sub & BigQuery.

### High-Level Pipeline Overview
![Architecture Diagram](docs/images/overview_diagram.png)


## 📋 Prerequisites

Before running the project, ensure you have the following GCP resources set up:

1.  **BigQuery**:
    * Configure the service in the **US** region (Update `dbt/profiles.yml` if you choose a different region).
    * Create a dataset named `raw_layer`.
2.  **Google Cloud Storage (GCS)**:
    * Create a bucket for raw data storage.
3.  **IAM & Security**:
    * Create a GCP Service Account.
    * Assign the following roles:
        * `BigQuery Admin`
        * `Storage Admin`
        * `Pub/Sub Publisher`
    * Export the Service Account key and save it to: `secrets/gcp-key.json`

## 🛠 Setup & Installation

1.  **Environment Variables**:
    * Create a `.env` file from the example:
        ```bash
        cp .env.example .env
        ```
    * Update the `.env` file with your specific GCP details.

2.  **Start Infrastructure (Batch Layer)**:
    * Build and run the Docker containers:
        ```bash
        docker-compose build
        docker-compose up -d
        ```

## 🔄 Batch Processing (Airflow)

The batch layer handles end-to-end data loading and dbt transformations.

1.  **Access the UI**:
    * Navigate to [http://localhost:8080/](http://localhost:8080/)
    * **Credentials**: `admin` / `admin`
2.  **Run the DAG**:
    * The DAG is scheduled to run daily.
    * You can trigger it manually to perform immediate batch loading and dbt tests.

## ⚡️ Real-Time Streaming (Speed Layer)

The streaming setup mimics a real-time sensor network using a local Python script pushing to Google Cloud.

**Data Flow:** `Local Script` -> `Pub/Sub Topic` -> `BigQuery Subscription` -> `BigQuery Table`

### 1. GCP Configuration

* **Create Topic**: Create a topic named `ev-charger-status` in GCP Pub/Sub.
* **Create Subscription**:
    * Create a subscription for the topic.
    * Set **Delivery Type** to "Write to BigQuery".
    * **Destination Table**: `raw_layer.realtime_status`
    * **Settings**: Enable "Write Metadata".

### 2. Start the Stream

Run the following commands in your local terminal:

```bash
# 1. Authenticate with your service account key
gcloud auth activate-service-account --key-file=./secrets/gcp-key.json

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the Producer Script
python3 scripts/stream_to_pubsub.py
```

## 📊 Visualization

View the interactive dashboard here:
[EV Chargers Looker Report](https://lookerstudio.google.com/reporting/711f7f7f-9d3e-4e49-95a4-0e34fee9b199)

&nbsp;

## 📸 Screenshots

### Airflow Pipeline
![Airflow DAG View](docs/images/Airflow_DAG.jpg)

