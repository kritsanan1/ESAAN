"""
Annotation validator for Isan Traditional Music Dataset

This module validates annotations for consistency, completeness, and format compliance.
"""

import os
import json
import numpy as np
from typing import Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnnotationValidator:
    """
    Validates annotations for consistency, completeness, and format compliance.
    """
    
    def __init__(self,
                 annotations_dir: str,
                 validation_rules: List[str] = None):
        """
        Initialize the AnnotationValidator.
        
        Args:
            annotations_dir: Directory containing annotation files
            validation_rules: List of validation rules to apply
        """
        self.annotations_dir = annotations_dir
        self.validation_rules = validation_rules or ['completeness', 'consistency', 'format']
    
    def validate_batch(self) -> List[Dict[str, Any]]:
        """
        Validate all annotation files in the directory.
        
        Returns:
            List of validation results
        """
        results = []
        
        for root, dirs, files in os.walk(self.annotations_dir):
            for file in files:
                if file.endswith('_annotations.json'):
                    file_path = os.path.join(root, file)
                    
                    try:
                        # Load annotation
                        with open(file_path, 'r', encoding='utf-8') as f:
                            annotation = json.load(f)
                        
                        # Validate annotation
                        validation_result = self._validate_annotation(annotation, file)
                        
                        results.append(validation_result)
                        logger.info(f"Validated: {file} - {'PASS' if validation_result['valid'] else 'FAIL'}")
                        
                    except Exception as e:
                        logger.error(f"Error validating {file}: {e}")
                        results.append({
                            'filename': file,
                            'valid': False,
                            'errors': [str(e)]
                        })
        
        return results
    
    def _validate_annotation(self, annotation: Dict[str, Any], filename: str) -> Dict[str, Any]:
        """
        Validate a single annotation.
        """
        result = {
            'filename': filename,
            'valid': True,
            'warnings': [],
            'errors': [],
            'validation_details': {}
        }
        
        # Apply validation rules
        for rule in self.validation_rules:
            if rule == 'completeness':
                self._check_completeness(annotation, result)
            elif rule == 'consistency':
                self._check_consistency(annotation, result)
            elif rule == 'format':
                self._check_format(annotation, result)
            elif rule == 'coverage':
                self._check_coverage(annotation, result)
        
        # Overall validation
        result['valid'] = len(result['errors']) == 0
        
        return result
    
    def _check_completeness(self, annotation: Dict[str, Any], result: Dict[str, Any]):
        """
        Check if all required fields are present.
        """
        required_fields = [
            'file_info', 'instrument_type', 'genre', 'instrument', 'mood', 'quality'
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in annotation:
                missing_fields.append(field)
        
        if missing_fields:
            result['errors'].append(f"Missing required fields: {missing_fields}")
        
        # Check file_info completeness
        if 'file_info' in annotation:
            file_info = annotation['file_info']
            required_file_fields = ['filename', 'duration', 'sample_rate']
            
            missing_file_fields = []
            for field in required_file_fields:
                if field not in file_info:
                    missing_file_fields.append(field)
            
            if missing_file_fields:
                result['warnings'].append(f"Missing file info fields: {missing_file_fields}")
        
        result['validation_details']['completeness'] = {
            'missing_fields': missing_fields,
            'total_required': len(required_fields),
            'missing_count': len(missing_fields)
        }
    
    def _check_consistency(self, annotation: Dict[str, Any], result: Dict[str, Any]):
        """
        Check for consistency across annotation fields.
        """
        # Check instrument type consistency
        instrument_type = annotation.get('instrument_type', 'unknown')
        instrument_info = annotation.get('instrument', {})
        
        if instrument_info and instrument_info.get('primary_instrument') != instrument_type:
            result['warnings'].append("Instrument type mismatch between top-level and detailed info")
        
        # Check genre consistency
        genre_info = annotation.get('genre', {})
        if genre_info and genre_info.get('primary_genre') != 'traditional_thai':
            result['warnings'].append("Genre classification may be incorrect for traditional Thai music")
        
        # Check duration consistency
        file_info = annotation.get('file_info', {})
        if 'duration' in file_info:
            duration = file_info['duration']
            if duration <= 0:
                result['errors'].append("Invalid duration value")
            elif duration < 1.0:
                result['warnings'].append("Very short duration may indicate incomplete recording")
            elif duration > 300.0:  # 5 minutes
                result['warnings'].append("Very long duration may indicate multiple tracks")
        
        result['validation_details']['consistency'] = {
            'instrument_consistency': instrument_info.get('primary_instrument') == instrument_type,
            'genre_consistency': genre_info.get('primary_genre') == 'traditional_thai',
            'duration_valid': 0 < file_info.get('duration', 0) <= 300.0
        }
    
    def _check_format(self, annotation: Dict[str, Any], result: Dict[str, Any]):
        """
        Check format compliance and data types.
        """
        # Check data types
        type_checks = {
            'instrument_type': str,
            'genre': dict,
            'instrument': dict,
            'mood': dict,
            'quality': dict,
            'technical': dict
        }
        
        format_errors = []
        for field, expected_type in type_checks.items():
            if field in annotation:
                if not isinstance(annotation[field], expected_type):
                    format_errors.append(f"{field} should be {expected_type.__name__}")
        
        if format_errors:
            result['errors'].extend(format_errors)
        
        # Check numeric ranges
        if 'file_info' in annotation and 'duration' in annotation['file_info']:
            duration = annotation['file_info']['duration']
            if not isinstance(duration, (int, float)) or duration <= 0:
                result['errors'].append("Duration must be positive numeric value")
        
        result['validation_details']['format'] = {
            'type_errors': format_errors,
            'total_format_errors': len(format_errors)
        }
    
    def _check_coverage(self, annotation: Dict[str, Any], result: Dict[str, Any]):
        """
        Check annotation coverage and completeness.
        """
        coverage_scores = {}
        
        # Genre coverage
        if 'genre' in annotation:
            genre_info = annotation['genre']
            genre_fields = ['primary_genre', 'subgenre', 'style', 'tempo_category']
            genre_coverage = sum(1 for field in genre_fields if field in genre_info) / len(genre_fields)
            coverage_scores['genre'] = genre_coverage
        
        # Instrument coverage
        if 'instrument' in annotation:
            instrument_info = annotation['instrument']
            instrument_fields = ['primary_instrument', 'instrument_name', 'description', 'origin']
            instrument_coverage = sum(1 for field in instrument_fields if field in instrument_info) / len(instrument_fields)
            coverage_scores['instrument'] = instrument_coverage
        
        # Mood coverage
        if 'mood' in annotation:
            mood_info = annotation['mood']
            mood_fields = ['primary_mood', 'emotional_quality', 'energy_level', 'mood_category']
            mood_coverage = sum(1 for field in mood_fields if field in mood_info) / len(mood_fields)
            coverage_scores['mood'] = mood_coverage
        
        # Quality coverage
        if 'quality' in annotation:
            quality_info = annotation['quality']
            quality_fields = ['recording_quality', 'preservation_status', 'authenticity_level']
            quality_coverage = sum(1 for field in quality_fields if field in quality_info) / len(quality_fields)
            coverage_scores['quality'] = quality_coverage
        
        # Overall coverage
        overall_coverage = np.mean(list(coverage_scores.values())) if coverage_scores else 0.0
        
        if overall_coverage < 0.7:
            result['warnings'].append(f"Low annotation coverage: {overall_coverage:.1%}")
        
        result['validation_details']['coverage'] = {
            'category_coverage': coverage_scores,
            'overall_coverage': overall_coverage,
            'coverage_threshold': 0.7
        }


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate annotations')
    parser.add_argument('annotations_dir', help='Directory containing annotation files')
    parser.add_argument('--rules', nargs='+',
                        default=['completeness', 'consistency', 'format'],
                        help='Validation rules to apply')
    
    args = parser.parse_args()
    
    # Create validator
    validator = AnnotationValidator(
        annotations_dir=args.annotations_dir,
        validation_rules=args.rules
    )
    
    # Validate annotations
    results = validator.validate_batch()
    
    # Print summary
    total_files = len(results)
    valid_files = sum(1 for r in results if r['valid'])
    
    print(f"Validation completed:")
    print(f"Total files: {total_files}")
    print(f"Valid files: {valid_files}")
    print(f"Invalid files: {total_files - valid_files}")
    print(f"Success rate: {valid_files/total_files*100:.1f}%")


if __name__ == '__main__':
    main()