"""
Processing DAG - Audio validation, normalization, and feature extraction
Handles audio quality checking, format standardization, preprocessing, and feature extraction
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup
import os
import sys

# Add scripts directory to path
sys.path.append('/home/user/webapp/scripts')

def validate_audio_batch(**context):
    """Validate audio files for quality, format, and corruption"""
    from validation.audio_validator import AudioValidator
    
    validator = AudioValidator(
        input_dir='/home/user/webapp/data/raw',
        output_dir='/home/user/webapp/data/validated',
        sample_rate=22050,
        min_duration=3.0,
        max_duration=60.0
    )
    
    # Validate audio files
    results = validator.validate_batch()
    
    # Push results to XCom for downstream tasks
    context['task_instance'].xcom_push(key='validation_results', value=results)
    
    return f"Validated {len(results)} audio files"

def normalize_audio_batch(**context):
    """Normalize audio to standard format (22.05kHz, mono, -23 LUFS)"""
    from normalization.audio_normalizer import AudioNormalizer
    
    # Get validation results from previous task
    validation_results = context['task_instance'].xcom_pull(
        task_ids='processing_stage.validate_audio', 
        key='validation_results'
    )
    
    normalizer = AudioNormalizer(
        input_dir='/home/user/webapp/data/validated',
        output_dir='/home/user/webapp/data/processed',
        target_sr=22050,
        target_lufs=-23,
        normalize_loudness=True
    )
    
    # Normalize validated files
    results = normalizer.normalize_batch(validation_results)
    
    return f"Normalized {len(results)} audio files"

def trim_silence_batch(**context):
    """Trim leading and trailing silence from audio files"""
    from processing.silence_trimmer import SilenceTrimmer
    
    trimmer = SilenceTrimmer(
        method='energy',
        top_db=20.0,
        frame_length=2048,
        hop_length=512,
        margin=0.1
    )
    
    # Process all files in processed directory
    input_dir = '/home/user/webapp/data/processed'
    output_dir = '/home/user/webapp/data/trimmed'
    
    os.makedirs(output_dir, exist_ok=True)
    
    processed_count = 0
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.wav', '.flac', '.mp3')):
                input_path = os.path.join(root, file)
                
                # Create output path preserving directory structure
                rel_path = os.path.relpath(input_path, input_dir)
                output_path = os.path.join(output_dir, rel_path)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Trim silence
                metadata_path = os.path.join(output_dir, 'metadata', f"{os.path.splitext(rel_path)[0]}_trim.json")
                trimmer.trim_silence(input_path, output_path, metadata_path)
                processed_count += 1
    
    return f"Trimmed silence from {processed_count} audio files"

def quality_check_batch(**context):
    """Final quality check on processed audio"""
    from processing.quality_checker import QualityChecker
    
    checker = QualityChecker(
        target_sr=22050,
        min_snr=25.0,
        max_clipping_ratio=0.001,
        min_dynamic_range=20.0,
        max_silence_ratio=0.3
    )
    
    # Process all files in trimmed directory
    input_dir = '/home/user/webapp/data/trimmed'
    output_dir = '/home/user/webapp/data/quality_checked'
    
    os.makedirs(output_dir, exist_ok=True)
    
    results = []
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.wav', '.flac', '.mp3')):
                input_path = os.path.join(root, file)
                
                # Create output path
                rel_path = os.path.relpath(input_path, input_dir)
                metadata_path = os.path.join(output_dir, 'quality_reports', f"{os.path.splitext(rel_path)[0]}_quality.json")
                
                # Check quality
                result = checker.check_quality(input_path, metadata_path)
                results.append(result)
    
    # Log quality metrics
    passed = sum(1 for r in results if r['overall_pass'])
    total = len(results)
    
    return f"Quality check completed: {passed}/{total} files passed"

def extract_features_batch(**context):
    """Extract audio features for MIR analysis"""
    from feature_extraction.feature_extractor import FeatureExtractor
    
    extractor = FeatureExtractor(
        sr=22050,
        n_fft=2048,
        hop_length=512,
        n_mfcc=13,
        n_mels=128,
        n_chroma=12,
        fmin=50.0,
        fmax=8000.0
    )
    
    # Process all files in quality_checked directory
    input_dir = '/home/user/webapp/data/quality_checked'
    output_dir = '/home/user/webapp/data/features'
    
    os.makedirs(output_dir, exist_ok=True)
    
    extracted_count = 0
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.wav', '.flac', '.mp3')):
                input_path = os.path.join(root, file)
                
                # Create output path
                rel_path = os.path.relpath(input_path, input_dir)
                feature_output_dir = os.path.join(output_dir, os.path.dirname(rel_path))
                
                # Extract features
                extractor.extract_features(input_path, feature_output_dir, save_individual=True)
                extracted_count += 1
    
    return f"Extracted features from {extracted_count} audio files"

def processing_tasks():
    """Define processing stage tasks"""
    
    # Audio validation task
    validate_task = PythonOperator(
        task_id='validate_audio',
        python_callable=validate_audio_batch,
        provide_context=True,
        dag=None,  # Will be set by parent DAG
    )
    
    # Audio normalization task  
    normalize_task = PythonOperator(
        task_id='normalize_audio',
        python_callable=normalize_audio_batch,
        provide_context=True,
        dag=None,
    )
    
    # Silence trimming task
    trim_task = PythonOperator(
        task_id='trim_silence',
        python_callable=trim_silence_batch,
        provide_context=True,
        dag=None,
    )
    
    # Quality check task
    quality_task = PythonOperator(
        task_id='quality_check',
        python_callable=quality_check_batch,
        provide_context=True,
        dag=None,
    )
    
    # Feature extraction task
    extract_task = PythonOperator(
        task_id='extract_features',
        python_callable=extract_features_batch,
        provide_context=True,
        dag=None,
    )
    
    # Task dependencies
    validate_task >> normalize_task >> trim_task >> quality_task >> extract_task
    
    return [validate_task, normalize_task, trim_task, quality_task, extract_task]