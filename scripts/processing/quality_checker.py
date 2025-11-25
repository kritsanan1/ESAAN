"""
Quality checking utility for Isan Traditional Music MIR Dataset

This module provides comprehensive quality assessment for audio files in the dataset,
ensuring they meet MIR standards for research and analysis purposes.
"""

import os
import json
import librosa
import numpy as np
import soundfile as sf
from typing import Dict, Any, List, Optional
import logging
from scipy import stats
from scipy.signal import welch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QualityChecker:
    """
    A comprehensive quality checker for audio files in MIR datasets.
    
    This class evaluates multiple quality metrics including:
    - Signal-to-noise ratio (SNR)
    - Dynamic range
    - Frequency response
    - Distortion metrics
    - Clipping detection
    - Silence ratio
    """
    
    def __init__(self, 
                 target_sr: int = 22050,
                 min_snr: float = 25.0,
                 max_clipping_ratio: float = 0.001,
                 min_dynamic_range: float = 20.0,
                 max_silence_ratio: float = 0.3):
        """
        Initialize the QualityChecker.
        
        Args:
            target_sr: Target sample rate for analysis
            min_snr: Minimum acceptable SNR in dB
            max_clipping_ratio: Maximum allowed clipping ratio
            min_dynamic_range: Minimum acceptable dynamic range in dB
            max_silence_ratio: Maximum allowed silence ratio
        """
        self.target_sr = target_sr
        self.min_snr = min_snr
        self.max_clipping_ratio = max_clipping_ratio
        self.min_dynamic_range = min_dynamic_range
        self.max_silence_ratio = max_silence_ratio
    
    def check_quality(self, 
                     audio_path: str,
                     metadata_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform comprehensive quality checking on an audio file.
        
        Args:
            audio_path: Path to input audio file
            metadata_path: Optional path to save quality metadata
            
        Returns:
            Dictionary containing quality metrics and pass/fail status
        """
        try:
            logger.info(f"Checking quality: {audio_path}")
            
            # Load audio file
            y, sr = librosa.load(audio_path, sr=self.target_sr)
            
            # Perform quality checks
            results = {
                'file_info': self._analyze_file_info(audio_path, y, sr),
                'snr_analysis': self._analyze_snr(y, sr),
                'dynamic_range': self._analyze_dynamic_range(y, sr),
                'frequency_analysis': self._analyze_frequency_response(y, sr),
                'distortion_analysis': self._analyze_distortion(y, sr),
                'clipping_analysis': self._analyze_clipping(y, sr),
                'silence_analysis': self._analyze_silence(y, sr),
                'statistical_analysis': self._analyze_statistics(y, sr)
            }
            
            # Calculate overall quality score
            results['quality_score'] = self._calculate_quality_score(results)
            results['overall_pass'] = self._check_overall_pass(results)
            
            # Save metadata if path provided
            if metadata_path:
                os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                logger.info(f"Saved quality metadata: {metadata_path}")
            
            logger.info(f"Quality check completed for {audio_path}: "
                       f"Score={results['quality_score']:.1f}/100, "
                       f"Pass={results['overall_pass']}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error checking quality of {audio_path}: {str(e)}")
            raise
    
    def _analyze_file_info(self, audio_path: str, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """Analyze basic file information."""
        duration = len(y) / sr
        file_size = os.path.getsize(audio_path)
        
        return {
            'filename': os.path.basename(audio_path),
            'duration': duration,
            'sample_rate': sr,
            'samples': len(y),
            'file_size_bytes': file_size,
            'file_size_mb': file_size / (1024 * 1024),
            'bit_rate_approx': (file_size * 8) / duration if duration > 0 else 0
        }
    
    def _analyze_snr(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze signal-to-noise ratio using spectral subtraction method.
        """
        # Estimate noise using spectral subtraction
        noise_estimate = self._estimate_noise_spectral(y, sr)
        
        # Compute signal and noise power
        signal_power = np.mean(y**2)
        noise_power = np.mean(noise_estimate**2)
        
        # Compute SNR in dB
        if noise_power > 0:
            snr_db = 10 * np.log10(signal_power / noise_power)
        else:
            snr_db = float('inf')
        
        # Alternative SNR estimation using harmonic/percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        harmonic_power = np.mean(y_harmonic**2)
        residual_power = np.mean((y - y_harmonic)**2)
        
        if residual_power > 0:
            snr_harmonic_db = 10 * np.log10(harmonic_power / residual_power)
        else:
            snr_harmonic_db = float('inf')
        
        return {
            'snr_db': snr_db,
            'snr_harmonic_db': snr_harmonic_db,
            'signal_power': signal_power,
            'noise_power': noise_power,
            'snr_pass': snr_db >= self.min_snr,
            'snr_quality': self._categorize_snr(snr_db)
        }
    
    def _estimate_noise_spectral(self, y: np.ndarray, sr: int) -> np.ndarray:
        """
        Estimate noise using spectral subtraction.
        """
        # Compute STFT
        D = librosa.stft(y)
        magnitude = np.abs(D)
        
        # Estimate noise floor (minimum magnitude across frequency bins)
        noise_floor = np.min(magnitude, axis=1, keepdims=True)
        
        # Interpolate noise estimate
        noise_magnitude = np.tile(noise_floor, (1, magnitude.shape[1]))
        
        # Convert back to time domain
        noise_complex = noise_magnitude * np.exp(1j * np.angle(D))
        noise_estimate = librosa.istft(noise_complex)
        
        return noise_estimate
    
    def _analyze_dynamic_range(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze dynamic range using crest factor and peak-to-RMS ratio.
        """
        # Compute RMS
        rms = np.sqrt(np.mean(y**2))
        
        # Compute peak
        peak = np.max(np.abs(y))
        
        # Compute crest factor
        if rms > 0:
            crest_factor = 20 * np.log10(peak / rms)
        else:
            crest_factor = 0
        
        # Compute dynamic range using percentiles
        percentile_5 = np.percentile(np.abs(y), 5)
        percentile_95 = np.percentile(np.abs(y), 95)
        
        if percentile_5 > 0:
            dynamic_range_db = 20 * np.log10(percentile_95 / percentile_5)
        else:
            dynamic_range_db = 0
        
        # Compute loudness using ITU-R BS.1770-4
        loudness_lufs = self._compute_loudness(y, sr)
        
        # Loudness range
        loudness_range = self._compute_loudness_range(y, sr)
        
        return {
            'crest_factor_db': crest_factor,
            'dynamic_range_db': dynamic_range_db,
            'loudness_lufs': loudness_lufs,
            'loudness_range_lu': loudness_range,
            'peak_level': peak,
            'rms_level': rms,
            'peak_dbfs': 20 * np.log10(peak) if peak > 0 else -float('inf'),
            'rms_dbfs': 20 * np.log10(rms) if rms > 0 else -float('inf'),
            'dynamic_range_pass': dynamic_range_db >= self.min_dynamic_range
        }
    
    def _compute_loudness(self, y: np.ndarray, sr: int) -> float:
        """
        Compute loudness using simplified ITU-R BS.1770-4 algorithm.
        """
        # Apply K-weighting filter (simplified)
        y_k = librosa.effects.preemphasis(y)
        
        # Compute mean square
        mean_square = np.mean(y_k**2)
        
        # Convert to LUFS
        if mean_square > 0:
            loudness_lufs = -10 * np.log10(mean_square)
        else:
            loudness_lufs = -70.0
        
        return loudness_lufs
    
    def _compute_loudness_range(self, y: np.ndarray, sr: int) -> float:
        """
        Compute loudness range using sliding window analysis.
        """
        window_size = int(0.4 * sr)  # 400ms window
        hop_size = int(0.1 * sr)    # 100ms hop
        
        loudness_values = []
        
        for i in range(0, len(y) - window_size, hop_size):
            window = y[i:i + window_size]
            loudness = self._compute_loudness(window, sr)
            loudness_values.append(loudness)
        
        if loudness_values:
            return max(loudness_values) - min(loudness_values)
        else:
            return 0.0
    
    def _analyze_frequency_response(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze frequency response and spectral characteristics.
        """
        # Compute spectral centroid
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        
        # Compute spectral rolloff
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        
        # Compute spectral bandwidth
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        
        # Compute zero crossing rate
        zcr = librosa.feature.zero_crossing_rate(y=y)[0]
        
        # Compute mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        mel_spec_db = librosa.power_to_db(mel_spec)
        
        # Analyze frequency content
        freq_mean = np.mean(spectral_centroids)
        freq_std = np.std(spectral_centroids)
        rolloff_mean = np.mean(spectral_rolloff)
        bandwidth_mean = np.mean(spectral_bandwidth)
        zcr_mean = np.mean(zcr)
        
        # Detect potential issues
        low_freq_content = np.mean(mel_spec_db[:20])  # Low frequency content
        high_freq_content = np.mean(mel_spec_db[-20:])  # High frequency content
        
        return {
            'spectral_centroid_mean': freq_mean,
            'spectral_centroid_std': freq_std,
            'spectral_rolloff_mean': rolloff_mean,
            'spectral_bandwidth_mean': bandwidth_mean,
            'zero_crossing_rate_mean': zcr_mean,
            'low_frequency_content': low_freq_content,
            'high_frequency_content': high_freq_content,
            'frequency_balance': high_freq_content - low_freq_content
        }
    
    def _analyze_distortion(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze distortion using harmonic-to-noise ratio and THD.
        """
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        # Compute harmonic-to-noise ratio (simplified)
        harmonic_power = np.mean(y_harmonic**2)
        residual_power = np.mean((y - y_harmonic)**2)
        
        if residual_power > 0:
            hnr_db = 10 * np.log10(harmonic_power / residual_power)
        else:
            hnr_db = float('inf')
        
        # Compute total harmonic distortion (simplified)
        # This is a rough approximation using spectral peaks
        fft_y = np.fft.fft(y)
        magnitude = np.abs(fft_y[:len(fft_y)//2])
        
        # Find fundamental and harmonics (simplified)
        fundamental_idx = np.argmax(magnitude)
        fundamental_mag = magnitude[fundamental_idx]
        
        # Estimate harmonics
        harmonics_mag = []
        for i in range(2, 6):  # First 5 harmonics
            harmonic_idx = fundamental_idx * i
            if harmonic_idx < len(magnitude):
                harmonics_mag.append(magnitude[harmonic_idx])
        
        # Compute THD
        if fundamental_mag > 0 and harmonics_mag:
            thd = np.sqrt(np.sum(np.array(harmonics_mag)**2)) / fundamental_mag
            thd_percent = thd * 100
        else:
            thd_percent = 0.0
        
        return {
            'harmonic_to_noise_ratio_db': hnr_db,
            'total_harmonic_distortion_percent': thd_percent,
            'harmonic_power': harmonic_power,
            'residual_power': residual_power
        }
    
    def _analyze_clipping(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze clipping using peak detection and histogram analysis.
        """
        # Find potential clipped samples
        max_val = np.max(np.abs(y))
        threshold = max_val * 0.95  # 95% of maximum
        
        # Count clipped samples
        clipped_samples = np.sum(np.abs(y) >= threshold)
        total_samples = len(y)
        clipping_ratio = clipped_samples / total_samples
        
        # Analyze peak distribution
        peaks = self._find_peaks_simple(y)
        if len(peaks) > 0:
            peak_values = y[peaks]
            peak_histogram = np.histogram(peak_values, bins=50)
            
            # Check for clustering at maximum values (indicating clipping)
            max_cluster_ratio = np.sum(np.abs(peak_values) >= threshold * 0.9) / len(peak_values)
        else:
            max_cluster_ratio = 0.0
        
        return {
            'clipping_ratio': clipping_ratio,
            'clipping_pass': clipping_ratio <= self.max_clipping_ratio,
            'max_amplitude': max_val,
            'peak_threshold': threshold,
            'max_cluster_ratio': max_cluster_ratio,
            'clipped_samples': int(clipped_samples)
        }
    
    def _find_peaks_simple(self, y: np.ndarray) -> np.ndarray:
        """
        Simple peak detection using local maxima.
        """
        # Find local maxima
        peaks = []
        for i in range(1, len(y) - 1):
            if abs(y[i]) > abs(y[i-1]) and abs(y[i]) > abs(y[i+1]):
                peaks.append(i)
        
        return np.array(peaks)
    
    def _analyze_silence(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Analyze silence content using energy-based detection.
        """
        # Compute RMS energy
        rms = librosa.feature.rms(y=y)[0]
        
        # Convert to dB
        rms_db = librosa.amplitude_to_db(rms)
        
        # Find threshold for silence (mean - 20dB)
        silence_threshold = np.mean(rms_db) - 20
        
        # Count silent frames
        silent_frames = np.sum(rms_db <= silence_threshold)
        total_frames = len(rms_db)
        silence_ratio = silent_frames / total_frames
        
        # Analyze silence distribution
        silence_segments = self._find_silence_segments(y, sr)
        
        if silence_segments:
            max_silence_duration = max(segments['duration'] for segments in silence_segments)
            avg_silence_duration = np.mean([segments['duration'] for segments in silence_segments])
        else:
            max_silence_duration = 0.0
            avg_silence_duration = 0.0
        
        return {
            'silence_ratio': silence_ratio,
            'silence_pass': silence_ratio <= self.max_silence_ratio,
            'silence_threshold_db': silence_threshold,
            'silent_frames': int(silent_frames),
            'max_silence_duration': max_silence_duration,
            'avg_silence_duration': avg_silence_duration,
            'num_silence_segments': len(silence_segments)
        }
    
    def _find_silence_segments(self, y: np.ndarray, sr: int) -> List[Dict[str, Any]]:
        """
        Find silence segments in the audio.
        """
        # Compute RMS with shorter frames for better resolution
        frame_length = int(0.01 * sr)  # 10ms frames
        hop_length = frame_length // 2
        
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
        rms_db = librosa.amplitude_to_db(rms)
        
        # Threshold for silence
        silence_threshold = np.mean(rms_db) - 20
        
        # Find silence regions
        silence_mask = rms_db <= silence_threshold
        
        # Find continuous silence segments
        segments = []
        start = None
        
        for i, is_silent in enumerate(silence_mask):
            if is_silent and start is None:
                start = i
            elif not is_silent and start is not None:
                # Convert to time
                start_time = start * hop_length / sr
                end_time = i * hop_length / sr
                duration = end_time - start_time
                
                if duration >= 0.1:  # Minimum 100ms silence
                    segments.append({
                        'start_time': start_time,
                        'end_time': end_time,
                        'duration': duration
                    })
                
                start = None
        
        return segments
    
    def _analyze_statistics(self, y: np.ndarray, sr: int) -> Dict[str, Any]:
        """
        Compute statistical measures of the audio signal.
        """
        # Basic statistics
        mean = np.mean(y)
        std = np.std(y)
        variance = np.var(y)
        skewness = stats.skew(y)
        kurtosis = stats.kurtosis(y)
        
        # Peak statistics
        peak = np.max(np.abs(y))
        peak_to_rms = peak / std if std > 0 else 0
        
        # Compute percentiles
        percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        percentile_values = np.percentile(np.abs(y), percentiles)
        
        return {
            'mean': mean,
            'std': std,
            'variance': variance,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'peak': peak,
            'peak_to_rms_ratio': peak_to_rms,
            'percentiles': dict(zip([f'p{p}' for p in percentiles], percentile_values))
        }
    
    def _calculate_quality_score(self, results: Dict[str, Any]) -> float:
        """
        Calculate an overall quality score based on all metrics.
        """
        score = 100.0
        
        # SNR penalty
        snr = results['snr_analysis']['snr_db']
        if snr < self.min_snr:
            score -= max(0, (self.min_snr - snr) * 2)  # 2 points per dB
        
        # Clipping penalty
        clipping_ratio = results['clipping_analysis']['clipping_ratio']
        if clipping_ratio > self.max_clipping_ratio:
            score -= min(30, (clipping_ratio - self.max_clipping_ratio) * 10000)
        
        # Dynamic range penalty
        dynamic_range = results['dynamic_range']['dynamic_range_db']
        if dynamic_range < self.min_dynamic_range:
            score -= max(0, (self.min_dynamic_range - dynamic_range) * 1)
        
        # Silence penalty
        silence_ratio = results['silence_analysis']['silence_ratio']
        if silence_ratio > self.max_silence_ratio:
            score -= min(20, (silence_ratio - self.max_silence_ratio) * 100)
        
        # Ensure score is within bounds
        return max(0.0, min(100.0, score))
    
    def _check_overall_pass(self, results: Dict[str, Any]) -> bool:
        """
        Check if the audio passes all quality criteria.
        """
        # Check individual criteria
        snr_pass = results['snr_analysis']['snr_pass']
        clipping_pass = results['clipping_analysis']['clipping_pass']
        dynamic_range_pass = results['dynamic_range']['dynamic_range_pass']
        silence_pass = results['silence_analysis']['silence_pass']
        
        # Overall pass
        return (snr_pass and clipping_pass and dynamic_range_pass and silence_pass)
    
    def _categorize_snr(self, snr_db: float) -> str:
        """
        Categorize SNR into quality levels.
        """
        if snr_db >= 40:
            return 'Excellent'
        elif snr_db >= 30:
            return 'Good'
        elif snr_db >= 20:
            return 'Fair'
        else:
            return 'Poor'


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Check quality of audio files')
    parser.add_argument('input_dir', help='Input directory containing audio files')
    parser.add_argument('--output-dir', help='Output directory for quality reports')
    parser.add_argument('--target-sr', type=int, default=22050,
                        help='Target sample rate (default: 22050)')
    parser.add_argument('--min-snr', type=float, default=25.0,
                        help='Minimum acceptable SNR in dB (default: 25.0)')
    parser.add_argument('--max-clipping', type=float, default=0.001,
                        help='Maximum allowed clipping ratio (default: 0.001)')
    parser.add_argument('--min-dynamic-range', type=float, default=20.0,
                        help='Minimum dynamic range in dB (default: 20.0)')
    parser.add_argument('--max-silence', type=float, default=0.3,
                        help='Maximum silence ratio (default: 0.3)')
    
    args = parser.parse_args()
    
    # Create output directory
    if args.output_dir:
        os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize quality checker
    checker = QualityChecker(
        target_sr=args.target_sr,
        min_snr=args.min_snr,
        max_clipping_ratio=args.max_clipping,
        min_dynamic_range=args.min_dynamic_range,
        max_silence_ratio=args.max_silence
    )
    
    # Process all audio files
    supported_formats = ('.wav', '.flac', '.mp3', '.m4a', '.aac')
    
    total_files = 0
    passed_files = 0
    failed_files = 0
    
    for root, dirs, files in os.walk(args.input_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                input_path = os.path.join(root, file)
                
                # Create output path
                if args.output_dir:
                    rel_path = os.path.relpath(input_path, args.input_dir)
                    output_file = os.path.splitext(rel_path)[0] + '_quality.json'
                    output_path = os.path.join(args.output_dir, output_file)
                    os.makedirs(os.path.dirname(output_path), exist_ok=True)
                else:
                    output_path = None
                
                try:
                    result = checker.check_quality(input_path, output_path)
                    total_files += 1
                    
                    if result['overall_pass']:
                        passed_files += 1
                        status = "PASS"
                    else:
                        failed_files += 1
                        status = "FAIL"
                    
                    print(f"{status}: {file}")
                    print(f"  Quality Score: {result['quality_score']:.1f}/100")
                    print(f"  SNR: {result['snr_analysis']['snr_db']:.1f} dB")
                    print(f"  Dynamic Range: {result['dynamic_range']['dynamic_range_db']:.1f} dB")
                    print()
                    
                except Exception as e:
                    print(f"ERROR: {file} - {e}")
                    failed_files += 1
    
    # Print summary
    print("\n" + "="*50)
    print("QUALITY CHECK SUMMARY")
    print("="*50)
    print(f"Total files processed: {total_files}")
    print(f"Passed: {passed_files} ({passed_files/total_files*100:.1f}%)")
    print(f"Failed: {failed_files} ({failed_files/total_files*100:.1f}%)")


if __name__ == '__main__':
    main()