"""
Isan Music Dataset Pipeline - Main DAG
Main orchestration DAG for the Isan Traditional Music MIR Dataset
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from airflow.utils.task_group import TaskGroup

# Import sub-DAGs
from download_dag import download_tasks
from processing_dag import processing_tasks  
from annotation_dag import annotation_tasks

default_args = {
    'owner': 'isan-music-mir',
    'depends_on_past': False,
    'start_date': datetime(2025, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Main DAG
dag = DAG(
    'isan_music_dataset_pipeline',
    default_args=default_args,
    description='Main pipeline for Isan Traditional Music MIR Dataset',
    schedule_interval=None,  # Manual trigger
    catchup=False,
    tags=['isan', 'music', 'mir', 'dataset'],
)

# Pipeline stages
start = DummyOperator(
    task_id='start_pipeline',
    dag=dag,
)

# Download and ingestion stage
with TaskGroup('download_stage', dag=dag) as download_stage:
    download_tasks()

# Processing and validation stage  
with TaskGroup('processing_stage', dag=dag) as processing_stage:
    processing_tasks()

# Feature extraction is now part of processing stage
# Annotation stage
with TaskGroup('annotation_stage', dag=dag) as annotation_stage:
    annotation_tasks()

# Data splits and finalization
finalize_dataset = DummyOperator(
    task_id='finalize_dataset',
    dag=dag,
)

# Pipeline workflow
start >> download_stage >> processing_stage >> annotation_stage >> finalize_dataset