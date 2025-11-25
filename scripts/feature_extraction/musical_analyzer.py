"""
Musical analysis for Isan Traditional Music

This module analyzes musical characteristics of Thai traditional music
including tonal, rhythmic, timbral, and structural features.
"""

import os
import json
import numpy as np
from typing import Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MusicalAnalyzer:
    """
    Analyzer for musical characteristics of traditional Thai music.
    """
    
    def __init__(self, 
                 features_dir: str,
                 output_dir: str,
                 analysis_methods: List[str] = None):
        """
        Initialize the MusicalAnalyzer.
        
        Args:
            features_dir: Directory containing extracted features
            output_dir: Directory to save analysis results
            analysis_methods: List of analysis methods to apply
        """
        self.features_dir = features_dir
        self.output_dir = output_dir
        self.analysis_methods = analysis_methods or ['tonal', 'rhythmic', 'timbral']
        
        os.makedirs(output_dir, exist_ok=True)
    
    def analyze_batch(self) -> List[Dict[str, Any]]:
        """
        Analyze musical characteristics for all feature files.
        
        Returns:
            List of analysis results
        """
        results = []
        
        for root, dirs, files in os.walk(self.features_dir):
            for file in files:
                if file.endswith('_features.json'):
                    feature_path = os.path.join(root, file)
                    
                    try:
                        # Load features
                        with open(feature_path, 'r', encoding='utf-8') as f:
                            features = json.load(f)
                        
                        # Analyze musical characteristics
                        analysis = self._analyze_musical_characteristics(features)
                        
                        # Save analysis results
                        base_name = os.path.splitext(file)[0]
                        analysis_path = os.path.join(self.output_dir, f"{base_name}_analysis.json")
                        
                        with open(analysis_path, 'w', encoding='utf-8') as f:
                            json.dump(analysis, f, indent=2, ensure_ascii=False)
                        
                        results.append(analysis)
                        logger.info(f"Analyzed: {file}")
                        
                    except Exception as e:
                        logger.error(f"Error analyzing {file}: {e}")
        
        return results
    
    def _analyze_musical_characteristics(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze musical characteristics from extracted features.
        """
        analysis = {
            'file_info': features.get('file_info', {}),
            'instrument_type': features.get('custom_features', {}).get('instrument_type', 'unknown')
        }
        
        # Tonal analysis
        if 'tonal' in self.analysis_methods and 'chroma_features' in features:
            analysis['tonal_analysis'] = self._analyze_tonal_features(features['chroma_features'])
        
        # Rhythmic analysis
        if 'rhythmic' in self.analysis_methods and 'temporal_features' in features:
            analysis['rhythmic_analysis'] = self._analyze_rhythmic_features(features['temporal_features'])
        
        # Timbral analysis
        if 'timbral' in self.analysis_methods and 'spectral_features' in features:
            analysis['timbral_analysis'] = self._analyze_timbral_features(features['spectral_features'])
        
        # Instrument-specific analysis
        if 'custom_features' in features:
            analysis['instrument_analysis'] = features['custom_features'].get('custom_features', {})
        
        return analysis
    
    def _analyze_tonal_features(self, chroma_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze tonal characteristics using chroma features.
        """
        if 'chroma_stft' not in chroma_features:
            return {}
        
        chroma_mean = chroma_features['chroma_stft']['mean_notes']
        
        # Find dominant notes
        dominant_notes = np.argsort(chroma_mean)[-3:][::-1]  # Top 3 notes
        
        # Compute tonal complexity
        tonal_complexity = np.std(chroma_mean)
        
        # Estimate key (simplified)
        estimated_key = self._estimate_key(chroma_mean)
        
        return {
            'dominant_notes': dominant_notes.tolist(),
            'tonal_complexity': float(tonal_complexity),
            'estimated_key': estimated_key,
            'chroma_distribution': chroma_mean
        }
    
    def _analyze_rhythmic_features(self, temporal_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze rhythmic characteristics.
        """
        if 'tempo' not in temporal_features:
            return {}
        
        tempo = temporal_features['tempo']
        onset_strength = temporal_features.get('onset_strength', {})
        
        # Classify tempo
        if tempo < 60:
            tempo_class = 'very_slow'
        elif tempo < 90:
            tempo_class = 'slow'
        elif tempo < 120:
            tempo_class = 'moderate'
        elif tempo < 160:
            tempo_class = 'fast'
        else:
            tempo_class = 'very_fast'
        
        # Compute rhythmic complexity
        if onset_strength:
            rhythmic_complexity = onset_strength.get('std', 0.0)
            peak_onset = onset_strength.get('peak_value', 0.0)
        else:
            rhythmic_complexity = 0.0
            peak_onset = 0.0
        
        return {
            'tempo_bpm': float(tempo),
            'tempo_class': tempo_class,
            'rhythmic_complexity': float(rhythmic_complexity),
            'peak_onset_strength': float(peak_onset)
        }
    
    def _analyze_timbral_features(self, spectral_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze timbral characteristics.
        """
        if 'spectral_centroid' not in spectral_features:
            return {}
        
        centroid_mean = spectral_features['spectral_centroid']['mean']
        centroid_std = spectral_features['spectral_centroid']['std']
        
        spectral_rolloff = spectral_features.get('spectral_rolloff', {})
        rolloff_mean = spectral_rolloff.get('mean', 0.0)
        
        # Brightness (related to spectral centroid)
        brightness = centroid_mean / 1000  # Convert to kHz
        
        # Timbre complexity
        timbre_complexity = centroid_std
        
        # Spectral spread (related to rolloff)
        spectral_spread = rolloff_mean / 1000
        
        return {
            'brightness_khz': float(brightness),
            'timbre_complexity': float(timbre_complexity),
            'spectral_spread_khz': float(spectral_spread),
            'spectral_centroid_mean': float(centroid_mean),
            'spectral_centroid_std': float(centroid_std)
        }
    
    def _estimate_key(self, chroma_mean: List[float]) -> str:
        """
        Estimate musical key from chroma distribution (simplified).
        """
        # Find the note with maximum energy
        max_note_idx = np.argmax(chroma_mean)
        
        # Map to note names
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        estimated_note = note_names[max_note_idx]
        
        # Simple major/minor detection based on relative minor
        # This is a very simplified approach
        relative_minor_idx = (max_note_idx + 9) % 12
        if chroma_mean[relative_minor_idx] > chroma_mean[max_note_idx] * 0.7:
            return f"{estimated_note} minor"
        else:
            return f"{estimated_note} major"


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze musical characteristics')
    parser.add_argument('features_dir', help='Directory containing feature files')
    parser.add_argument('output_dir', help='Output directory for analysis results')
    parser.add_argument('--methods', nargs='+', 
                        default=['tonal', 'rhythmic', 'timbral'],
                        help='Analysis methods to apply')
    
    args = parser.parse_args()
    
    # Create analyzer
    analyzer = MusicalAnalyzer(
        features_dir=args.features_dir,
        output_dir=args.output_dir,
        analysis_methods=args.methods
    )
    
    # Run analysis
    results = analyzer.analyze_batch()
    
    print(f"Analyzed {len(results)} files")
    print(f"Results saved to: {args.output_dir}")


if __name__ == '__main__':
    main()