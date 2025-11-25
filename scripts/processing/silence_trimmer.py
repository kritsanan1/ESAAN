"""
Silence trimming utility for Isan Traditional Music MIR Dataset

This module provides functionality to trim leading and trailing silence from audio files
while preserving the musical content for MIR analysis.
"""

import os
import json
import librosa
import soundfile as sf
import numpy as np
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SilenceTrimmer:
    """
    A class for trimming silence from audio files using various methods.
    
    This class implements multiple silence detection algorithms to find the optimal
    trim points while preserving musical content.
    """
    
    def __init__(self, 
                 method: str = 'energy',
                 top_db: float = 20.0,
                 frame_length: int = 2048,
                 hop_length: int = 512,
                 margin: float = 0.1):
        """
        Initialize the SilenceTrimmer.
        
        Args:
            method: Silence detection method ('energy', 'rms', 'spectral')
            top_db: Threshold in decibels below reference for energy-based detection
            frame_length: Length of frames for analysis
            hop_length: Hop length for analysis
            margin: Additional margin to keep before/after detected boundaries
        """
        self.method = method
        self.top_db = top_db
        self.frame_length = frame_length
        self.hop_length = hop_length
        self.margin = margin
    
    def trim_silence(self, 
                    audio_path: str, 
                    output_path: str,
                    metadata_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Trim silence from an audio file and save the result.
        
        Args:
            audio_path: Path to input audio file
            output_path: Path to save trimmed audio
            metadata_path: Optional path to save trim metadata
            
        Returns:
            Dictionary containing trim results and metadata
        """
        try:
            # Load audio file
            logger.info(f"Loading audio: {audio_path}")
            y, sr = librosa.load(audio_path, sr=None)
            
            # Get original duration
            original_duration = len(y) / sr
            
            # Find non-silent regions
            trim_start, trim_end = self._find_trimming_points(y, sr)
            
            # Apply trimming
            if trim_start < trim_end:
                y_trimmed = y[trim_start:trim_end]
            else:
                logger.warning(f"No suitable trim points found for {audio_path}")
                y_trimmed = y
                trim_start = 0
                trim_end = len(y)
            
            # Get trimmed duration
            trimmed_duration = len(y_trimmed) / sr
            
            # Save trimmed audio
            logger.info(f"Saving trimmed audio: {output_path}")
            sf.write(output_path, y_trimmed, sr)
            
            # Create metadata
            metadata = {
                'original_file': os.path.basename(audio_path),
                'output_file': os.path.basename(output_path),
                'sample_rate': sr,
                'original_duration': original_duration,
                'trimmed_duration': trimmed_duration,
                'duration_difference': original_duration - trimmed_duration,
                'trim_start_sample': int(trim_start),
                'trim_end_sample': int(trim_end),
                'trim_start_time': float(trim_start / sr),
                'trim_end_time': float(trim_end / sr),
                'method': self.method,
                'top_db': self.top_db,
                'silence_removed': original_duration - trimmed_duration > 0.01,
                'trim_ratio': (original_duration - trimmed_duration) / original_duration
            }
            
            # Save metadata if path provided
            if metadata_path:
                os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
                logger.info(f"Saved trim metadata: {metadata_path}")
            
            logger.info(f"Successfully trimmed {audio_path}: "
                       f"{original_duration:.2f}s → {trimmed_duration:.2f}s "
                       f"(removed {metadata['duration_difference']:.2f}s)")
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error trimming {audio_path}: {str(e)}")
            raise
    
    def _find_trimming_points(self, y: np.ndarray, sr: int) -> tuple:
        """
        Find the start and end points for trimming based on silence detection.
        
        Args:
            y: Audio signal
            sr: Sample rate
            
        Returns:
            Tuple of (start_sample, end_sample)
        """
        if self.method == 'energy':
            return self._find_trimming_points_energy(y, sr)
        elif self.method == 'rms':
            return self._find_trimming_points_rms(y, sr)
        elif self.method == 'spectral':
            return self._find_trimming_points_spectral(y, sr)
        else:
            raise ValueError(f"Unknown method: {self.method}")
    
    def _find_trimming_points_energy(self, y: np.ndarray, sr: int) -> tuple:
        """
        Find trimming points using energy-based silence detection.
        
        Args:
            y: Audio signal
            sr: Sample rate
            
        Returns:
            Tuple of (start_sample, end_sample)
        """
        # Use librosa's effects.trim for energy-based trimming
        y_trimmed, index = librosa.effects.trim(y, top_db=self.top_db,
                                                    frame_length=self.frame_length,
                                                    hop_length=self.hop_length)
        
        # Get the trim indices
        start_sample = index[0]
        end_sample = index[1]
        
        # Apply margin
        margin_samples = int(self.margin * sr)
        start_sample = max(0, start_sample - margin_samples)
        end_sample = min(len(y), end_sample + margin_samples)
        
        return start_sample, end_sample
    
    def _find_trimming_points_rms(self, y: np.ndarray, sr: int) -> tuple:
        """
        Find trimming points using RMS-based silence detection.
        
        Args:
            y: Audio signal
            sr: Sample rate
            
        Returns:
            Tuple of (start_sample, end_sample)
        """
        # Compute RMS energy
        rms = librosa.feature.rms(y=y, frame_length=self.frame_length,
                                  hop_length=self.hop_length)[0]
        
        # Convert to time frames
        frames = range(len(rms))
        times = librosa.frames_to_time(frames, sr=sr, hop_length=self.hop_length)
        
        # Find threshold (mean - top_db in dB)
        rms_db = librosa.amplitude_to_db(rms)
        threshold_db = np.mean(rms_db) - self.top_db
        
        # Find non-silent regions
        non_silent = rms_db > threshold_db
        
        # Find first and last non-silent frames
        non_silent_frames = np.where(non_silent)[0]
        if len(non_silent_frames) == 0:
            return 0, len(y)
        
        start_frame = non_silent_frames[0]
        end_frame = non_silent_frames[-1]
        
        # Convert back to samples
        start_sample = librosa.time_to_samples(times[start_frame], sr=sr)
        end_sample = librosa.time_to_samples(times[end_frame], sr=sr)
        
        # Apply margin
        margin_samples = int(self.margin * sr)
        start_sample = max(0, start_sample - margin_samples)
        end_sample = min(len(y), end_sample + margin_samples)
        
        return start_sample, end_sample
    
    def _find_trimming_points_spectral(self, y: np.ndarray, sr: int) -> tuple:
        """
        Find trimming points using spectral-based silence detection.
        
        Args:
            y: Audio signal
            sr: Sample rate
            
        Returns:
            Tuple of (start_sample, end_sample)
        """
        # Compute spectral centroid
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        
        # Compute spectral rolloff
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        
        # Normalize features
        centroids_norm = (spectral_centroids - np.mean(spectral_centroids)) / np.std(spectral_centroids)
        rolloff_norm = (spectral_rolloff - np.mean(spectral_rolloff)) / np.std(spectral_rolloff)
        
        # Combine features (simple average)
        combined_features = (centroids_norm + rolloff_norm) / 2
        
        # Find threshold (mean - top_db in normalized units)
        threshold = np.mean(combined_features) - (self.top_db / 20)  # Approximate conversion
        
        # Find non-silent regions
        non_silent = combined_features > threshold
        
        # Find first and last non-silent frames
        non_silent_frames = np.where(non_silent)[0]
        if len(non_silent_frames) == 0:
            return 0, len(y)
        
        start_frame = non_silent_frames[0]
        end_frame = non_silent_frames[-1]
        
        # Convert back to samples (approximate)
        hop_length = len(y) // len(combined_features)
        start_sample = start_frame * hop_length
        end_sample = end_frame * hop_length
        
        # Apply margin
        margin_samples = int(self.margin * sr)
        start_sample = max(0, start_sample - margin_samples)
        end_sample = min(len(y), end_sample + margin_samples)
        
        return start_sample, end_sample


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Trim silence from audio files')
    parser.add_argument('input_dir', help='Input directory containing audio files')
    parser.add_argument('output_dir', help='Output directory for trimmed audio')
    parser.add_argument('--method', default='energy', choices=['energy', 'rms', 'spectral'],
                        help='Silence detection method (default: energy)')
    parser.add_argument('--top-db', type=float, default=20.0,
                        help='Threshold in dB below reference (default: 20.0)')
    parser.add_argument('--margin', type=float, default=0.1,
                        help='Margin to keep before/after detected boundaries (default: 0.1)')
    parser.add_argument('--metadata-dir', help='Directory to save trim metadata')
    
    args = parser.parse_args()
    
    # Create output directories
    os.makedirs(args.output_dir, exist_ok=True)
    if args.metadata_dir:
        os.makedirs(args.metadata_dir, exist_ok=True)
    
    # Initialize trimmer
    trimmer = SilenceTrimmer(method=args.method, top_db=args.top_db, margin=args.margin)
    
    # Process all audio files
    supported_formats = ('.wav', '.flac', '.mp3', '.m4a', '.aac')
    
    for root, dirs, files in os.walk(args.input_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                input_path = os.path.join(root, file)
                
                # Create output path preserving directory structure
                rel_path = os.path.relpath(input_path, args.input_dir)
                output_path = os.path.join(args.output_dir, rel_path)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Create metadata path
                metadata_path = None
                if args.metadata_dir:
                    metadata_file = os.path.splitext(rel_path)[0] + '_trim.json'
                    metadata_path = os.path.join(args.metadata_dir, metadata_file)
                    os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
                
                try:
                    result = trimmer.trim_silence(input_path, output_path, metadata_path)
                    print(f"Processed: {input_path} -> {output_path}")
                    print(f"  Duration: {result['original_duration']:.2f}s -> {result['trimmed_duration']:.2f}s")
                    print(f"  Trim ratio: {result['trim_ratio']:.2%}")
                except Exception as e:
                    print(f"Error processing {input_path}: {e}")


if __name__ == '__main__':
    main()