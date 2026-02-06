"""
Audio AI Detection Module
Implements spectral analysis for AI-generated audio detection
"""

import os
import logging
import numpy as np
from pathlib import Path
from .math_utils import safe_float, clamp01, build_universal_verdict  # Pure mathematical helpers only
from .constants import AUTHENTIC, AI_GENERATED

logger = logging.getLogger(__name__)

# Optional audio libraries
try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    librosa = None
    LIBROSA_AVAILABLE = False
    logger.warning("librosa not available - audio detection will be limited")

try:
    from scipy import signal
    from scipy.stats import entropy
    SCIPY_AVAILABLE = True
except ImportError:
    signal = None
    entropy = None
    SCIPY_AVAILABLE = False
    logger.warning("scipy not available - audio analysis will be limited")


def analyze_spectral_smoothness(audio_path):
    """
    Analyze spectral smoothness - AI audio tends to be overly smooth.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        dict: Spectral analysis results
    """
    if not LIBROSA_AVAILABLE:
        return {"error": "librosa not installed"}
    
    try:
        # Load audio file
        if librosa is None:
            return {"error": "librosa not available"}
        y, sr = librosa.load(audio_path, duration=30)  # First 30 seconds
        
        # Compute spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        
        # Calculate variance (AI audio has low variance)
        centroid_variance = np.var(spectral_centroids)
        rolloff_variance = np.var(spectral_rolloff)
        bandwidth_variance = np.var(spectral_bandwidth)
        
        # Average variance (normalized)
        avg_variance = (centroid_variance + rolloff_variance + bandwidth_variance) / 3
        
        # Smoothness score (lower variance = higher smoothness = more AI-like)
        smoothness = 1 / (1 + avg_variance / 1000000)  # Normalize to 0-1
        
        return {
            "smoothness": smoothness,
            "centroid_variance": float(centroid_variance),
            "rolloff_variance": float(rolloff_variance),
            "bandwidth_variance": float(bandwidth_variance)
        }
        
    except Exception as e:
        logger.error(f"Spectral analysis error: {e}")
        return {"error": str(e)}


def analyze_temporal_consistency(audio_path):
    """
    Analyze temporal consistency - AI audio tends to be too consistent.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        dict: Temporal analysis results
    """
    if not LIBROSA_AVAILABLE:
        return {"error": "librosa not installed"}
    
    try:
        # Load audio
        if librosa is None:
            return {"error": "librosa not available"}
        y, sr = librosa.load(audio_path, duration=30)
        
        # Compute RMS energy over time
        rms = librosa.feature.rms(y=y)[0]
        
        # Calculate consistency (low std = high consistency = AI-like)
        rms_std = np.std(rms)
        rms_mean = np.mean(rms)
        
        # Coefficient of variation
        cv = rms_std / rms_mean if rms_mean > 0 else 0
        
        # Consistency score (lower CV = more consistent = more AI-like)
        consistency = 1 / (1 + cv * 10)
        
        return {
            "consistency": consistency,
            "rms_std": float(rms_std),
            "rms_mean": float(rms_mean),
            "coefficient_variation": float(cv)
        }
        
    except Exception as e:
        logger.error(f"Temporal analysis error: {e}")
        return {"error": str(e)}


def analyze_noise_floor(audio_path):
    """
    Analyze noise floor - AI audio often lacks natural noise.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        dict: Noise analysis results
    """
    if not LIBROSA_AVAILABLE:
        return {"error": "librosa not installed"}
    
    try:
        # Load audio
        if librosa is None:
            return {"error": "librosa not available"}
        y, sr = librosa.load(audio_path, duration=30)
        
        # Find quietest sections (potential noise floor)
        frame_length = 2048
        hop_length = 512
        
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
        
        # Get bottom 10% of RMS values (noise floor)
        noise_threshold = np.percentile(rms, 10)
        noise_frames = rms[rms <= noise_threshold]
        
        noise_level = 0.0  # Initialize
        if len(noise_frames) > 0:
            noise_level = np.mean(noise_frames)
            
            # Very low noise = AI generated (score closer to 1)
            # Natural recordings have more background noise
            if noise_level < 0.001:
                noise_score = 0.9  # Very AI-like
            elif noise_level < 0.01:
                noise_score = 0.6
            else:
                noise_score = 0.2  # More natural
        else:
            noise_score = 0.5
        
        return {
            "noise_score": noise_score,
            "noise_level": float(noise_level),
            "noise_frames_count": len(noise_frames)
        }
        
    except Exception as e:
        logger.error(f"Noise analysis error: {e}")
        return {"error": str(e)}


def analyze_frequency_distribution(audio_path):
    """
    Analyze frequency distribution - AI audio can have unnatural distribution.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        dict: Frequency distribution results
    """
    if not LIBROSA_AVAILABLE or not SCIPY_AVAILABLE:
        return {"error": "Required libraries not installed"}
    
    try:
        # Load audio
        if librosa is None:
            return {"error": "librosa not available"}
        y, sr = librosa.load(audio_path, duration=30)
        
        # Compute mel spectrogram
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Calculate entropy across frequency bands
        # Higher entropy = more natural variation
        freq_entropy = []
        for freq_band in mel_spec_db:
            if len(freq_band) > 0:
                # Normalize to probability distribution
                prob_dist = np.abs(freq_band) / np.sum(np.abs(freq_band))
                if entropy is not None:
                    band_entropy = entropy(prob_dist)
                    freq_entropy.append(band_entropy)
        
        avg_entropy = np.mean(freq_entropy) if freq_entropy else 0
        
        # Low entropy = more predictable = more AI-like
        if avg_entropy < 3.0:
            entropy_score = 0.8  # AI-like
        elif avg_entropy < 4.0:
            entropy_score = 0.5
        else:
            entropy_score = 0.2  # More natural
        
        return {
            "entropy_score": entropy_score,
            "avg_entropy": float(avg_entropy),
            "entropy_distribution": [float(e) for e in freq_entropy[:10]]  # First 10 bands
        }
        
    except Exception as e:
        logger.error(f"Frequency analysis error: {e}")
        return {"error": str(e)}


def detect_audio_ai(audio_path):
    """
    Main entry point for audio AI detection.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        dict: Complete detection results
    """
    if not os.path.exists(audio_path):
        return {
            "success": False,
            "error": "Audio file not found",
            "ai_score": 0
        }
    
    if not LIBROSA_AVAILABLE:
        return {
            "success": False,
            "error": "librosa not installed - cannot analyze audio",
            "ai_score": 0,
            "note": "Install librosa to enable audio detection"
        }
    
    # Check file size
    file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
    if file_size_mb > 100:  # 100MB limit
        return {
            "success": False,
            "error": "Audio file too large (>100MB)",
            "ai_score": 0
        }
    
    try:
        # Run all analyses
        spectral_result = analyze_spectral_smoothness(audio_path)
        temporal_result = analyze_temporal_consistency(audio_path)
        noise_result = analyze_noise_floor(audio_path)
        freq_result = analyze_frequency_distribution(audio_path)
        
        # Check for errors
        if any("error" in r for r in [spectral_result, temporal_result, noise_result, freq_result]):
            return {
                "success": False,
                "error": "Audio analysis failed",
                "ai_score": 0
            }
        
        # 🏷️ STEP 3: BUILD CALIBRATED VERDICT (AUTHORITATIVE FIX)
        
        # Signals for fusion (normalized 0-1, High = AI)
        sig_spectral = clamp01(float(spectral_result.get("smoothness", 0)))
        sig_temporal = clamp01(float(temporal_result.get("consistency", 0)))
        sig_noise = clamp01(float(noise_result.get("noise_score", 0)))
        sig_freq = clamp01(float(freq_result.get("entropy_score", 0)))
        
        signals = [sig_spectral, sig_temporal, sig_noise, sig_freq]

        # Calculate universal verdict
        # For audio, we assume screenshot/recompressed logic applies to forwarding
        final_result = build_universal_verdict(
            signals=signals,
            has_provenance=False, # Audio mic proof requires separate logic
            is_recompressed=True # WhatsApp/Social audio is always recompressed
        )

        confidence_factors = {
            "spectral_smoothness": sig_spectral,
            "temporal_consistency": sig_temporal,
            "noise_floor": sig_noise,
            "frequency_entropy": sig_freq
        }

        return {
            "success": True,
            "ai_score": final_result["confidence"] * 100.0,
            "verdict": final_result["verdict"],
            "classification": final_result["verdict"],
            "confidence": final_result["confidence"],
            "ai_mean": final_result["ai_mean"],
            "ai_variance": final_result["ai_variance"],
            "camera_proven": final_result["proven"],
            "authentic_blockers": final_result.get("authenticity_blockers", ["Audio provenance (mic signature) missing"]),
            "forensic_engine_version": final_result.get("forensic_engine_version"),
            "spectral_analysis": spectral_result,
            "temporal_analysis": temporal_result,
            "noise_analysis": noise_result,
            "frequency_analysis": freq_result,
            "confidence_factors": confidence_factors,
            "method": "spectral_temporal_analysis",
            "forensic_verdict": final_result.get("forensic_verdict"),
            "contextual_attribution": final_result.get("contextual_attribution")
        }
        
    except Exception as e:
        logger.error(f"Audio detection error: {e}")
        return {
            "success": False,
            "error": str(e),
            "ai_score": 0
        }



