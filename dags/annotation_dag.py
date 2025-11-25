"""
Annotation DAG - Musical analysis and metadata generation
Handles musical feature extraction, annotation, and dataset organization
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup
import os
import sys
import json
import pandas as pd
from datetime import datetime

# Add scripts directory to path
sys.path.append('/home/user/webapp/scripts')

def musical_analysis_batch(**context):
    """Perform musical analysis on extracted features"""
    from feature_extraction.musical_analyzer import MusicalAnalyzer
    
    analyzer = MusicalAnalyzer(
        features_dir='/home/user/webapp/data/features',
        output_dir='/home/user/webapp/data/analysis',
        analysis_methods=['tonal', 'rhythmic', 'timbral', 'structural']
    )
    
    # Analyze musical features
    results = analyzer.analyze_batch()
    
    # Push results to XCom
    context['task_instance'].xcom_push(key='musical_analysis', value=results)
    
    return f"Analyzed {len(results)} musical tracks"

def generate_annotations_batch(**context):
    """Generate annotations for the dataset"""
    from annotation.annotation_generator import AnnotationGenerator
    
    # Get musical analysis results
    musical_results = context['task_instance'].xcom_pull(
        task_ids='annotation_stage.musical_analysis', 
        key='musical_analysis'
    )
    
    generator = AnnotationGenerator(
        analysis_dir='/home/user/webapp/data/analysis',
        output_dir='/home/user/webapp/data/annotations',
        annotation_types=['genre', 'instrument', 'mood', 'quality']
    )
    
    # Generate annotations
    results = generator.generate_batch(musical_results)
    
    return f"Generated annotations for {len(results)} tracks"

def validate_annotations_batch(**context):
    """Validate annotations for consistency and completeness"""
    from annotation.annotation_validator import AnnotationValidator
    
    validator = AnnotationValidator(
        annotations_dir='/home/user/webapp/data/annotations',
        validation_rules=['completeness', 'consistency', 'format', 'coverage']
    )
    
    # Validate annotations
    results = validator.validate_batch()
    
    # Log validation results
    valid_count = sum(1 for r in results if r['valid'])
    total_count = len(results)
    
    return f"Annotation validation: {valid_count}/{total_count} files passed"

def create_dataset_metadata(**context):
    """Create comprehensive dataset metadata"""
    from annotation.dataset_metadata import DatasetMetadata
    
    metadata_creator = DatasetMetadata(
        data_dir='/home/user/webapp/data',
        output_path='/home/user/webapp/data/dataset_metadata.json',
        dataset_name='Isan Traditional Music MIR Dataset',
        version='1.0.0'
    )
    
    # Create metadata
    metadata = metadata_creator.create_metadata()
    
    # Log metadata summary
    total_tracks = metadata.get('statistics', {}).get('total_tracks', 0)
    total_duration = metadata.get('statistics', {}).get('total_duration', 0)
    
    return f"Created dataset metadata: {total_tracks} tracks, {total_duration:.1f} hours total"

def annotation_tasks():
    """Define annotation stage tasks"""
    
    # Musical analysis task
    analysis_task = PythonOperator(
        task_id='musical_analysis',
        python_callable=musical_analysis_batch,
        provide_context=True,
        dag=None,  # Will be set by parent DAG
    )
    
    # Generate annotations task
    annotation_task = PythonOperator(
        task_id='generate_annotations',
        python_callable=generate_annotations_batch,
        provide_context=True,
        dag=None,
    )
    
    # Validate annotations task
    validation_task = PythonOperator(
        task_id='validate_annotations',
        python_callable=validate_annotations_batch,
        provide_context=True,
        dag=None,
    )
    
    # Create metadata task
    metadata_task = PythonOperator(
        task_id='create_dataset_metadata',
        python_callable=create_dataset_metadata,
        provide_context=True,
        dag=None,
    )
    
    # Task dependencies
    analysis_task >> annotation_task >> validation_task >> metadata_task
    
    return [analysis_task, annotation_task, validation_task, metadata_task]