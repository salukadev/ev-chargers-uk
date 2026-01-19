from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from airflow.utils.dates import days_ago
import sys
import os

sys.path.append("/opt/airflow/scripts")
from ingest_batch import run_extraction

# Config
PROJECT_ID = os.getenv("GCP_PROJECT")
BUCKET_NAME = os.getenv("GCP_BUCKET_NAME", "your-ev-data-lake")
DATASET_ID = "raw_layer"
TABLE_ID = "ev_chargers"

DBT_PROJECT_DIR = "/opt/airflow/dbt_project"
DBT_EXECUTABLE = "/home/airflow/.local/bin/dbt"
DBT_GLOBAL_ARGS = f"--profiles-dir {DBT_PROJECT_DIR} --project-dir {DBT_PROJECT_DIR}"

default_args = {
    'owner': 'airflow',
    'start_date': days_ago(1),
    'retries': 1,
}

with DAG(
    'daily_bach_run',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False
) as dag:

    # Extract and upload to bucket
    extract_tfl = PythonOperator(
        task_id='extract_data_to_gcs',
        python_callable=run_extraction
    )

    # Load GCS file to BigQuery (Native Operator)
    load_to_bq = GCSToBigQueryOperator(
        task_id='load_to_bq',
        bucket=BUCKET_NAME,
        source_objects=[f"raw/tfl_chargers/{{{{ ds }}}}/chargers.json"], 
        destination_project_dataset_table=f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}",
        source_format='NEWLINE_DELIMITED_JSON',
        create_disposition='CREATE_IF_NEEDED',
        write_disposition='WRITE_TRUNCATE',
        autodetect=True, # Let BQ figure out the schema from JSON
        ignore_unknown_values=True 
    )

    # Stage tables
    dbt_stage = BashOperator(
        task_id='dbt_stage',
        bash_command=f"{DBT_EXECUTABLE} run {DBT_GLOBAL_ARGS} --select stg_chargers"
    )

    # SCD snapshots
    dbt_snapshot = BashOperator(
        task_id='dbt_snapshot',
        bash_command=f"{DBT_EXECUTABLE} snapshot {DBT_GLOBAL_ARGS}"
    )

    # Create marts
    dbt_marts = BashOperator(
        task_id='dbt_marts',
        bash_command=f"{DBT_EXECUTABLE} run {DBT_GLOBAL_ARGS} --select dim_chargers"
    )

    # Data quality test
    dbt_test = BashOperator(
        task_id='dbt_test',
        bash_command=f"{DBT_EXECUTABLE} test {DBT_GLOBAL_ARGS}"
    )

    extract_tfl >> load_to_bq >> dbt_stage >> dbt_test >> dbt_snapshot >> dbt_marts