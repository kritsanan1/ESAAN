"""
Audio Validator - Validates audio files for quality and format compliance
Checks for corruption, format issues, duration, and basic quality metrics
"""

import os
import librosa
import numpy as np
import soundfile as sf
from pathlib import Path
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioValidator:
    """Validates audio files for MIR dataset compliance"""
    
    def __init__(self, input_dir, output_dir, sample_rate=22050, 
                 min_duration=3.0, max_duration=60.0, min_snr=25):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.sample_rate = sample_rate
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.min_snr = min_snr
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def validate_audio_file(self, file_path):
        """Validate a single audio file"""
        result = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'status': 'unknown',
            'issues': [],
            'duration': 0,
            'sample_rate': 0,
            'channels': 0,
            'snr': 0,
            'corrupted': False
        }
        
        try:
            # Load audio file
            y, sr = librosa.load(file_path, sr=None, mono=False)
            
            # Basic file info
            result['duration'] = len(y) / sr if len(y) > 0 else 0
            result['sample_rate'] = sr
            result['channels'] = 1 if y.ndim == 1 else y.shape[0]
            
            # Check for corruption
            if np.any(np.isnan(y)) or np.any(np.isinf(y)):
                result['issues'].append('Audio contains NaN or Inf values')
                result['corrupted'] = True
                
            # Check duration
            if result['duration'] < self.min_duration:
                result['issues'].append(f'Duration too short: {result["duration"]:.2f}s < {self.min_duration}s')
            elif result['duration'] > self.max_duration:
                result['issues'].append(f'Duration too long: {result["duration"]:.2f}s > {self.max_duration}s')
                
            # Check sample rate (allow some tolerance)
            if abs(sr - self.sample_rate) > 1000:  # More than 1kHz difference
                result['issues'].append(f'Sample rate mismatch: {sr}Hz != {self.sample_rate}Hz')
                
            # Calculate SNR (Signal-to-Noise Ratio)
            if len(y) > 0:
                signal_power = np.mean(y**2)
                if signal_power > 0:
                    # Estimate noise as the quietest 10% of the signal
                    sorted_power = np.sort(y**2)
                    noise_power = np.mean(sorted_power[:int(len(sorted_power)*0.1)])
                    if noise_power > 0:
                        snr = 10 * np.log10(signal_power / noise_power)
                        result['snr'] = snr
                        if snr < self.min_snr:
                            result['issues'].append(f'SNR too low: {snr:.1f}dB < {self.min_snr}dB')
            
            # Determine status
            if result['corrupted']:
                result['status'] = 'corrupted'
            elif len(result['issues']) == 0:
                result['status'] = 'valid'
            else:
                result['status'] = 'issues_found'
                
        except Exception as e:
            result['status'] = 'error'
            result['issues'].append(f'Error loading file: {str(e)}')
            logger.error(f"Error validating {file_path}: {e}")
            
        return result
    
    def validate_batch(self, file_extensions=None):
        """Validate all audio files in the input directory"""
        if file_extensions is None:
            file_extensions = ['.wav', '.mp3', '.flac', '.m4a', '.ogg']
            
        results = []
        valid_files = []
        
        # Find all audio files
        audio_files = []
        for ext in file_extensions:
            audio_files.extend(self.input_dir.rglob(f'*{ext}'))
            
        logger.info(f"Found {len(audio_files)} audio files to validate")
        
        # Validate each file
        for i, file_path in enumerate(audio_files):
            if i % 10 == 0:
                logger.info(f"Processing file {i+1}/{len(audio_files)}")
                
            result = self.validate_audio_file(file_path)
            results.append(result)
            
            # Copy valid files to output directory
            if result['status'] == 'valid':
                relative_path = file_path.relative_to(self.input_dir)
                output_path = self.output_dir / relative_path
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                try:
                    # Copy the file
                    import shutil
                    shutil.copy2(file_path, output_path)
                    valid_files.append(str(output_path))
                except Exception as e:
                    logger.error(f"Error copying {file_path} to {output_path}: {e}")
                    
        # Save validation results
        results_file = self.output_dir / 'validation_results.json'
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
            
        # Log summary
        valid_count = sum(1 for r in results if r['status'] == 'valid')
        corrupted_count = sum(1 for r in results if r['status'] == 'corrupted')
        issues_count = sum(1 for r in results if r['status'] == 'issues_found')
        
        logger.info(f"Validation completed:")
        logger.info(f"  Total files: {len(results)}")
        logger.info(f"  Valid: {valid_count}")
        logger.info(f"  Corrupted: {corrupted_count}")
        logger.info(f"  Issues found: {issues_count}")
        logger.info(f"  Results saved to: {results_file}")
        
        return results

if __name__ == "__main__":
    # Example usage
    validator = AudioValidator(
        input_dir='/home/user/webapp/data/raw',
        output_dir='/home/user/webapp/data/validated',
        sample_rate=22050,
        min_duration=3.0,
        max_duration=60.0
    )
    
    results = validator.validate_batch()
    print(f"Validation completed. Results saved to validation_results.json")