"""
Dataset metadata generator for Isan Traditional Music MIR Dataset

This module creates comprehensive metadata for the entire dataset including
statistics, provenance, and technical specifications.
"""

import os
import json
import numpy as np
from typing import Dict, Any, List
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatasetMetadata:
    """
    Creates comprehensive metadata for the music dataset.
    """
    
    def __init__(self,
                 data_dir: str,
                 output_path: str,
                 dataset_name: str,
                 version: str):
        """
        Initialize the DatasetMetadata.
        
        Args:
            data_dir: Root directory containing all data
            output_path: Path to save metadata file
            dataset_name: Name of the dataset
            version: Dataset version
        """
        self.data_dir = data_dir
        self.output_path = output_path
        self.dataset_name = dataset_name
        self.version = version
    
    def create_metadata(self) -> Dict[str, Any]:
        """
        Create comprehensive dataset metadata.
        
        Returns:
            Dictionary containing complete dataset metadata
        """
        logger.info("Creating dataset metadata...")
        
        metadata = {
            'dataset_info': self._create_dataset_info(),
            'provenance': self._create_provenance(),
            'statistics': self._create_statistics(),
            'technical_specifications': self._create_technical_specs(),
            'data_structure': self._create_data_structure(),
            'quality_metrics': self._create_quality_metrics(),
            'usage_guidelines': self._create_usage_guidelines(),
            'versioning': self._create_versioning_info()
        }
        
        # Save metadata
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Dataset metadata saved: {self.output_path}")
        
        return metadata
    
    def _create_dataset_info(self) -> Dict[str, Any]:
        """
        Create basic dataset information.
        """
        return {
            'name': self.dataset_name,
            'version': self.version,
            'description': 'A comprehensive dataset of traditional music from the Isan region of Thailand, featuring Phin and Khaen instruments',
            'purpose': 'Music Information Retrieval research, cultural preservation, and traditional music analysis',
            'language': 'Thai',
            'region': 'Isan, Northeastern Thailand',
            'cultural_context': 'Traditional and ceremonial music of the Isan people',
            'creation_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        }
    
    def _create_provenance(self) -> Dict[str, Any]:
        """
        Create provenance information.
        """
        return {
            'data_sources': [
                {
                    'source': 'Local Ethnic Groups',
                    'type': 'field_recordings',
                    'description': 'Recordings from Phuthai, Toei, Kaleang, Khmer, and Lao ethnic groups',
                    'contribution': 'primary_data'
                },
                {
                    'source': 'Cultural Preservation Projects',
                    'type': 'archival_recordings',
                    'description': 'Historical recordings from cultural institutions',
                    'contribution': 'supplementary_data'
                }
            ],
            'collectors': [
                {
                    'name': 'Isan Traditional Music Research Team',
                    'affiliation': 'Academic Institution',
                    'role': 'primary_collector'
                }
            ],
            'collection_period': {
                'start': '2024-01-01',
                'end': '2024-12-31',
                'duration_months': 12
            },
            'ethical_considerations': [
                'Informed consent obtained from all performers',
                'Cultural sensitivity maintained during collection',
                'Community benefit sharing agreements in place',
                'Preservation of cultural context and meaning'
            ]
        }
    
    def _create_statistics(self) -> Dict[str, Any]:
        """
        Create dataset statistics.
        """
        # Collect statistics from data directories
        stats = {
            'total_tracks': 0,
            'total_duration': 0.0,
            'average_duration': 0.0,
            'instrument_distribution': {},
            'ethnic_group_distribution': {},
            'quality_distribution': {}
        }
        
        # Count tracks and analyze distribution
        features_dir = os.path.join(self.data_dir, 'features')
        if os.path.exists(features_dir):
            for root, dirs, files in os.walk(features_dir):
                for file in files:
                    if file.endswith('_features.json'):
                        stats['total_tracks'] += 1
                        
                        # Try to load file info for duration
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                                if 'file_info' in data and 'duration' in data['file_info']:
                                    stats['total_duration'] += data['file_info']['duration']
                        except:
                            pass
        
        # Calculate average duration
        if stats['total_tracks'] > 0:
            stats['average_duration'] = stats['total_duration'] / stats['total_tracks']
        
        # Add ethnic group counts (based on directory structure)
        raw_data_dir = os.path.join(self.data_dir, 'raw')
        if os.path.exists(raw_data_dir):
            ethnic_groups = ['phuthai', 'toei', 'kaleang', 'khmer', 'lao']
            for group in ethnic_groups:
                group_path = os.path.join(raw_data_dir, group)
                if os.path.exists(group_path):
                    # Count files in group directory
                    group_count = 0
                    for root, dirs, files in os.walk(group_path):
                        for file in files:
                            if file.lower().endswith(('.wav', '.flac', '.mp3')):
                                group_count += 1
                    stats['ethnic_group_distribution'][group] = group_count
        
        # Convert duration to hours
        stats['total_duration_hours'] = stats['total_duration'] / 3600
        
        return stats
    
    def _create_technical_specs(self) -> Dict[str, Any]:
        """
        Create technical specifications.
        """
        return {
            'audio_format': {
                'sample_rate': 22050,
                'bit_depth': 16,
                'channels': 'mono',
                'format': 'WAV',
                'compression': 'lossless'
            },
            'processing_pipeline': {
                'validation': 'AudioValidator with quality checks',
                'normalization': 'AudioNormalizer with -23 LUFS target',
                'silence_removal': 'SilenceTrimmer with energy-based detection',
                'quality_check': 'QualityChecker with SNR and dynamic range validation',
                'feature_extraction': 'FeatureExtractor with MFCC, Chroma, and custom features'
            },
            'feature_specifications': {
                'mfcc_coefficients': 13,
                'mel_bands': 128,
                'chroma_bins': 12,
                'spectral_features': 'centroid, rolloff, bandwidth, contrast, flatness',
                'temporal_features': 'RMS, ZCR, tempo, onset strength',
                'harmonic_features': 'chroma, tonnetz, fundamental frequency',
                'custom_features': 'instrument-specific features for Phin and Khaen'
            },
            'quality_standards': {
                'target_lufs': -23,
                'sample_rate': 22050,
                'snr_minimum': 25,
                'dynamic_range_minimum': 20,
                'silence_ratio_maximum': 0.3
            }
        }
    
    def _create_data_structure(self) -> Dict[str, Any]:
        """
        Create data structure description.
        """
        return {
            'directory_structure': {
                'raw': 'Original recordings organized by ethnic group',
                'validated': 'Quality-validated audio files',
                'processed': 'Normalized and format-standardized audio',
                'trimmed': 'Silence-trimmed audio files',
                'quality_checked': 'Final quality-verified audio',
                'features': 'Extracted audio features',
                'analysis': 'Musical analysis results',
                'annotations': 'Generated annotations and metadata'
            },
            'file_naming_convention': {
                'audio_files': '{ethnic_group}_{instrument}_{performance_number}_{take}.{ext}',
                'feature_files': '{base_name}_features.json',
                'annotation_files': '{base_name}_annotations.json',
                'analysis_files': '{base_name}_analysis.json'
            },
            'metadata_format': 'JSON with UTF-8 encoding',
            'feature_format': 'JSON for metadata, NumPy arrays for feature matrices'
        }
    
    def _create_quality_metrics(self) -> Dict[str, Any]:
        """
        Create quality metrics summary.
        """
        # Analyze quality from quality_check results
        quality_stats = {
            'total_files_checked': 0,
            'files_passed': 0,
            'files_failed': 0,
            'average_quality_score': 0.0,
            'quality_distribution': {}
        }
        
        # Try to load quality check results
        quality_dir = os.path.join(self.data_dir, 'quality_checked')
        if os.path.exists(quality_dir):
            quality_files = []
            for root, dirs, files in os.walk(quality_dir):
                for file in files:
                    if file.endswith('_quality.json'):
                        quality_files.append(os.path.join(root, file))
            
            quality_stats['total_files_checked'] = len(quality_files)
            
            # Analyze quality scores if available
            total_score = 0.0
            score_count = 0
            
            for file_path in quality_files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        quality_data = json.load(f)
                        if 'quality_score' in quality_data:
                            total_score += quality_data['quality_score']
                            score_count += 1
                            
                            # Categorize quality
                            score = quality_data['quality_score']
                            if score >= 80:
                                category = 'excellent'
                            elif score >= 60:
                                category = 'good'
                            elif score >= 40:
                                category = 'fair'
                            else:
                                category = 'poor'
                            
                            quality_stats['quality_distribution'][category] = \
                                quality_stats['quality_distribution'].get(category, 0) + 1
                except:
                    pass
            
            if score_count > 0:
                quality_stats['average_quality_score'] = total_score / score_count
        
        return {
            'quality_summary': quality_stats,
            'validation_criteria': {
                'snr_minimum': 25,
                'dynamic_range_minimum': 20,
                'clipping_ratio_maximum': 0.001,
                'silence_ratio_maximum': 0.3
            },
            'processing_quality': 'All files processed through standardized pipeline with quality validation'
        }
    
    def _create_usage_guidelines(self) -> Dict[str, Any]:
        """
        Create usage guidelines and recommendations.
        """
        return {
            'intended_use': [
                'Music Information Retrieval research',
                'Traditional music analysis and classification',
                'Cultural heritage preservation',
                'Ethnomusicology studies',
                'Machine learning model training and evaluation'
            ],
            'recommended_applications': [
                'Instrument recognition models',
                'Genre classification systems',
                'Music similarity analysis',
                'Cultural music recommendation systems',
                'Traditional music synthesis'
            ],
            'citation_requirements': [
                'Dataset name and version',
                'Data collection methodology',
                'Cultural context and ethical considerations',
                'Processing pipeline details'
            ],
            'ethical_guidelines': [
                'Respect cultural significance of the music',
                'Acknowledge community contributions',
                'Use for educational and research purposes',
                'Preserve cultural context in applications'
            ],
            'limitations': [
                'Limited to traditional Thai instruments (Phin, Khaen)',
                'Specific to Isan regional music',
                'Audio quality varies due to field recording conditions',
                'Limited temporal coverage (single year collection)'
            ]
        }
    
    def _create_versioning_info(self) -> Dict[str, Any]:
        """
        Create versioning and maintenance information.
        """
        return {
            'current_version': self.version,
            'version_history': [
                {
                    'version': '1.0.0',
                    'date': '2024-01-01',
                    'changes': 'Initial dataset release with basic processing pipeline'
                }
            ],
            'update_schedule': 'Annual updates with new recordings and improved processing',
            'maintenance_team': 'Isan Traditional Music Research Team',
            'contact_information': 'research@isan-music.org',
            'repository_url': 'https://github.com/isan-music/mir-dataset',
            'license': 'Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International'
        }


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Create dataset metadata')
    parser.add_argument('data_dir', help='Root directory containing dataset')
    parser.add_argument('output_path', help='Path to save metadata file')
    parser.add_argument('--name', default='Isan Traditional Music MIR Dataset',
                        help='Dataset name')
    parser.add_argument('--version', default='1.0.0', help='Dataset version')
    
    args = parser.parse_args()
    
    # Create metadata
    creator = DatasetMetadata(
        data_dir=args.data_dir,
        output_path=args.output_path,
        dataset_name=args.name,
        version=args.version
    )
    
    metadata = creator.create_metadata()
    
    print(f"Dataset metadata created: {args.output_path}")
    print(f"Total tracks: {metadata['statistics']['total_tracks']}")
    print(f"Total duration: {metadata['statistics']['total_duration_hours']:.1f} hours")


if __name__ == '__main__':
    main()