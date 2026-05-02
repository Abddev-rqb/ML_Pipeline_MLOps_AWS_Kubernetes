from __future__ import annotations

import os
import subprocess
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


# WHAT: Runs a shell command inside the Airflow container.
# WHY: Keeps DAG tasks simple and reuses our existing tested Python modules.
# WHERE: Used by all Airflow tasks below.
# HOW: subprocess runs python -m commands from /opt/airflow/project.
def run_command(command: list[str]) -> None:
    result = subprocess.run(
        command,
        cwd="/opt/airflow/project",
        env=os.environ.copy(),
        text=True,
        capture_output=True,
    )

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(command)}")


# WHAT: Sends sample real-time events to Kinesis.
# WHY: This simulates live production events.
# WHERE: Calls src.ingestion.producer.
# HOW: Runs the tested module using python -m.
def generate_events() -> None:
    run_command(["python", "-m", "src.ingestion.producer"])


# WHAT: Reads events from Kinesis and writes them to S3.
# WHY: S3 is the raw data lake for model training.
# WHERE: Calls src.ingestion.consumer.
# HOW: Runs the tested module using python -m.
def consume_events_to_s3() -> None:
    run_command(["python", "-m", "src.ingestion.consumer"])


# WHAT: Trains model using raw events from S3.
# WHY: Produces model artifact and logs metrics to MLflow.
# WHERE: Calls src.training.train.
# HOW: Runs the tested training module using python -m.
def train_model() -> None:
    run_command(["python", "-m", "src.training.train"])


with DAG(
    dag_id="mlops_realtime_training_pipeline",
    description="Kinesis to S3 to MLflow training pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["mlops", "aws", "training"],
) as dag:

    task_generate_events = PythonOperator(
        task_id="generate_events",
        python_callable=generate_events,
    )

    task_consume_events_to_s3 = PythonOperator(
        task_id="consume_events_to_s3",
        python_callable=consume_events_to_s3,
    )

    task_train_model = PythonOperator(
        task_id="train_model",
        python_callable=train_model,
    )

    task_generate_events >> task_consume_events_to_s3 >> task_train_model