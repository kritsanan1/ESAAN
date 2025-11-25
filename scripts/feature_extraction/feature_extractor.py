"""
Feature extraction utility for Isan Traditional Music MIR Dataset

This module provides comprehensive feature extraction for music information retrieval,
including MFCC, Mel-spectrogram, Chroma, and various spectral features optimized for
Thai traditional instruments (Phin and Khaen).
"""

import os
import json
import numpy as np
import librosa
import librosa.display
from typing import Dict, Any, List, Optional, Tuple
import logging
from scipy import stats
from scipy.signal import find_peaks

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureExtractor:
    """
    A comprehensive feature extractor for music information retrieval.
    
    This class extracts various audio features optimized for traditional
    Thai instruments (Phin and Khaen) including:
    - Spectral features (centroid, rolloff, bandwidth, contrast)
    - Temporal features (ZCR, RMS, tempo)
    - Harmonic features (chroma, tonnetz)
    - MFCC and delta features
    - Custom features for traditional instruments
    """
    
    def __init__(self,
                 sr: int = 22050,
                 n_fft: int = 2048,
                 hop_length: int = 512,
                 n_mfcc: int = 13,
                 n_mels: int = 128,
                 n_chroma: int = 12,
                 fmin: float = 50.0,
                 fmax: Optional[float] = None):
        """
        Initialize the FeatureExtractor.
        
        Args:
            sr: Sample rate
            n_fft: FFT window size
            hop_length: Hop length for analysis
            n_mfcc: Number of MFCC coefficients
            n_mels: Number of mel bands
            n_chroma: Number of chroma bins
            fmin: Minimum frequency for analysis
            fmax: Maximum frequency for analysis
        """
        self.sr = sr
        self.n_fft = n_fft
        self.hop_length = hop_length
        self.n_mfcc = n_mfcc
        self.n_mels = n_mels
        self.n_chroma = n_chroma
        self.fmin = fmin
        self.fmax = fmax or sr // 2
    
    def extract_features(self, 
                        audio_path: str,
                        output_dir: str,
                        save_individual: bool = True) -> Dict[str, Any]:
        """
        Extract comprehensive features from an audio file.
        
        Args:
            audio_path: Path to input audio file
            output_dir: Directory to save extracted features
            save_individual: Whether to save individual feature arrays
            
        Returns:
            Dictionary containing all extracted features
        """
        try:
            logger.info(f"Extracting features: {audio_path}")
            
            # Load audio
            y, sr = librosa.load(audio_path, sr=self.sr)
            
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)
            
            # Extract all feature types
            features = {
                'file_info': self._get_file_info(audio_path, y, sr),
                'spectral_features': self._extract_spectral_features(y, sr),
                'temporal_features': self._extract_temporal_features(y, sr),
                'harmonic_features': self._extract_harmonic_features(y, sr),
                'mfcc_features': self._extract_mfcc_features(y, sr),
                'chroma_features': self._extract_chroma_features(y, sr),
                'custom_features': self._extract_custom_features(y, sr, audio_path)
            }
            
            # Save individual features if requested
            if save_individual:
                self._save_individual_features(features, output_dir, audio_path)
            
            # Save combined features
            base_name = os.path.splitext(os.path.basename(audio_path))[0]
            combined_path = os.path.join(output_dir, f"{base_name}_features.json")
            
            # Convert numpy arrays to lists for JSON serialization
            features_serializable = self._convert_to_serializable(features)
            
            with open(combined_path, 'w', encoding='utf-8') as f:
                json.dump(features_serializable, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Successfully extracted features: {combined_path}")
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features from {audio_path}: {str(e)}")
            raise
    
    def _get_file_info(self, audio_path: str, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Get basic file information."""
        duration = len(y) / sr
        file_size = os.path.getsize(audio_path)
        
        return {
            'filename': os.path.basename(audio_path),
            'duration': duration,
            'sample_rate': sr,
            'samples': len(y),
            'file_size_bytes': file_size,
            'file_size_mb': file_size / (1024 * 1024)
        }
    
    def _extract_spectral_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract spectral features including centroid, rolloff, bandwidth, and contrast.
        """
        # Basic spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        
        # Spectral contrast (4 bands)
        spectral_contrast = librosa.feature.spectral_contrast(y=y, sr=sr)[0]
        
        # Spectral flatness
        spectral_flatness = librosa.feature.spectral_flatness(y=y)[0]
        
        # Zero crossing rate
        zcr = librosa.feature.zero_crossing_rate(y=y)[0]
        
        # Compute statistics
        features = {
            'spectral_centroid': {
                'mean': float(np.mean(spectral_centroids)),
                'std': float(np.std(spectral_centroids)),
                'median': float(np.median(spectral_centroids)),
                'min': float(np.min(spectral_centroids)),
                'max': float(np.max(spectral_centroids))
            },
            'spectral_rolloff': {
                'mean': float(np.mean(spectral_rolloff)),
                'std': float(np.std(spectral_rolloff)),
                'median': float(np.median(spectral_rolloff))
            },
            'spectral_bandwidth': {
                'mean': float(np.mean(spectral_bandwidth)),
                'std': float(np.std(spectral_bandwidth))
            },
            'spectral_contrast': {
                'mean_bands': [float(np.mean(band)) for band in spectral_contrast],
                'std_bands': [float(np.std(band)) for band in spectral_contrast]
            },
            'spectral_flatness': {
                'mean': float(np.mean(spectral_flatness)),
                'std': float(np.std(spectral_flatness))
            },
            'zero_crossing_rate': {
                'mean': float(np.mean(zcr)),
                'std': float(np.std(zcr))
            },
            'spectral_features_vector': np.concatenate([
                spectral_centroids,
                spectral_rolloff,
                spectral_bandwidth,
                spectral_contrast.flatten(),
                spectral_flatness,
                zcr
            ]).tolist()
        }
        
        return features
    
    def _extract_temporal_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract temporal features including RMS energy and tempo.
        """
        # RMS energy
        rms = librosa.feature.rms(y=y)[0]
        
        # Tempo estimation
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        
        # Onset strength
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        
        # Compute statistics
        features = {
            'rms_energy': {
                'mean': float(np.mean(rms)),
                'std': float(np.std(rms)),
                'median': float(np.median(rms)),
                'max': float(np.max(rms)),
                'min': float(np.min(rms))
            },
            'tempo': float(tempo),
            'beat_frames': beat_frames.tolist(),
            'onset_strength': {
                'mean': float(np.mean(onset_env)),
                'std': float(np.std(onset_env)),
                'peak_value': float(np.max(onset_env))
            },
            'temporal_features_vector': np.concatenate([rms, onset_env]).tolist()
        }
        
        return features
    
    def _extract_harmonic_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract harmonic features including tonnetz and fundamental frequency.
        """
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        # Tonnetz (harmonic network)
        tonnetz = librosa.feature.tonnetz(y=y_harmonic, sr=sr)
        
        # Fundamental frequency estimation
        f0, voiced_flag, voiced_probs = librosa.pyin(y_harmonic, fmin=50, fmax=2000, sr=sr)
        
        # Harmonic-to-noise ratio
        hnr = self._compute_harmonic_to_noise_ratio(y_harmonic, y_percussive)
        
        # Compute statistics
        features = {
            'tonnetz': {
                'mean_dimensions': [float(np.mean(dim)) for dim in tonnetz],
                'std_dimensions': [float(np.std(dim)) for dim in tonnetz]
            },
            'fundamental_frequency': {
                'mean': float(np.nanmean(f0)) if f0 is not None else 0.0,
                'std': float(np.nanstd(f0)) if f0 is not None else 0.0,
                'median': float(np.nanmedian(f0)) if f0 is not None else 0.0,
                'voiced_ratio': float(np.mean(voiced_flag)) if voiced_flag is not None else 0.0
            },
            'harmonic_to_noise_ratio': float(hnr),
            'harmonic_features_vector': np.concatenate([tonnetz.flatten(), f0]).tolist() if f0 is not None else tonnetz.flatten().tolist()
        }
        
        return features
    
    def _extract_mfcc_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract MFCC features and their deltas.
        """
        # MFCC
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
        
        # Delta and delta-delta features
        mfcc_delta = librosa.feature.delta(mfcc)
        mfcc_delta2 = librosa.feature.delta(mfcc, order=2)
        
        # MFCC statistics
        features = {
            'mfcc_coefficients': {
                'mean': [float(np.mean(coeff)) for coeff in mfcc],
                'std': [float(np.std(coeff)) for coeff in mfcc],
                'median': [float(np.median(coeff)) for coeff in mfcc]
            },
            'mfcc_delta': {
                'mean': [float(np.mean(coeff)) for coeff in mfcc_delta],
                'std': [float(np.std(coeff)) for coeff in mfcc_delta]
            },
            'mfcc_delta2': {
                'mean': [float(np.mean(coeff)) for coeff in mfcc_delta2],
                'std': [float(np.std(coeff)) for coeff in mfcc_delta2]
            },
            'mfcc_vector': mfcc.tolist(),
            'mfcc_delta_vector': mfcc_delta.tolist(),
            'mfcc_delta2_vector': mfcc_delta2.tolist()
        }
        
        return features
    
    def _extract_chroma_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract chroma features optimized for traditional Thai instruments.
        """
        # Chroma STFT
        chroma_stft = librosa.feature.chroma_stft(y=y, sr=sr, n_chroma=self.n_chroma)
        
        # Chroma CQT (Constant Q Transform)
        chroma_cqt = librosa.feature.chroma_cqt(y=y, sr=sr, n_chroma=self.n_chroma)
        
        # Chroma cens (Chroma Energy Normalized Statistics)
        chroma_cens = librosa.feature.chroma_cens(y=y, sr=sr, n_chroma=self.n_chroma)
        
        # Compute chroma statistics
        features = {
            'chroma_stft': {
                'mean_notes': [float(np.mean(note)) for note in chroma_stft],
                'std_notes': [float(np.std(note)) for note in chroma_stft],
                'energy_distribution': [float(np.sum(note)) for note in chroma_stft]
            },
            'chroma_cqt': {
                'mean_notes': [float(np.mean(note)) for note in chroma_cqt],
                'std_notes': [float(np.std(note)) for note in chroma_cqt]
            },
            'chroma_cens': {
                'mean_notes': [float(np.mean(note)) for note in chroma_cens],
                'std_notes': [float(np.std(note)) for note in chroma_cens]
            },
            'chroma_vector': chroma_stft.tolist(),
            'chroma_cqt_vector': chroma_cqt.tolist(),
            'chroma_cens_vector': chroma_cens.tolist()
        }
        
        return features
    
    def _extract_custom_features(self, y: np.ndarray, sr: int, audio_path: str) -> Dict[str, Any]:
        """
        Extract custom features optimized for Thai traditional instruments.
        """
        # Detect instrument type from filename
        instrument_type = self._detect_instrument_type(audio_path)
        
        # Instrument-specific features
        if instrument_type == 'phin':
            features = self._extract_phin_features(y, sr)
        elif instrument_type == 'khaen':
            features = self._extract_khaen_features(y, sr)
        else:
            features = self._extract_generic_features(y, sr)
        
        return {
            'instrument_type': instrument_type,
            'custom_features': features
        }
    
    def _detect_instrument_type(self, audio_path: str) -> str:
        """
        Detect instrument type from filename or path.
        """
        filename = os.path.basename(audio_path).lower()
        
        if 'phin' in filename or 'pin' in filename:
            return 'phin'
        elif 'khaen' in filename or 'khene' in filename or 'kaen' in filename:
            return 'khaen'
        else:
            return 'unknown'
    
    def _extract_phin_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract features specific to Phin (3-stringed lute).
        """
        # Focus on lower frequencies where Phin typically plays
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=64, fmin=80, fmax=800)
        mel_spec_db = librosa.power_to_db(mel_spec)
        
        # Analyze pitch patterns
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr, fmin=80, fmax=800)
        
        # Extract dominant pitch
        dominant_pitches = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                dominant_pitches.append(pitch)
        
        # Compute pitch statistics
        if dominant_pitches:
            pitch_mean = np.mean(dominant_pitches)
            pitch_std = np.std(dominant_pitches)
            pitch_range = max(dominant_pitches) - min(dominant_pitches)
        else:
            pitch_mean = pitch_std = pitch_range = 0.0
        
        # Analyze timbral characteristics
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        
        return {
            'instrument': 'phin',
            'frequency_range': 'low_mid',
            'dominant_pitch_mean': pitch_mean,
            'dominant_pitch_std': pitch_std,
            'pitch_range_hz': pitch_range,
            'spectral_centroid_mean': float(np.mean(spectral_centroid)),
            'mel_spectrum_low_mid': mel_spec_db.tolist()
        }
    
    def _extract_khaen_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract features specific to Khaen (16-pipe bamboo mouth organ).
        """
        # Khaen produces multiple simultaneous tones
        # Focus on harmonic analysis
        
        # Harmonic-percussive separation with different parameters
        y_harmonic, y_percussive = librosa.effects.hpss(y, margin=(3.0, 7.0))
        
        # Multi-pitch analysis
        pitches, magnitudes = librosa.piptrack(y=y_harmonic, sr=sr, fmin=100, fmax=2000)
        
        # Extract multiple simultaneous pitches
        active_pitches = []
        for t in range(pitches.shape[1]):
            frame_pitches = []
            for f in range(pitches.shape[0]):
                if magnitudes[f, t] > 0.1:  # Threshold for active pitch
                    pitch = pitches[f, t]
                    if pitch > 0:
                        frame_pitches.append(pitch)
            if frame_pitches:
                active_pitches.append(frame_pitches)
        
        # Analyze polyphony
        polyphony_levels = [len(pitches) for pitches in active_pitches]
        avg_polyphony = np.mean(polyphony_levels) if polyphony_levels else 0.0
        
        # Analyze harmonic content
        chroma = librosa.feature.chroma_stft(y=y_harmonic, sr=sr)
        
        # Spectral flux (for breath detection in Khaen)
        spectral_flux = librosa.onset.onset_strength(y=y, sr=sr, aggregate=np.mean)
        
        return {
            'instrument': 'khaen',
            'frequency_range': 'mid_high',
            'polyphony_level': avg_polyphony,
            'harmonic_content': [float(np.mean(note)) for note in chroma],
            'spectral_flux_mean': float(np.mean(spectral_flux)),
            'multi_pitch_patterns': active_pitches[:10]  # First 10 frames
        }
    
    def _extract_generic_features(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Extract generic features for unknown instruments.
        """
        # Standard spectral features
        spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        
        # Compute mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        mel_spec_db = librosa.power_to_db(mel_spec)
        
        return {
            'instrument': 'unknown',
            'frequency_range': 'full',
            'spectral_centroid_mean': float(np.mean(spectral_centroid)),
            'spectral_rolloff_mean': float(np.mean(spectral_rolloff)),
            'mel_spectrum': mel_spec_db.tolist()
        }
    
    def _compute_harmonic_to_noise_ratio(self, y_harmonic: np.ndarray, y_percussive: np.ndarray) -> float:
        """
        Compute harmonic-to-noise ratio.
        """
        harmonic_power = np.mean(y_harmonic**2)
        residual_power = np.mean(y_percussive**2)
        
        if residual_power > 0:
            hnr = 10 * np.log10(harmonic_power / residual_power)
        else:
            hnr = float('inf')
        
        return hnr
    
    def _save_individual_features(self, features: Dict[str, Any], output_dir: str, audio_path: str):
        """
        Save individual feature arrays as separate files.
        """
        base_name = os.path.splitext(os.path.basename(audio_path))[0]
        
        # Save MFCC as numpy array
        if 'mfcc_features' in features and 'mfcc_vector' in features['mfcc_features']:
            mfcc_path = os.path.join(output_dir, f"{base_name}_mfcc.npy")
            np.save(mfcc_path, np.array(features['mfcc_features']['mfcc_vector']))
        
        # Save Mel-spectrogram
        if 'spectral_features' in features:
            # Recompute mel-spectrogram for saving
            y, sr = librosa.load(audio_path, sr=self.sr)
            mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=self.n_mels)
            mel_path = os.path.join(output_dir, f"{base_name}_mel.npy")
            np.save(mel_path, mel_spec)
        
        # Save Chroma
        if 'chroma_features' in features and 'chroma_vector' in features['chroma_features']:
            chroma_path = os.path.join(output_dir, f"{base_name}_chroma.npy")
            np.save(chroma_path, np.array(features['chroma_features']['chroma_vector']))
    
    def _convert_to_serializable(self, obj):
        """
        Convert numpy arrays to lists for JSON serialization.
        """
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {key: self._convert_to_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_serializable(item) for item in obj]
        elif isinstance(obj, (np.integer, np.floating)):
            return obj.item()
        else:
            return obj


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Extract features from audio files')
    parser.add_argument('input_dir', help='Input directory containing audio files')
    parser.add_argument('output_dir', help='Output directory for extracted features')
    parser.add_argument('--sr', type=int, default=22050, help='Sample rate (default: 22050)')
    parser.add_argument('--n-mfcc', type=int, default=13, help='Number of MFCC coefficients (default: 13)')
    parser.add_argument('--n-mels', type=int, default=128, help='Number of mel bands (default: 128)')
    parser.add_argument('--n-fft', type=int, default=2048, help='FFT window size (default: 2048)')
    parser.add_argument('--hop-length', type=int, default=512, help='Hop length (default: 512)')
    parser.add_argument('--no-individual', action='store_true', help='Skip saving individual feature arrays')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize feature extractor
    extractor = FeatureExtractor(
        sr=args.sr,
        n_mfcc=args.n_mfcc,
        n_mels=args.n_mels,
        n_fft=args.n_fft,
        hop_length=args.hop_length
    )
    
    # Process all audio files
    supported_formats = ('.wav', '.flac', '.mp3', '.m4a', '.aac')
    
    total_files = 0
    successful_extractions = 0
    
    for root, dirs, files in os.walk(args.input_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                input_path = os.path.join(root, file)
                
                try:
                    features = extractor.extract_features(
                        input_path, 
                        args.output_dir,
                        save_individual=not args.no_individual
                    )
                    
                    total_files += 1
                    successful_extractions += 1
                    
                    # Print summary
                    print(f"Processed: {file}")
                    print(f"  Duration: {features['file_info']['duration']:.2f}s")
                    print(f"  Instrument: {features['custom_features']['instrument_type']}")
                    print(f"  Features extracted: {len(features)} categories")
                    print()
                    
                except Exception as e:
                    print(f"Error processing {file}: {e}")
                    total_files += 1
    
    # Print summary
    print("\n" + "="*50)
    print("FEATURE EXTRACTION SUMMARY")
    print("="*50)
    print(f"Total files processed: {total_files}")
    print(f"Successful extractions: {successful_extractions}")
    print(f"Success rate: {successful_extractions/total_files*100:.1f}%")
    print(f"Output directory: {args.output_dir}")


if __name__ == '__main__':
    main()