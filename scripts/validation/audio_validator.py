"""
Audio Validation Module for Isan Traditional Music MIR Dataset

Validates audio files for quality, format, and technical specifications.
"""

import os
import numpy as np
import librosa
import soundfile as sf
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class AudioValidator:
    """
    Validates audio files for the Isan Traditional Music MIR Dataset.
    
    Checks for:
    - Audio format compliance (sample rate, bit depth, channels)
    - Quality metrics (SNR, dynamic range, clipping)
    - Content validation (duration, silence detection)
    - File integrity (corruption detection)
    """
    
    def __init__(self, 
                 sample_rate: int = 22050,
                 bit_depth: int = 16,
                 channels: int = 1,
                 min_duration: float = 3.0,
                 max_duration: float = 60.0,
                 min_snr: float = 30.0,
                 max_silence_ratio: float = 0.3,
                 max_clipping_ratio: float = 0.01):
        """
        Initialize the audio validator.
        
        Args:
            sample_rate: Target sample rate (Hz)
            bit_depth: Target bit depth (bits)
            channels: Target number of channels
            min_duration: Minimum duration (seconds)
            max_duration: Maximum duration (seconds)
            min_snr: Minimum signal-to-noise ratio (dB)
            max_silence_ratio: Maximum silence ratio
            max_clipping_ratio: Maximum clipping ratio
        """
        self.sample_rate = sample_rate
        self.bit_depth = bit_depth
        self.channels = channels
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.min_snr = min_snr
        self.max_silence_ratio = max_silence_ratio
        self.max_clipping_ratio = max_clipping_ratio
    
    def validate_file(self, filepath: str) -> Dict:
        """
        Validate a single audio file.
        
        Args:
            filepath: Path to the audio file
            
        Returns:
            Dictionary containing validation results
        """
        results = {
            'file_path': filepath,
            'file_name': os.path.basename(filepath),
            'valid': True,
            'errors': [],
            'warnings': [],
            'metrics': {}
        }
        
        try:
            # Check if file exists
            if not os.path.exists(filepath):
                results['valid'] = False
                results['errors'].append("File does not exist")
                return results
            
            # Load audio file
            audio, sr = librosa.load(filepath, sr=None, mono=(self.channels == 1))
            
            # Basic file info
            info = sf.info(filepath)
            duration = len(audio) / sr
            
            results['metrics'] = {
                'duration': duration,
                'sample_rate': sr,
                'channels': info.channels,
                'frames': len(audio),
                'file_size': os.path.getsize(filepath)
            }
            
            # Validate format
            format_valid = self._validate_format(info, sr, results)
            if not format_valid:
                results['valid'] = False
            
            # Validate content
            content_valid = self._validate_content(audio, sr, results)
            if not content_valid:
                results['valid'] = False
            
            # Calculate quality metrics
            quality_metrics = self._calculate_quality_metrics(audio, sr)
            results['metrics'].update(quality_metrics)
            
            # Validate quality
            quality_valid = self._validate_quality(quality_metrics, results)
            if not quality_valid:
                results['valid'] = False
            
            # Overall quality score (0-1)
            results['quality_score'] = self._calculate_overall_score(results)
            
        except Exception as e:
            results['valid'] = False
            results['errors'].append(f"Processing error: {str(e)}")
            logger.error(f"Error validating {filepath}: {e}")
        
        return results
    
    def _validate_format(self, info, sr: int, results: Dict) -> bool:
        """Validate audio format specifications."""
        is_valid = True
        
        # Check sample rate
        if sr != self.sample_rate:
            results['warnings'].append(f"Sample rate mismatch: {sr} Hz (expected {self.sample_rate})")
        
        # Check channels
        if info.channels != self.channels:
            results['errors'].append(f"Channel count mismatch: {info.channels} (expected {self.channels})")
            is_valid = False
        
        # Check duration
        duration = info.frames / sr
        if duration < self.min_duration:
            results['errors'].append(f"Duration too short: {duration:.1f}s (min {self.min_duration})")
            is_valid = False
        elif duration > self.max_duration:
            results['errors'].append(f"Duration too long: {duration:.1f}s (max {self.max_duration})")
            is_valid = False
        
        return is_valid
    
    def _validate_content(self, audio: np.ndarray, sr: int, results: Dict) -> bool:
        """Validate audio content."""
        is_valid = True
        
        # Check for clipping
        clipping_ratio = np.sum(np.abs(audio) >= 0.99) / len(audio)
        if clipping_ratio > self.max_clipping_ratio:
            results['errors'].append(f"Excessive clipping: {clipping_ratio:.3f} (max {self.max_clipping_ratio})")
            is_valid = False
        
        # Check for silence
        silence_threshold = 0.01  # -40dB
        silence_samples = np.sum(np.abs(audio) < silence_threshold)
        silence_ratio = silence_samples / len(audio)
        if silence_ratio > self.max_silence_ratio:
            results['warnings'].append(f"High silence ratio: {silence_ratio:.3f} (max {self.max_silence_ratio})")
        
        # Check for DC offset
        dc_offset = np.mean(audio)
        if abs(dc_offset) > 0.01:
            results['warnings'].append(f"DC offset detected: {dc_offset:.4f}")
        
        return is_valid
    
    def _calculate_quality_metrics(self, audio: np.ndarray, sr: int) -> Dict:
        """Calculate audio quality metrics."""
        metrics = {}
        
        # Signal-to-Noise Ratio (simplified)
        try:
            # Estimate noise floor
            noise_floor = np.percentile(np.abs(audio), 10)
            signal_level = np.percentile(np.abs(audio), 90)
            
            if noise_floor > 0:
                snr = 20 * np.log10(signal_level / noise_floor)
                metrics['snr_db'] = snr
            else:
                metrics['snr_db'] = float('inf')
        except Exception as e:
            logger.warning(f"Could not calculate SNR: {e}")
            metrics['snr_db'] = 0
        
        # Dynamic Range
        try:
            dynamic_range = np.percentile(audio, 99) - np.percentile(audio, 1)
            metrics['dynamic_range'] = dynamic_range
        except Exception as e:
            logger.warning(f"Could not calculate dynamic range: {e}")
            metrics['dynamic_range'] = 0
        
        # RMS Level
        try:
            rms_level = np.sqrt(np.mean(audio**2))
            metrics['rms_level'] = rms_level
        except Exception as e:
            logger.warning(f"Could not calculate RMS level: {e}")
            metrics['rms_level'] = 0
        
        # Zero Crossing Rate
        try:
            zcr = np.mean(librosa.feature.zero_crossing_rate(audio)[0])
            metrics['zero_crossing_rate'] = zcr
        except Exception as e:
            logger.warning(f"Could not calculate ZCR: {e}")
            metrics['zero_crossing_rate'] = 0
        
        return metrics
    
    def _validate_quality(self, metrics: Dict, results: Dict) -> bool:
        """Validate quality metrics."""
        is_valid = True
        
        # Check SNR
        if 'snr_db' in metrics and metrics['snr_db'] < self.min_snr:
            results['errors'].append(f"SNR too low: {metrics['snr_db']:.1f} dB (min {self.min_snr})")
            is_valid = False
        
        # Check dynamic range
        if 'dynamic_range' in metrics and metrics['dynamic_range'] < 0.01:
            results['warnings'].append("Very low dynamic range detected")
        
        return is_valid
    
    def _calculate_overall_score(self, results: Dict) -> float:
        """Calculate overall quality score (0-1)."""
        score = 1.0
        
        # Penalize for errors
        error_penalty = len(results['errors']) * 0.2
        score -= min(error_penalty, 0.8)  # Max 80% penalty
        
        # Penalize for warnings
        warning_penalty = len(results['warnings']) * 0.05
        score -= min(warning_penalty, 0.4)  # Max 40% penalty
        
        # Boost for good metrics
        if 'snr_db' in results['metrics']:
            snr = results['metrics']['snr_db']
            if snr > 40:
                score += 0.1
            elif snr > 35:
                score += 0.05
        
        return max(0.0, min(1.0, score))
    
    def validate_directory(self, directory: str, recursive: bool = True) -> List[Dict]:
        """
        Validate all audio files in a directory.
        
        Args:
            directory: Directory path
            recursive: Whether to search recursively
            
        Returns:
            List of validation results
        """
        results = []
        
        if not os.path.exists(directory):
            logger.error(f"Directory does not exist: {directory}")
            return results
        
        # Find all audio files
        audio_extensions = ['.wav', '.flac', '.mp3', '.m4a', '.aac']
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if any(file.lower().endswith(ext) for ext in audio_extensions):
                    filepath = os.path.join(root, file)
                    
                    logger.info(f"Validating: {filepath}")
                    result = self.validate_file(filepath)
                    results.append(result)
            
            if not recursive:
                break
        
        logger.info(f"Validated {len(results)} files in {directory}")
        return results
    
    def generate_validation_report(self, results: List[Dict]) -> Dict:
        """Generate a summary report from validation results."""
        if not results:
            return {"message": "No files validated"}
        
        total_files = len(results)
        valid_files = sum(1 for r in results if r['valid'])
        invalid_files = total_files - valid_files
        
        # Collect all errors and warnings
        all_errors = []
        all_warnings = []
        quality_scores = []
        
        for result in results:
            all_errors.extend(result.get('errors', []))
            all_warnings.extend(result.get('warnings', []))
            quality_scores.append(result.get('quality_score', 0))
        
        # Most common issues
        from collections import Counter
        error_counts = Counter(all_errors)
        warning_counts = Counter(all_warnings)
        
        report = {
            'summary': {
                'total_files': total_files,
                'valid_files': valid_files,
                'invalid_files': invalid_files,
                'validity_rate': (valid_files / total_files) * 100 if total_files > 0 else 0,
                'avg_quality_score': np.mean(quality_scores) if quality_scores else 0
            },
            'most_common_errors': dict(error_counts.most_common(5)),
            'most_common_warnings': dict(warning_counts.most_common(5)),
            'validation_results': results
        }
        
        return report

def main():
    """Example usage of the AudioValidator."""
    # Initialize validator
    validator = AudioValidator()
    
    # Example: Validate a single file
    test_file = "/path/to/test/audio.wav"
    if os.path.exists(test_file):
        result = validator.validate_file(test_file)
        print(f"Validation result: {result}")
    
    # Example: Validate a directory
    test_directory = "/path/to/audio/files"
    if os.path.exists(test_directory):
        results = validator.validate_directory(test_directory)
        report = validator.generate_validation_report(results)
        print(f"Validation report: {report}")

if __name__ == "__main__":
    main()