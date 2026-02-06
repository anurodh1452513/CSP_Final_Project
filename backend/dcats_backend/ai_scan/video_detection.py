"""
Video AI Detection Module
Implements frame-based analysis with temporal consistency checks
"""

import os
import logging
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

# Optional OpenCV import with fallback
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    cv2 = None
    CV2_AVAILABLE = False
    logger.warning("OpenCV not available - video detection will be limited")

try:
    from PIL import Image
    import numpy as np
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

from .math_utils import safe_float, clamp01, build_universal_verdict  # Pure mathematical helpers only
from .constants import AUTHENTIC, AI_GENERATED, FORENSIC_ENGINE_VERSION


def extract_frames(video_path, max_frames=15, interval_seconds=2):
    """
    Extract frames from video at regular intervals.
    
    Args:
        video_path: Path to video file
        max_frames: Maximum number of frames to extract
        interval_seconds: Seconds between frame extractions
        
    Returns:
        list: List of frame image paths
    """
    if not CV2_AVAILABLE:
        return []
    
    try:
        if cv2 is None:
            return []
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            logger.error(f"Could not open video: {video_path}")
            return []
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if fps == 0 or total_frames == 0:
            logger.error("Invalid video properties")
            cap.release()
            return []
        
        # Calculate frame interval
        frame_interval = int(fps * interval_seconds)
        
        frames = []
        frame_count = 0
        extracted_count = 0
        
        # Create temp directory for frames
        temp_dir = tempfile.mkdtemp(prefix="dcats_video_")
        
        while cap.isOpened() and extracted_count < max_frames:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Extract frame at intervals
            if frame_count % frame_interval == 0:
                frame_path = os.path.join(temp_dir, f"frame_{extracted_count:04d}.jpg")
                cv2.imwrite(frame_path, frame)
                frames.append(frame_path)
                extracted_count += 1
            
            frame_count += 1
        
        cap.release()
        
        logger.info(f"Extracted {len(frames)} frames from video")
        return frames
        
    except Exception as e:
        logger.error(f"Frame extraction error: {e}")
        return []


def analyze_video_frames(video_path):
    """
    Analyze video by checking multiple frames for AI signatures.
    
    Args:
        video_path: Path to video file
        
    Returns:
        dict: Analysis results with AI score and details
    """
    if not CV2_AVAILABLE:
        return {
            "success": False,
            "error": "OpenCV not installed - cannot analyze video",
            "ai_score": 0,
            "note": "Install opencv-python to enable video detection"
        }
    
    try:
        # Import image detector
        from .ai_detection_v3 import detect_ai_generated_comprehensive
        
        # Extract frames
        frames = extract_frames(video_path, max_frames=15)
        
        if len(frames) < 3:
            return {
                "success": False,
                "error": "Insufficient frames extracted",
                "ai_score": 20,
                "reason": "Video too short or corrupted"
            }
        
        # Analyze each frame
        frame_results = []
        ai_frame_count = 0
        rgb_correlations = []
        noise_levels = []
        
        for frame_path in frames:
            try:
                result = detect_ai_generated_comprehensive(frame_path)
                score = result.get("ai_score", 0)
                frame_results.append(score)
                
                # Collect detailed metrics for temporal analysis
                if "rgb_correlation" in result:
                    rgb_correlations.append(result["rgb_correlation"])
                if "noise_level" in result:
                    noise_levels.append(result["noise_level"])
                
                # Count frames with high AI scores
                if score >= 85:
                    ai_frame_count += 1
                    
            except Exception as e:
                logger.warning(f"Frame analysis failed: {e}")
                continue
        
        # Clean up temp frames
        for frame_path in frames:
            try:
                os.remove(frame_path)
                # Remove temp directory if empty
                temp_dir = os.path.dirname(frame_path)
                if os.path.exists(temp_dir) and not os.listdir(temp_dir):
                    os.rmdir(temp_dir)
            except Exception as e:
                logger.warning(f"Cleanup error: {e}")
        
        if not frame_results:
            return {
                "success": False,
                "error": "No frames could be analyzed",
                "ai_score": 20
            }
        
        # 🏷️ STEP 3: BUILD CALIBRATED VERDICT (AUTHORITATIVE FIX)
        
        # Signals for fusion
        avg_score = sum(frame_results) / len(frame_results) if frame_results else 0.0
        score_variance = np.var(frame_results) if len(frame_results) > 1 else 0.0
        ai_consensus = ai_frame_count / len(frame_results) if frame_results else 0.0
        
        # Map avg_score to 0.0-1.0
        ai_signal_avg = clamp01(avg_score / 100.0)
        ai_signal_consensus = clamp01(ai_consensus)
        # Temporal consistency as a signal (inverse variance)
        temporal_signal = clamp01(1.0 - (score_variance / 50.0)) if score_variance < 50 else 0.0
        
        signals = [ai_signal_avg, ai_signal_consensus, temporal_signal]
        
        # Calculate universal verdict
        final_result = build_universal_verdict(
            signals=signals,
            has_provenance=False, # Video provenance requires separate logic
            is_recompressed=True # Videos are almost always compressed
        )
        
        verdict_reason = final_result.get("policy_explanation", "Standard video forensic analysis.")
        
        return {
            "success": True,
            "ai_score": final_result["confidence"] * 100.0,
            "verdict": final_result["verdict"],
            "explanation": verdict_reason,
            "classification": final_result["verdict"],
            "confidence": final_result["confidence"],
            "ai_mean": final_result["ai_mean"],
            "ai_variance": final_result["ai_variance"],
            "camera_proven": final_result["proven"],
            "authentic_blockers": final_result.get("authenticity_blockers", ["Video provenance unverifiable"]),
            "forensic_engine_version": FORENSIC_ENGINE_VERSION,
            "frames_analyzed": len(frame_results),
            "ai_frame_count": ai_frame_count,
            "ai_consensus": round(ai_consensus, 2),
            "temporal_metrics": {
                "score_variance": round(score_variance, 2),
                "consistency": "high" if score_variance < 5 else "moderate" if score_variance < 15 else "low"
            },
            "method": "frame_consensus_analysis_with_temporal_consistency",
            "forensic_verdict": final_result.get("forensic_verdict"),
            "contextual_attribution": final_result.get("contextual_attribution")
        }
        
    except Exception as e:
        logger.error(f"Video analysis error: {e}")
        return {
            "success": False,
            "error": str(e),
            "ai_score": 0
        }


def detect_video_ai(video_path):
    """
    Main entry point for video AI detection.
    
    Args:
        video_path: Path to video file
        
    Returns:
        dict: Complete detection results
    """
    if not os.path.exists(video_path):
        return {
            "success": False,
            "error": "Video file not found",
            "ai_score": 0
        }
    
    # Check file size (skip very large files)
    file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
    if file_size_mb > 500:  # 500MB limit
        return {
            "success": False,
            "error": "Video file too large (>500MB)",
            "ai_score": 0,
            "note": "Large video analysis not supported in this version"
        }
    
    return analyze_video_frames(video_path)



