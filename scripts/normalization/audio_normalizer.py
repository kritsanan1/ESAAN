"""
Audio Normalizer - Normalizes audio to standard format
Converts to target sample rate, mono, and standard loudness
"""

import os
import librosa
import numpy as np
import soundfile as sf
from pathlib import Path
import pyloudnorm as pyln
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioNormalizer:
    """Normalizes audio files to MIR dataset standards"""
    
    def __init__(self, input_dir, output_dir, target_sr=22050, target_lufs=-23, 
                 normalize_loudness=True, trim_silence=True):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.target_sr = target_sr
        self.target_lufs = target_lufs
        self.normalize_loudness = normalize_loudness
        self.trim_silence = trim_silence
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def normalize_audio_file(self, input_path, output_path=None):
        """Normalize a single audio file"""
        if output_path is None:
            relative_path = input_path.relative_to(self.input_dir)
            output_path = self.output_dir / relative_path
            
        # Create output directory
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Load audio
            y, sr = librosa.load(str(input_path), sr=None, mono=False)
            
            # Convert to mono if stereo
            if y.ndim > 1:
                y = librosa.to_mono(y)
                
            # Resample if necessary
            if sr != self.target_sr:
                y = librosa.resample(y, orig_sr=sr, target_sr=self.target_sr)
                
            # Trim silence if enabled
            if self.trim_silence:
                y, _ = librosa.effects.trim(y, top_db=20)
                
            # Normalize loudness if enabled
            if self.normalize_loudness:
                y = self._normalize_loudness(y)
                
            # Ensure output is float32 and in range [-1, 1]
            y = np.clip(y, -1.0, 1.0).astype(np.float32)
            
            # Save normalized audio
            sf.write(str(output_path), y, self.target_sr)
            
            logger.info(f"Normalized: {input_path.name} -> {output_path.name}")
            
            return {
                'input_path': str(input_path),
                'output_path': str(output_path),
                'original_sr': sr,
                'target_sr': self.target_sr,
                'duration': len(y) / self.target_sr,
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Error normalizing {input_path}: {e}")
            return {
                'input_path': str(input_path),
                'status': 'error',
                'error': str(e)
            }
    
    def _normalize_loudness(self, audio):
        """Normalize audio loudness to target LUFS"""
        try:
            # Create loudness meter
            meter = pyln.Meter(self.target_sr)
            
            # Measure current loudness
            current_lufs = meter.integrated_loudness(audio)
            
            # Calculate gain needed
            gain_db = self.target_lufs - current_lufs
            gain_linear = 10**(gain_db / 20)
            
            # Apply gain
            normalized_audio = audio * gain_linear
            
            # Ensure we don't clip
            max_val = np.max(np.abs(normalized_audio))
            if max_val > 0.99:
                normalized_audio = normalized_audio * (0.99 / max_val)
                
            return normalized_audio
            
        except Exception as e:
            logger.warning(f"Loudness normalization failed: {e}, using peak normalization")
            # Fallback to peak normalization
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                return audio * (0.99 / max_val)
            return audio
    
    def normalize_batch(self, file_list=None, file_extensions=None):
        """Normalize all audio files in the input directory"""
        if file_extensions is None:
            file_extensions = ['.wav', '.mp3', '.flac', '.m4a']
            
        if file_list is None:
            # Find all audio files
            audio_files = []
            for ext in file_extensions:
                audio_files.extend(self.input_dir.rglob(f'*{ext}'))
        else:
            audio_files = [Path(f) for f in file_list if Path(f).exists()]
            
        logger.info(f"Found {len(audio_files)} audio files to normalize")
        
        results = []
        
        # Normalize each file
        for i, file_path in enumerate(audio_files):
            if i % 10 == 0 and i > 0:
                logger.info(f"Processing file {i+1}/{len(audio_files)}")
                
            result = self.normalize_audio_file(file_path)
            results.append(result)
            
        # Log summary
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = len(results) - successful
        
        logger.info(f"Normalization completed:")
        logger.info(f"  Total files: {len(results)}")
        logger.info(f"  Successful: {successful}")
        logger.info(f"  Failed: {failed}")
        
        return results

if __name__ == "__main__":
    # Example usage
    normalizer = AudioNormalizer(
        input_dir='/home/user/webapp/data/validated',
        output_dir='/home/user/webapp/data/processed',
        target_sr=22050,
        target_lufs=-23,
        normalize_loudness=True,
        trim_silence=True
    )
    
    results = normalizer.normalize_batch()
    print(f"Normalization completed. {len(results)} files processed.")