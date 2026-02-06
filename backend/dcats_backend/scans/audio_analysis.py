"""
Audio Analysis Module for Deepfake Detection

Implements audio feature extraction and voice cloning detection:
- Spectral analysis (MFCC, spectral centroid, etc.)
- Voice consistency checks
- Audio artifact detection
- Deepfake markers
"""

import numpy as np
import warnings
import logging
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class AudioAnalyzer:
    """Analyze audio files for deepfake detection"""
    
    def __init__(self):
        self.sample_rate = 22050  # Standard sample rate
    
    def extract_features(self, audio_path):
        """
        Extract audio features for analysis
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            dict: Audio features
        """
        try:
            import librosa
            import soundfile as sf
            
            # Load audio file
            y, sr = librosa.load(audio_path, sr=self.sample_rate)
            
            # Extract features
            features = {}
            
            # 1. MFCC (Mel-frequency cepstral coefficients)
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = float(np.mean(mfcc))
            features['mfcc_std'] = float(np.std(mfcc))
            
            # 2. Spectral Centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            features['spectral_centroid_mean'] = float(np.mean(spectral_centroids))
            features['spectral_centroid_std'] = float(np.std(spectral_centroids))
            
            # 3. Zero Crossing Rate
            zcr = librosa.feature.zero_crossing_rate(y)
            features['zero_crossing_rate'] = float(np.mean(zcr))
            
            # 4. Spectral Rolloff
            rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
            features['spectral_rolloff_mean'] = float(np.mean(rolloff))
            
            # 5. Chroma Features
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            features['chroma_mean'] = float(np.mean(chroma))
            
            # 6. RMS Energy
            rms = librosa.feature.rms(y=y)[0]
            features['rms_energy_mean'] = float(np.mean(rms))
            features['rms_energy_std'] = float(np.std(rms))
            
            # 7. Tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            features['tempo'] = float(tempo)
            
            # 8. Duration
            features['duration'] = float(librosa.get_duration(y=y, sr=sr))
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting audio features: {e}")
            return None
    
    def detect_deepfake(self, audio_path):
        """
        Detect potential audio deepfake/voice cloning
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            dict: Detection results with score and indicators
        """
        try:
            features = self.extract_features(audio_path)
            
            if not features:
                return {
                    'score': 0.0,
                    'indicators': ['Unable to extract audio features'],
                    'confidence': 'low'
                }
            
            # Deepfake detection heuristics
            indicators = []
            suspicion_score = 0.0
            
            # 1. Check for unnatural spectral characteristics
            if features['spectral_centroid_std'] < 200:
                indicators.append("Unusually consistent spectral centroid (synthetic voice marker)")
                suspicion_score += 0.2
            
            # 2. Check for abnormal MFCC patterns
            if features['mfcc_std'] < 5:
                indicators.append("Low MFCC variance (possible AI-generated audio)")
                suspicion_score += 0.15
            
            # 3. Check for unnatural energy distribution
            if features['rms_energy_std'] < 0.01:
                indicators.append("Unnaturally stable energy levels")
                suspicion_score += 0.15
            
            # 4. Check zero crossing rate
            if features['zero_crossing_rate'] > 0.3 or features['zero_crossing_rate'] < 0.05:
                indicators.append("Abnormal zero crossing rate")
                suspicion_score += 0.1
            
            # 5. Check for clipping or artifacts
            if features['rms_energy_mean'] > 0.9:
                indicators.append("Possible audio clipping detected")
                suspicion_score += 0.1
            
            # 6. Duration check (very short clips are suspicious)
            if features['duration'] < 2.0:
                indicators.append("Very short audio clip (common in deepfakes)")
                suspicion_score += 0.1
            
            # Normalize score
            suspicion_score = min(suspicion_score, 1.0)
            
            # Determine confidence
            if suspicion_score > 0.7:
                confidence = 'high'
            elif suspicion_score > 0.4:
                confidence = 'medium'
            else:
                confidence = 'low'
            
            # Add positive indicators if score is low
            if suspicion_score < 0.3:
                indicators.append("Natural voice characteristics detected")
                indicators.append("Consistent with authentic human speech")
            
            return {
                'score': round(suspicion_score, 3),
                'indicators': indicators,
                'confidence': confidence,
                'features': features
            }
            
        except Exception as e:
            return {
                'score': 0.0,
                'indicators': [f'Audio analysis error: {str(e)}'],
                'confidence': 'error'
            }
    
    def analyze_voice_consistency(self, audio_path):
        """
        Analyze voice consistency throughout the audio
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            dict: Consistency analysis
        """
        try:
            import librosa
            
            y, sr = librosa.load(audio_path, sr=self.sample_rate)
            
            # Split audio into segments
            segment_length = int(sr * 2)  # 2-second segments
            num_segments = int(len(y) // segment_length)
            
            if num_segments < 2:
                return {
                    'consistent': True,
                    'variance': 0.0,
                    'message': 'Audio too short for consistency analysis'
                }
            
            # Extract MFCC for each segment
            segment_mfccs = []
            for i in range(num_segments):
                start = int(i * segment_length)
                end = int(start + segment_length)
                segment = y[start:end]
                
                mfcc = librosa.feature.mfcc(y=segment, sr=sr, n_mfcc=13)
                segment_mfccs.append(np.mean(mfcc, axis=1))
            
            # Calculate variance between segments
            segment_mfccs = np.array(segment_mfccs)
            variance = float(np.std(segment_mfccs))
            
            # High variance suggests inconsistent voice (possible splicing/editing)
            consistent = variance < 10.0
            
            return {
                'consistent': consistent,
                'variance': round(variance, 3),
                'num_segments': num_segments,
                'message': 'Voice consistent throughout' if consistent else 'Voice inconsistencies detected'
            }
            
        except Exception as e:
            return {
                'consistent': True,
                'variance': 0.0,
                'message': f'Consistency analysis error: {str(e)}'
            }


def analyze_audio_file(file_path):
    """
    Comprehensive audio analysis wrapper
    
    Args:
        file_path: Path to audio file
        
    Returns:
        dict: Complete analysis results
    """
    analyzer = AudioAnalyzer()
    
    # Run deepfake detection
    deepfake_results = analyzer.detect_deepfake(file_path)
    
    # Run consistency analysis
    consistency_results = analyzer.analyze_voice_consistency(file_path)
    
    return {
        'status': 'success',
        'deepfake_detection': deepfake_results,
        'voice_consistency': consistency_results,
        'overall_score': deepfake_results['score'],
        'message': 'Audio analysis complete'
    }



