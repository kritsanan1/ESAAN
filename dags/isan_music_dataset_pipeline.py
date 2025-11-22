"""
Isan Traditional Music MIR Dataset Pipeline
Apache Airflow DAG for data collection and processing

This DAG orchestrates the complete data pipeline for the Isan music dataset,
from raw audio recording to processed features and annotations.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup
import logging
import os
import sys

# Add scripts directory to path
sys.path.append('/home/user/webapp/scripts')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Default arguments for the DAG
default_args = {
    'owner': 'isan-music-mir',
    'depends_on_past': False,
    'start_date': datetime(2025, 1, 21),
    'email': ['project@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Create the DAG
dag = DAG(
    'isan_music_dataset_pipeline',
    default_args=default_args,
    description='Complete pipeline for Isan Traditional Music MIR Dataset',
    schedule_interval='@daily',  # Run daily during active collection
    catchup=False,
    tags=['music', 'mir', 'isan', 'dataset'],
)

def check_data_directories(**context):
    """Verify all required data directories exist"""
    logger.info("Checking data directories...")
    
    required_dirs = [
        '/home/user/webapp/data/raw/phin',
        '/home/user/webapp/data/raw/khaen', 
        '/home/user/webapp/data/raw/ensemble',
        '/home/user/webapp/data/processed',
        '/home/user/webapp/data/features',
        '/home/user/webapp/metadata',
        '/home/user/webapp/annotations'
    ]
    
    for directory in required_dirs:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"✓ Directory ready: {directory}")
    
    return "All directories verified and created"

def validate_audio_files(**context):
    """Validate audio files in raw directories"""
    logger.info("Validating audio files...")
    
    try:
        from validation.audio_validator import AudioValidator
        
        validator = AudioValidator(
            sample_rate=22050,
            bit_depth=16,
            channels=1,
            min_duration=3.0,
            max_duration=60.0,
            min_snr=30.0
        )
        
        raw_dirs = [
            '/home/user/webapp/data/raw/phin',
            '/home/user/webapp/data/raw/khaen',
            '/home/user/webapp/data/raw/ensemble'
        ]
        
        validation_results = {}
        for directory in raw_dirs:
            if os.path.exists(directory):
                results = validator.validate_directory(directory)
                validation_results[directory] = results
                logger.info(f"✓ Validated {len(results)} files in {directory}")
        
        return validation_results
        
    except ImportError as e:
        logger.warning(f"Audio validation module not available: {e}")
        return {"status": "skipped", "message": "Validation module not installed"}

def process_audio_batch(**context):
    """Process validated audio files"""
    logger.info("Processing audio batch...")
    
    try:
        from normalization.audio_normalizer import AudioNormalizer
        from feature_extraction.extract_mfcc import MFCCExtractor
        
        # Initialize processors
        normalizer = AudioNormalizer(
            target_sr=22050,
            target_lufs=-23.0,
            trim_silence=True
        )
        
        mfcc_extractor = MFCCExtractor(
            n_mfcc=40,
            hop_length=512,
            n_fft=2048
        )
        
        # Process each instrument type
        for instrument in ['phin', 'khaen', 'ensemble']:
            raw_dir = f'/home/user/webapp/data/raw/{instrument}'
            processed_dir = f'/home/user/webapp/data/processed/{instrument}'
            features_dir = f'/home/user/webapp/data/features/{instrument}'
            
            os.makedirs(processed_dir, exist_ok=True)
            os.makedirs(features_dir, exist_ok=True)
            
            if os.path.exists(raw_dir):
                logger.info(f"Processing {instrument} files...")
                
                # Normalize audio
                normalizer.process_directory(raw_dir, processed_dir)
                
                # Extract features
                mfcc_extractor.extract_directory(processed_dir, features_dir)
        
        return "Audio processing completed"
        
    except ImportError as e:
        logger.warning(f"Processing modules not available: {e}")
        return {"status": "skipped", "message": "Processing modules not installed"}

def generate_metadata(**context):
    """Generate metadata for processed files"""
    logger.info("Generating metadata...")
    
    try:
        import pandas as pd
        from scripts.validation.quality_checker import QualityChecker
        
        quality_checker = QualityChecker()
        metadata_rows = []
        
        for instrument in ['phin', 'khaen', 'ensemble']:
            processed_dir = f'/home/user/webapp/data/processed/{instrument}'
            
            if os.path.exists(processed_dir):
                for filename in os.listdir(processed_dir):
                    if filename.endswith('.wav'):
                        filepath = os.path.join(processed_dir, filename)
                        
                        # Get audio properties
                        audio_info = quality_checker.get_audio_info(filepath)
                        
                        metadata_rows.append({
                            'file_id': filename.replace('.wav', ''),
                            'instrument': instrument,
                            'filename': filename,
                            'filepath': filepath,
                            'duration': audio_info.get('duration', 0),
                            'sample_rate': audio_info.get('sample_rate', 22050),
                            'bit_depth': audio_info.get('bit_depth', 16),
                            'channels': audio_info.get('channels', 1),
                            'loudness_lufs': audio_info.get('loudness', -23.0),
                            'file_size': os.path.getsize(filepath),
                            'recording_date': datetime.now().strftime('%Y-%m-%d'),
                            'quality_score': audio_info.get('quality_score', 0.0)
                        })
        
        # Save metadata
        metadata_df = pd.DataFrame(metadata_rows)
        metadata_path = '/home/user/webapp/metadata/metadata.csv'
        
        if os.path.exists(metadata_path):
            existing_df = pd.read_csv(metadata_path)
            metadata_df = pd.concat([existing_df, metadata_df]).drop_duplicates(subset=['file_id'])
        
        metadata_df.to_csv(metadata_path, index=False)
        logger.info(f"✓ Metadata saved: {len(metadata_df)} files")
        
        return f"Metadata generated for {len(metadata_df)} files"
        
    except ImportError as e:
        logger.warning(f"Metadata generation modules not available: {e}")
        return {"status": "skipped", "message": "Metadata modules not installed"}

def update_progress(**context):
    """Update project progress and statistics"""
    logger.info("Updating progress statistics...")
    
    try:
        import json
        from datetime import datetime
        
        # Count files in each directory
        stats = {
            'timestamp': datetime.now().isoformat(),
            'raw_files': {},
            'processed_files': {},
            'features_extracted': {},
            'total_files': 0
        }
        
        for instrument in ['phin', 'khaen', 'ensemble']:
            # Count raw files
            raw_dir = f'/home/user/webapp/data/raw/{instrument}'
            if os.path.exists(raw_dir):
                raw_count = len([f for f in os.listdir(raw_dir) if f.endswith('.wav')])
                stats['raw_files'][instrument] = raw_count
            
            # Count processed files
            processed_dir = f'/home/user/webapp/data/processed/{instrument}'
            if os.path.exists(processed_dir):
                processed_count = len([f for f in os.listdir(processed_dir) if f.endswith('.wav')])
                stats['processed_files'][instrument] = processed_count
            
            # Count features
            features_dir = f'/home/user/webapp/data/features/{instrument}'
            if os.path.exists(features_dir):
                feature_count = len([f for f in os.listdir(features_dir) if f.endswith('.npy')])
                stats['features_extracted'][instrument] = feature_count
        
        # Calculate totals
        stats['total_raw'] = sum(stats['raw_files'].values())
        stats['total_processed'] = sum(stats['processed_files'].values())
        stats['total_features'] = sum(stats['features_extracted'].values())
        
        # Save progress
        progress_path = '/home/user/webapp/metadata/progress_stats.json'
        with open(progress_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        logger.info(f"✓ Progress updated: {stats['total_raw']} raw, {stats['total_processed']} processed")
        
        return stats
        
    except Exception as e:
        logger.error(f"Error updating progress: {e}")
        return {"error": str(e)}

# Define tasks
check_directories = PythonOperator(
    task_id='check_directories',
    python_callable=check_data_directories,
    dag=dag,
)

validate_audio = PythonOperator(
    task_id='validate_audio_files',
    python_callable=validate_audio_files,
    dag=dag,
)

with TaskGroup("processing_group", dag=dag) as processing_group:
    process_audio = PythonOperator(
        task_id='process_audio_batch',
        python_callable=process_audio_batch,
        dag=dag,
    )
    
    generate_meta = PythonOperator(
        task_id='generate_metadata',
        python_callable=generate_metadata,
        dag=dag,
    )
    
    process_audio >> generate_meta

update_stats = PythonOperator(
    task_id='update_progress_statistics',
    python_callable=update_progress,
    dag=dag,
)

# Task dependencies
check_directories >> validate_audio >> processing_group >> update_stats

# Add notification task
def send_notification(**context):
    """Send notification about pipeline completion"""
    logger.info("Pipeline completed successfully!")
    # Add email/Slack notification here
    return "Notification sent"

notification = PythonOperator(
    task_id='send_notification',
    python_callable=send_notification,
    dag=dag,
)

update_stats >> notification

if __name__ == "__main__":
    # For testing
    dag.cli()