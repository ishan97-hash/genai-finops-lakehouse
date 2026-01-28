from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from datetime import datetime

PROJECT_ROOT = "/opt/airflow/project"

def log_stage(stage):
    print(f"===== RUNNING STAGE: {stage} =====")

with DAG(
    dag_id="genai_finops_lakehouse_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["finops", "genai", "lakehouse"],
) as dag:

    bronze = BashOperator(
        task_id="bronze_ingestion",
        bash_command=f"python {PROJECT_ROOT}/src/bronze/ingest_raw.py",
    )

    silver_quality = BashOperator(
        task_id="silver_quality_checks",
        bash_command=f"python {PROJECT_ROOT}/src/data_quality/check_silver.py",
    )

    anomaly_detection = BashOperator(
        task_id="cost_anomaly_detection",
        bash_command=f"python {PROJECT_ROOT}/src/anomaly_detection/detect_anomalies.py",
    )

    llm_classification = BashOperator(
        task_id="llm_risk_classification",
        bash_command=f"python {PROJECT_ROOT}/src/llm_classification/classify_high_risk.py",
    )

    bronze >> silver_quality >> anomaly_detection >> llm_classification
