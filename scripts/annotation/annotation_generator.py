"""
Annotation generator for Isan Traditional Music Dataset

This module generates annotations for musical analysis including genre,
instrument, mood, and quality classifications.
"""

import os
import json
import numpy as np
from typing import Dict, Any, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnnotationGenerator:
    """
    Generates annotations for the music dataset including musical and technical classifications.
    """
    
    def __init__(self,
                 analysis_dir: str,
                 output_dir: str,
                 annotation_types: List[str] = None):
        """
        Initialize the AnnotationGenerator.
        
        Args:
            analysis_dir: Directory containing analysis results
            output_dir: Directory to save annotations
            annotation_types: Types of annotations to generate
        """
        self.analysis_dir = analysis_dir
        self.output_dir = output_dir
        self.annotation_types = annotation_types or ['genre', 'instrument', 'mood', 'quality']
        
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_batch(self, musical_results: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Generate annotations for all analyzed files.
        
        Args:
            musical_results: Optional pre-computed musical analysis results
            
        Returns:
            List of generated annotations
        """
        results = []
        
        # Load analysis results if not provided
        if musical_results is None:
            musical_results = self._load_analysis_results()
        
        for analysis in musical_results:
            try:
                # Generate annotations for this file
                annotations = self._generate_annotations(analysis)
                
                # Save annotations
                filename = analysis.get('file_info', {}).get('filename', 'unknown')
                base_name = os.path.splitext(filename)[0]
                annotation_path = os.path.join(self.output_dir, f"{base_name}_annotations.json")
                
                with open(annotation_path, 'w', encoding='utf-8') as f:
                    json.dump(annotations, f, indent=2, ensure_ascii=False)
                
                results.append(annotations)
                logger.info(f"Generated annotations: {filename}")
                
            except Exception as e:
                logger.error(f"Error generating annotations: {e}")
        
        return results
    
    def _load_analysis_results(self) -> List[Dict[str, Any]]:
        """
        Load musical analysis results from files.
        """
        results = []
        
        for root, dirs, files in os.walk(self.analysis_dir):
            for file in files:
                if file.endswith('_analysis.json'):
                    file_path = os.path.join(root, file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            analysis = json.load(f)
                        results.append(analysis)
                    except Exception as e:
                        logger.error(f"Error loading {file_path}: {e}")
        
        return results
    
    def _generate_annotations(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate annotations for a single analysis result.
        """
        annotations = {
            'file_info': analysis.get('file_info', {}),
            'instrument_type': analysis.get('instrument_type', 'unknown'),
            'timestamp': np.datetime64('now').astype(str)
        }
        
        # Genre annotation
        if 'genre' in self.annotation_types:
            annotations['genre'] = self._annotate_genre(analysis)
        
        # Instrument classification
        if 'instrument' in self.annotation_types:
            annotations['instrument'] = self._annotate_instrument(analysis)
        
        # Mood annotation
        if 'mood' in self.annotation_types:
            annotations['mood'] = self._annotate_mood(analysis)
        
        # Quality annotation
        if 'quality' in self.annotation_types:
            annotations['quality'] = self._annotate_quality(analysis)
        
        # Technical annotations
        annotations['technical'] = self._annotate_technical(analysis)
        
        return annotations
    
    def _annotate_genre(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Annotate genre based on musical analysis.
        """
        genre_info = {
            'primary_genre': 'traditional_thai',
            'subgenre': 'isan_traditional',
            'style': 'folk',
            'confidence': 0.9
        }
        
        # Refine based on instrument type
        instrument_type = analysis.get('instrument_type', 'unknown')
        if instrument_type == 'phin':
            genre_info['subgenre'] = 'phin_music'
            genre_info['style'] = 'string_ensemble'
        elif instrument_type == 'khaen':
            genre_info['subgenre'] = 'khaen_music'
            genre_info['style'] = 'wind_ensemble'
        
        # Refine based on tempo
        if 'rhythmic_analysis' in analysis:
            tempo = analysis['rhythmic_analysis'].get('tempo_bpm', 100)
            if tempo < 70:
                genre_info['tempo_category'] = 'slow_ballad'
            elif tempo < 120:
                genre_info['tempo_category'] = 'moderate_tempo'
            else:
                genre_info['tempo_category'] = 'fast_tempo'
        
        return genre_info
    
    def _annotate_instrument(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Annotate instrument information.
        """
        instrument_type = analysis.get('instrument_type', 'unknown')
        
        instrument_info = {
            'primary_instrument': instrument_type,
            'instrument_family': 'traditional_thai',
            'classification': 'traditional'
        }
        
        # Detailed instrument information
        if instrument_type == 'phin':
            instrument_info.update({
                'instrument_name': 'Phin',
                'description': '3-stringed lute from Northeastern Thailand',
                'origin': 'Isan region, Thailand',
                'tuning': 'variable_traditional',
                'playing_technique': 'plucked'
            })
        elif instrument_type == 'khaen':
            instrument_info.update({
                'instrument_name': 'Khaen',
                'description': '16-pipe bamboo mouth organ from Laos and Isan',
                'origin': 'Laos and Isan region, Thailand',
                'pipe_count': 16,
                'playing_technique': 'blown'
            })
        else:
            instrument_info.update({
                'instrument_name': 'unknown_traditional',
                'description': 'Unknown traditional Thai instrument',
                'origin': 'Thailand',
                'classification': 'unknown'
            })
        
        # Additional analysis-based features
        if 'timbral_analysis' in analysis:
            brightness = analysis['timbral_analysis'].get('brightness_khz', 0.0)
            instrument_info['brightness_category'] = 'bright' if brightness > 2.0 else 'mellow'
        
        return instrument_info
    
    def _annotate_mood(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Annotate mood and emotional characteristics.
        """
        mood_info = {
            'primary_mood': 'traditional',
            'emotional_quality': 'cultural',
            'cultural_context': 'ritual_ceremonial'
        }
        
        # Analyze based on musical features
        if 'rhythmic_analysis' in analysis:
            tempo = analysis['rhythmic_analysis'].get('tempo_bpm', 100)
            rhythmic_complexity = analysis['rhythmic_analysis'].get('rhythmic_complexity', 0.0)
            
            if tempo < 80:
                mood_info['energy_level'] = 'calm'
                mood_info['mood_category'] = 'contemplative'
            elif tempo < 120:
                mood_info['energy_level'] = 'moderate'
                mood_info['mood_category'] = 'balanced'
            else:
                mood_info['energy_level'] = 'energetic'
                mood_info['mood_category'] = 'celebratory'
        
        # Analyze based on timbral features
        if 'timbral_analysis' in analysis:
            brightness = analysis['timbral_analysis'].get('brightness_khz', 0.0)
            timbre_complexity = analysis['timbral_analysis'].get('timbre_complexity', 0.0)
            
            if brightness < 1.0:
                mood_info['timbre_mood'] = 'warm'
            elif brightness < 2.0:
                mood_info['timbre_mood'] = 'bright'
            else:
                mood_info['timbre_mood'] = 'brilliant'
        
        return mood_info
    
    def _annotate_quality(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Annotate audio quality and recording characteristics.
        """
        quality_info = {
            'recording_quality': 'traditional',
            'preservation_status': 'cultural_heritage',
            'authenticity_level': 'high'
        }
        
        # Analyze based on spectral features
        if 'spectral_features' in analysis:
            spectral_features = analysis['spectral_features']
            
            # Check for recording artifacts
            if 'spectral_flatness' in spectral_features:
                flatness = spectral_features['spectral_flatness']['mean']
                if flatness > 0.5:
                    quality_info['noise_level'] = 'moderate'
                else:
                    quality_info['noise_level'] = 'low'
        
        # Analyze based on technical characteristics
        if 'temporal_analysis' in analysis:
            rms_analysis = analysis['temporal_analysis'].get('rms_energy', {})
            if 'std' in rms_analysis:
                rms_variance = rms_analysis['std']
                if rms_variance > 0.1:
                    quality_info['dynamic_quality'] = 'expressive'
                else:
                    quality_info['dynamic_quality'] = 'stable'
        
        return quality_info
    
    def _annotate_technical(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Annotate technical characteristics.
        """
        technical_info = {
            'analysis_completeness': 'full',
            'feature_extraction_date': np.datetime64('now').astype(str),
            'annotation_version': '1.0.0'
        }
        
        # Add file information
        if 'file_info' in analysis:
            file_info = analysis['file_info']
            technical_info.update({
                'duration': file_info.get('duration', 0.0),
                'sample_rate': file_info.get('sample_rate', 0),
                'file_size_mb': file_info.get('file_size_mb', 0.0)
            })
        
        return technical_info


def main():
    """
    Main function for command-line usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate annotations for music dataset')
    parser.add_argument('analysis_dir', help='Directory containing analysis results')
    parser.add_argument('output_dir', help='Output directory for annotations')
    parser.add_argument('--types', nargs='+',
                        default=['genre', 'instrument', 'mood', 'quality'],
                        help='Types of annotations to generate')
    
    args = parser.parse_args()
    
    # Create generator
    generator = AnnotationGenerator(
        analysis_dir=args.analysis_dir,
        output_dir=args.output_dir,
        annotation_types=args.types
    )
    
    # Generate annotations
    results = generator.generate_batch()
    
    print(f"Generated annotations for {len(results)} files")
    print(f"Results saved to: {args.output_dir}")


if __name__ == '__main__':
    main()