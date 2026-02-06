import os
import uuid
import logging
import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from scans.models import Scan
from .services import scan_file_with_signals, is_supported_file
# Removed: enhanced_services import - was using parallel verdict engines
from .verdict_integration import decide_verdict_from_scan, update_scan_with_verdict
from dcats_backend.serializers import VerdictSerializer
from .forensic_models import Verdict

# Try to import get_metadata_local, but don't fail if api module is not available
try:
    import sys
    import os
    backend_path = os.path.join(os.path.dirname(__file__), '..', '..')
    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)
    from api.forensics import get_metadata_local
except (ImportError, ModuleNotFoundError):
    # Fallback function if api module not found
    def get_metadata_local(filepath):
        return {}

logger = logging.getLogger(__name__)

# Temporary upload folder
UPLOAD_DIR = os.path.join(settings.MEDIA_ROOT, "temp_scans")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def normalize_metadata_for_frontend(metadata, result=None, fingerprint=None):
    """
    Normalizes metadata keys for the frontend expected format.
    Ensures both original keys and uppercase/spaced keys are present.
    """
    if metadata is None:
        metadata = {}
    
    normalized = dict(metadata)
    
    # Add File forensics if provided
    if result:
        file_hash = result.get("file_hash")
        if file_hash:
            normalized["FILE HASH SHA256"] = file_hash
            normalized["SHA256 Hash"] = file_hash
            normalized["file_hash_sha256"] = file_hash
            normalized["file_hash"] = file_hash

    # Add Perceptual Hashes if provided
    if fingerprint:
        phash = fingerprint.get("phash")
        ahash = fingerprint.get("ahash")
        dhash = fingerprint.get("dhash")
        
        if phash:
            normalized["PERCEPTUAL HASH PHASH"] = phash
            normalized["PHash"] = phash
            normalized["phash"] = phash
            normalized["perceptual_hash_phash"] = phash
            
        if ahash:
            normalized["PERCEPTUAL HASH AHASH"] = ahash
            normalized["AHash"] = ahash
            normalized["ahash"] = ahash
            normalized["perceptual_hash_ahash"] = ahash
            
        if dhash:
            normalized["PERCEPTUAL HASH DHASH"] = dhash
            normalized["DHash"] = dhash
            normalized["dhash"] = dhash
            normalized["perceptual_hash_dhash"] = dhash

    # Map common ExifTool keys to frontend expected uppercase keys
    key_mappings = {
        "FileCreateDate": ["FILECREATEDATE", "File Created"],
        "CreateDate": ["FILECREATEDATE", "Creation Date"],
        "FileModifyDate": ["FILEMODIFYDATE", "File Modified"],
        "ModifyDate": ["FILEMODIFYDATE", "Modified Date"],
        "DateTimeOriginal": ["DateTimeOriginal", "Date/Time Original", "Forensic Timestamp"],
        "FileSize": ["FileSize", "File Size"],
        "FileType": ["FileType", "File Type"],
        "ImageSize": ["Image Dimensions", "ImageSize", "Resolution"],
        "Megapixels": ["Megapixels"],
        "Make": ["Make", "Camera Make"],
        "Model": ["Model", "Camera Model"],
        "Software": ["Software", "Processing Software"],
        "GPSLatitude": ["GPSLatitude", "GPS Latitude", "Latitude"],
        "GPSLongitude": ["GPSLongitude", "GPS Longitude", "Longitude"],
        "GPSAltitude": ["GPSAltitude", "GPS Altitude", "Altitude"],
        "GPSPosition": ["GPSPosition", "GPS Location"],
        "OffsetTime": ["TimeZone", "Time Zone"],
        "OffsetTimeOriginal": ["TimeZoneOriginal", "Original Time Zone"],
        "ExifByteOrder": ["EXIF Byte Order"],
        "ColorSpace": ["Color Space"],
        "Orientation": ["Orientation"],
        "XResolution": ["X Resolution"],
        "YResolution": ["Y Resolution"],
        "ResolutionUnit": ["Resolution Unit"],
    }

    for src_key, target_keys in key_mappings.items():
        val = metadata.get(src_key)
        if val:
            for t_key in target_keys:
                normalized[t_key] = val

    # Final pass: Ensure common boolean markers are present
    boolean_markers = [
        "has_bayer_pattern", "has_sensor_noise", "has_camera_pipeline", 
        "has_diffusion_artifacts", "is_screenshot"
    ]
    for marker in boolean_markers:
        if marker in metadata:
            val = metadata[marker]
            normalized[marker.upper().replace("_", " ")] = val
            normalized[marker.upper().replace("_", "")] = val
            normalized[marker] = val
        elif marker.upper().replace("_", " ") not in normalized:
            # Explicitly set to false if missing but expected
            normalized[marker.upper().replace("_", " ")] = False

    # Add Consistency Checks
    inconsistencies = []
    
    # 1. Timestamp Mismatch (EXIF vs File)
    dto = metadata.get("DateTimeOriginal")
    fmd = metadata.get("FileModifyDate")
    if dto and fmd:
        try:
            dto_base = dto.split(" ")[0].replace(":", "-")
            fmd_base = fmd.split(" ")[0].replace(":", "-")
            if dto_base != fmd_base:
                inconsistencies.append(f"Timestamp Mismatch: EXIF original date ({dto_base}) differs from file modification date ({fmd_base}).")
        except:
            pass

    # 2. Software Indicators
    software = str(metadata.get("Software", "")).lower()
    editing_tools = ["photoshop", "gimp", "snapseed", "canva", "lightroom"]
    has_editing_tool = any(tool in software for tool in editing_tools)
    
    make = metadata.get("Make")
    model = metadata.get("Model")
    if has_editing_tool and (make or model):
        inconsistencies.append(f"Processing Evidence: Hardware metadata ({make} {model}) present alongside processing software ({metadata.get('Software')}). Possible post-capture manipulation.")

    if inconsistencies:
        normalized["FORENSIC_INCONSISTENCIES"] = inconsistencies
        normalized["METADATA_TAMPER_FLAG"] = True
    else:
        normalized["METADATA_TAMPER_FLAG"] = False

    return normalized

# 1️⃣ Updated views.py (Function-based view matching the multi-signal template)

from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, AllowAny

# 1️⃣ Updated views.py (Function-based view matching the multi-signal template)

@api_view(['POST'])
@permission_classes([AllowAny]) # Determine auth inside view
@parser_classes([MultiPartParser, FormParser])
def upload_and_scan(request):
    """
    POST endpoint to upload a file and scan it for AI detection.
    Integrates tutor's 6-scenario verdict framework.
    
    Returns JSON with:
        - ai_score
        - verdict (from tutor's framework)
        - color (red/green only - binary system)
        - reason
        - scenario (A1-A4, R1-R2)
        - confidence
        - indicators
        - signals
        - classification
        - scan_id
    """
    # DRF handles method check
    
    file = request.FILES.get("file") or request.FILES.get("files")
    if not file:
        return JsonResponse({"error": "No file uploaded"}, status=400)

    # Save file temporarily
    filename = f"{uuid.uuid4().hex}_{file.name}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        for chunk in file.chunks():
            f.write(chunk)

    try:
        # 1. Run multi-signal AI scan workflow
        result = scan_file_with_signals(filepath, strict=False)

        # 2. Get metadata for verdict engine
        try:
            metadata_str = get_metadata_local(filepath)
        except Exception as e:
            logger.warning(f"Failed to get metadata: {e}")
            metadata_str = ""

        # 3. Prepare scan data for verdict engine
        # Extract metadata from evidence_basis (populated by V3 engine) and merge with exif_metadata (raw ExifTool data)
        metadata_dict = result.get("evidence_basis", {}).get("metadata", {}) or {}
        exif_metadata = result.get("exif_metadata", {}) or {}
        
        # Merge exif_metadata into metadata_dict for GPS/Software/etc fields
        # exif_metadata contains raw ExifTool output, so it has GPSLatitude, GPSLongitude, Software, etc.
        if exif_metadata and not metadata_dict:
            metadata_dict = exif_metadata
        elif exif_metadata:
            # Merge: prefer values from evidence_basis but fill gaps from exif_metadata
            for key in exif_metadata:
                if key not in metadata_dict or not metadata_dict[key]:
                    metadata_dict[key] = exif_metadata[key]
        
        scan_data_for_verdict = {
            "ai_score": result.get("ai_score", 0.0),
            "neural_confidence": result.get("ai_score", 0.0) / 100.0,  # Convert percentage to decimal (0.99% -> 0.0099)
            "file_path": filepath,
            "metadata": metadata_dict,
            "metadata_str": metadata_str,
            "is_screenshot": result.get("is_screenshot", False)
        }

        # 4. Get verdict from 6-scenario framework
        verdict_result = decide_verdict_from_scan(scan_data_for_verdict)
        
        # 4.5 Extract perceptual hash lock status (if hash matching occurred)
        is_hash_locked = verdict_result.get("locked", False)
        hash_match_occurred = verdict_result.get("hash_match", False)
        matched_scan_id = verdict_result.get("matched_scan_id")
        hash_confidence = verdict_result.get("hash_confidence")
        hash_distances = verdict_result.get("hash_distances", {})
        should_lock_verdict = verdict_result.get("verdict_locked", False)
        fingerprint = verdict_result.get("fingerprint")

        # 5. Build forensic evidence for interpretation layers
        try:
            from .forensic_verdict_model import build_forensic_evidence, make_forensic_verdict
            
            forensic_evidence = build_forensic_evidence({
                "neural_diffusion": any([
                    result.get("has_diffusion_artifacts", False),
                    verdict_result.get("forensic_markers", {}).get("has_diffusion_artifacts", False)
                ]),
                "neural_texture": result.get("ai_score", 0.0) / 100.0 > 0.5,  # Convert percentage to decimal for comparison
                "neural_confidence": result.get("ai_score", 0.0) / 100.0,  # Convert percentage to decimal
                "has_exif": result.get("metadata", {}).get("has_exif", False),
                "camera_model": result.get("metadata", {}).get("camera_model"),
                "software": result.get("metadata", {}).get("software"),
                "has_gps": result.get("metadata", {}).get("has_gps", False),
                "has_c2pa": result.get("has_c2pa", False),
                "c2pa_ai_claim": result.get("c2pa_ai_claim", False),
                "bayer_pattern": verdict_result.get("forensic_markers", {}).get("has_bayer_pattern", False),
                "prnu_noise": verdict_result.get("forensic_markers", {}).get("has_sensor_noise", False),
                "crypto_signature": verdict_result.get("forensic_markers", {}).get("has_camera_pipeline", False),
                "is_screenshot": result.get("is_screenshot", False),
                "platform_reencoded": verdict_result.get("platform_detected") is not None,
                "source_platform": verdict_result.get("platform_detected"),
                "recompression_detected": result.get("is_screenshot", False)
            })
            
            # Get complete forensic verdict with interpretation layers
            forensic_verdict = make_forensic_verdict(forensic_evidence)
        except Exception as e:
            logger.warning(f"Forensic verdict model failed: {e}. Using base verdict.")
            forensic_verdict = {
                "content_origin_class": "UNKNOWN" if verdict_result["verdict"] == "AUTHENTIC" else ("REAL_WORLD_POSSIBLE" if verdict_result["verdict"] == "AUTHENTIC" else "SYNTHETIC_CONFIRMED"),
                "provenance_status": "ABSENT",
                "false_positive_risk": "MEDIUM",
                "forensic_notes": ["System fallback - incomplete analysis"],
                "disclaimer": "Verdict system degraded"
            }

        # 6. Save scan in DB with verdict
        # Get user or create a system user for unauthenticated requests
        # DRF authentication ensures request.user is set if token is valid
        if request.user and request.user.is_authenticated:
            user = request.user
            logger.info(f"Assigning scan to authenticated user: {user.email}")
        else:
            # Create/get system user for unauthenticated scans
            logger.info("Unauthenticated scan request - assigning to 'system' user")
            from django.contrib.auth import get_user_model
            User = get_user_model()
            user, _ = User.objects.get_or_create(
                username='system',
                defaults={
                    'email': 'system@dcats.local',
                    'role': 'SYSTEM'
                }
            )
        
        # Determine file_type for Dashboard categorization
        ext = os.path.splitext(file.name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff']:
            detected_type = 'image'
        elif ext in ['.mp4', '.avi', '.mov', '.wmv', '.mkv']:
            detected_type = 'video'
        elif ext in ['.mp3', '.wav', '.aac', '.flac', '.ogg']:
            detected_type = 'audio'
        elif ext in ['.pdf', '.doc', '.docx', '.txt', '.rtf']:
            detected_type = 'document'
        else:
            detected_type = 'other'

        scan_obj = Scan.objects.create(
            user=user,
            file=file,
            file_type=detected_type,  # Explicitly set file_type
            ai_score=result.get("ai_score", 0.0),  # Keep original percentage for display
            neural_confidence=result.get("ai_score", 0.0) / 100.0,  # Convert to decimal (0.0-1.0) for verdict consistency
            status=verdict_result["verdict"],  # MUST come from verdict_engine.py
            origin_verdict=verdict_result["verdict"],  # Same as status
            verdict=verdict_result["verdict"],  # Explicit verdict field
            integrity_status=result.get("integrity", "ANALYZED"),
            ai_indicators=result.get("indicators", []),
            scan_metadata=metadata_dict,  # Save EXIF metadata for frontend display
            # Verdict engine fields
            tutor_verdict=verdict_result["verdict"],
            tutor_color=verdict_result["color"],
            tutor_reason=verdict_result["reason"],
            tutor_scenario=verdict_result.get("scenario"),
            tutor_confidence=verdict_result.get("confidence", 0.0),
            detected_ai_platform=verdict_result.get("platform_detected"),
            has_bayer_pattern=verdict_result.get("forensic_markers", {}).get("has_bayer_pattern", False),
            has_sensor_noise=verdict_result.get("forensic_markers", {}).get("has_sensor_noise", False),
            has_camera_pipeline=verdict_result.get("forensic_markers", {}).get("has_camera_pipeline", False),
            has_diffusion_artifacts=verdict_result.get("forensic_markers", {}).get("has_diffusion_artifacts", False),
            # 🔒 Perceptual Hash Lock System
            verdict_locked=is_hash_locked or should_lock_verdict,
            locked_reason=verdict_result.get("reason") if (is_hash_locked or should_lock_verdict) else None,
            matched_content_id=matched_scan_id,
            hash_match_confidence=hash_confidence,
            hash_distances=hash_distances if hash_distances else {},
            # Store perceptual hashes (for future matching)
            perceptual_hash_phash=fingerprint.get("phash") if fingerprint else None,
            perceptual_hash_ahash=fingerprint.get("ahash") if fingerprint else None,
            perceptual_hash_dhash=fingerprint.get("dhash") if fingerprint else None,
        )

        # 7. Return full JSON including verdict with interpretation layers
        return JsonResponse({
            "id": getattr(scan_obj, 'id', None),  # Frontend expects 'id'
            "scan_id": getattr(scan_obj, 'id', None),  # Keep for backward compatibility
            "ai_score": result.get("ai_score", 0.0),
            # Tutor's 6-scenario verdict
            "verdict": verdict_result["verdict"],
            "color": verdict_result["color"],
            "reason": verdict_result["reason"],
            "scenario": verdict_result.get("scenario"),
            "confidence": verdict_result.get("confidence", 0.0),
            # 🔒 Hash Lock Status (NEW)
            "verdict_locked": is_hash_locked or should_lock_verdict,
            "hash_match": hash_match_occurred,
            "matched_scan_id": matched_scan_id,
            "hash_confidence": hash_confidence,
            # Interpretation layers (from forensic verdict model)
            "content_origin_class": forensic_verdict.get("content_origin_class", "REAL_WORLD_POSSIBLE"),
            "provenance_status": forensic_verdict.get("provenance_status", "ABSENT"),
            "false_positive_risk": forensic_verdict.get("false_positive_risk", "MEDIUM"),
            "forensic_notes": forensic_verdict.get("forensic_notes", []),
            "transformation_detected": forensic_verdict.get("transformation_detected", False),
            "disclaimer": forensic_verdict.get("disclaimer", ""),
            # Metadata and forensic data
            "scan_metadata": normalize_metadata_for_frontend(
                {
                    **metadata_dict,
                    "has_bayer_pattern": verdict_result.get("forensic_markers", {}).get("has_bayer_pattern", False),
                    "has_sensor_noise": verdict_result.get("forensic_markers", {}).get("has_sensor_noise", False),
                    "has_camera_pipeline": verdict_result.get("forensic_markers", {}).get("has_camera_pipeline", False),
                    "has_diffusion_artifacts": verdict_result.get("forensic_markers", {}).get("has_diffusion_artifacts", False),
                    "is_screenshot": result.get("is_screenshot", False),
                },
                result=result,
                fingerprint=fingerprint
            ),
            "metadata": metadata_dict,
            # Original scan data
            "indicators": result.get("indicators", []),
            "signals": [
                {
                    "name": s.name if hasattr(s, 'name') else str(s),
                    "strength": s.strength if hasattr(s, 'strength') else 0,
                    "description": s.description if hasattr(s, 'description') else ""
                } for s in result.get("signals", [])
            ],
            "classification": result.get("classification", {}),
            "platform_detected": verdict_result.get("platform_detected")
        })

    except Exception as e:
        logger.error(f"Multi-Signal Scan failed: {e}", exc_info=True)
        return JsonResponse({"error": str(e)}, status=500)

    finally:
        # Clean up temp file
        if os.path.exists(filepath):
            os.remove(filepath)

# --- Class-based view for DRF parity ---

class AIScanUploadView(APIView):
    """
    DRF version of the multi-signal scan endpoint.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        files = request.FILES.getlist("files") or request.FILES.getlist("file")
        if not files:
            return Response({"error": "No files uploaded"}, status=400)

        strict = request.query_params.get("strict", "false").lower() == "true"
        results = []

        for f in files:
            filename = f"{uuid.uuid4().hex}_{f.name}"
            temp_path = os.path.join(UPLOAD_DIR, filename)

            with open(temp_path, "wb") as out:
                for chunk in f.chunks():
                    out.write(chunk)

            if is_supported_file(temp_path):
                try:
                    scan_data = scan_file_with_signals(temp_path, strict=strict)
                    
                    # Extract and merge metadata for verdict integration
                    metadata_dict = scan_data.get("evidence_basis", {}).get("metadata", {}) or {}
                    exif_metadata = scan_data.get("exif_metadata", {}) or {}
                    if exif_metadata and not metadata_dict:
                        metadata_dict = exif_metadata
                    elif exif_metadata:
                        for key in exif_metadata:
                            if key not in metadata_dict or not metadata_dict[key]:
                                metadata_dict[key] = exif_metadata[key]
                    
                    # Use decide_verdict_from_scan for proper verdict with GPS/timestamp support
                    scan_data_for_verdict = {
                        "ai_score": scan_data.get("ai_score", 0.0),
                        "neural_confidence": scan_data.get("ai_score", 0.0) / 100.0,
                        "file_path": temp_path,
                        "metadata": metadata_dict,
                        "is_screenshot": scan_data.get("is_screenshot", False)
                    }
                    verdict_result = decide_verdict_from_scan(scan_data_for_verdict)
                    
                    new_scan = Scan.objects.create(
                        user=request.user,
                        file=f,
                        ai_score=scan_data.get("ai_score", 0.0),
                        status=verdict_result["verdict"],
                        origin_verdict=verdict_result["verdict"],
                        verdict=verdict_result["verdict"],
                        integrity_status=scan_data.get("integrity", "ANALYZED"),
                        ai_indicators=scan_data.get("indicators", []),
                        parent_scan=scan_data.get("master_scan_obj"),
                        tutor_verdict=verdict_result["verdict"],
                        tutor_color=verdict_result["color"],
                        tutor_reason=verdict_result["reason"],
                        tutor_confidence=verdict_result.get("confidence", 0.0)
                    )
                    
                    # Transform signals for Response serialization
                    scan_data["signals"] = [
                        {"name": s.name, "strength": s.strength, "description": s.description}
                        for s in scan_data.get("signals", [])
                    ]
                    scan_data["scan_id"] = getattr(new_scan, 'id', None)
                    results.append(scan_data)
                except Exception as e:
                    results.append({"file": f.name, "error": str(e)})
            else:
                results.append({"file": f.name, "verdict": "UNSUPPORTED"})

            if os.path.exists(temp_path):
                os.remove(temp_path)

        return Response({"results": results})


# ==========================================
# NEW UNIFIED DETECTION API (Enhanced Services)
# ==========================================

@csrf_exempt
def unified_analyze(request):
    """
    Unified content analysis endpoint using enhanced_services.
    Supports images, videos, text, documents, and audio.
    
    POST /api/ai-scan/analyze/
    
    Request:
        - file: File upload
        - content_type: Optional content type override
    
    Response:
        {
            "success": true,
            "scan_id": 123,
            "content_type": "image",
            "ai_score": 88.5,
            "verdict": "AI Generated",
            "classification": "AI_GENERATED",
            "confidence": "HIGH",
            "icon": "⚠️",
            "interpretation": "Multiple AI signatures detected...",
            "confidence_explanation": "Multiple independent forensic features...",
            "details": {...}
        }
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    file = request.FILES.get("file") or request.FILES.get("files")
    if not file:
        return JsonResponse({"error": "No file uploaded"}, status=400)

    content_type_override = request.POST.get("content_type")

    # Save file temporarily
    filename = f"{uuid.uuid4().hex}_{file.name}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    try:
        with open(filepath, "wb") as f:
            for chunk in file.chunks():
                f.write(chunk)

        # Use single authoritative detection flow (no parallel verdict engines)
        result = scan_file_with_signals(filepath)

        if not result.get("status"):
            return JsonResponse(result, status=400)

        # Extract and merge metadata for verdict integration
        metadata_dict = result.get("evidence_basis", {}).get("metadata", {}) or {}
        exif_metadata = result.get("exif_metadata", {}) or {}
        if exif_metadata and not metadata_dict:
            metadata_dict = exif_metadata
        elif exif_metadata:
            for key in exif_metadata:
                if key not in metadata_dict or not metadata_dict[key]:
                    metadata_dict[key] = exif_metadata[key]
        
        # Use decide_verdict_from_scan for proper verdict with GPS/timestamp support
        scan_data_for_verdict = {
            "ai_score": result.get("ai_score", 0.0),
            "neural_confidence": result.get("ai_score", 0.0) / 100.0,
            "file_path": filepath,
            "metadata": metadata_dict,
            "is_screenshot": result.get("is_screenshot", False)
        }
        verdict_result = decide_verdict_from_scan(scan_data_for_verdict)

        # Save scan in database
        user = request.user if request.user.is_authenticated else None
        
        scan_obj = Scan.objects.create(
            user=user,
            file=file,
            ai_score=result.get("ai_score", 0.0),
            status=verdict_result["verdict"],
            origin_verdict=verdict_result["verdict"],
            verdict=verdict_result["verdict"],
            integrity_status="ANALYZED",
            ai_indicators=result.get("details", {}).get("indicators", []),
            tutor_verdict=verdict_result["verdict"],
            tutor_color=verdict_result["color"],
            tutor_reason=verdict_result["reason"],
            tutor_confidence=verdict_result.get("confidence", 0.0)
        )

        # Add scan_id to result
        result["scan_id"] = getattr(scan_obj, 'id', None)

        return JsonResponse(result)

    except Exception as e:
        logger.error(f"Unified analysis failed: {e}", exc_info=True)
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    finally:
        # Clean up temp file
        if os.path.exists(filepath):
            os.remove(filepath)


class UnifiedAnalyzeView(APIView):
    """
    DRF version of unified analysis endpoint.
    Supports batch processing.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        files = request.FILES.getlist("files") or [request.FILES.get("file")]
        files = [f for f in files if f]  # Filter out None values
        
        if not files:
            return Response({"error": "No files uploaded"}, status=400)

        content_type_override = request.data.get("content_type")
        results = []

        for f in files:
            filename = f"{uuid.uuid4().hex}_{f.name}"
            temp_path = os.path.join(UPLOAD_DIR, filename)

            try:
                with open(temp_path, "wb") as out:
                    for chunk in f.chunks():
                        out.write(chunk)

                # Use single authoritative detection flow (no parallel verdict engines)
                result = scan_file_with_signals(temp_path)

                if result.get("verdict"):
                    # Extract and merge metadata for verdict integration
                    metadata_dict = result.get("evidence_basis", {}).get("metadata", {}) or {}
                    exif_metadata = result.get("exif_metadata", {}) or {}
                    if exif_metadata and not metadata_dict:
                        metadata_dict = exif_metadata
                    elif exif_metadata:
                        for key in exif_metadata:
                            if key not in metadata_dict or not metadata_dict[key]:
                                metadata_dict[key] = exif_metadata[key]
                    
                    # Use decide_verdict_from_scan for proper verdict with GPS/timestamp support
                    scan_data_for_verdict = {
                        "ai_score": result.get("ai_score", 0.0),
                        "neural_confidence": result.get("ai_score", 0.0) / 100.0,
                        "file_path": temp_path,
                        "metadata": metadata_dict,
                        "is_screenshot": result.get("is_screenshot", False)
                    }
                    verdict_result = decide_verdict_from_scan(scan_data_for_verdict)
                    
                    # Save to database
                    scan_obj = Scan.objects.create(
                        user=request.user,
                        file=f,
                        ai_score=result.get("ai_score", 0.0),
                        status=verdict_result["verdict"],
                        origin_verdict=verdict_result["verdict"],
                        verdict=verdict_result["verdict"],
                        integrity_status="ANALYZED",
                        ai_indicators=result.get("details", {}).get("indicators", []),
                        tutor_verdict=verdict_result["verdict"],
                        tutor_color=verdict_result["color"],
                        tutor_reason=verdict_result["reason"],
                        tutor_confidence=verdict_result.get("confidence", 0.0)
                    )
                    result["scan_id"] = getattr(scan_obj, 'id', None)
                    result["verdict"] = verdict_result["verdict"]
                    result["color"] = verdict_result["color"]

                results.append(result)

            except Exception as e:
                logger.error(f"Analysis failed for {f.name}: {e}")
                results.append({
                    "success": False,
                    "file": f.name,
                    "error": str(e)
                })

            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        return Response({"results": results})


@csrf_exempt
def system_capabilities(request):
    """
    Get system capabilities and supported content types.
    
    GET /api/ai-scan/capabilities/
    
    Response:
        {
            "version": "3.0",
            "supported_content_types": {...},
            "classification_system": {...},
            "guarantees": [...]
        }
    """
    if request.method != "GET":
        return JsonResponse({"error": "GET request required"}, status=400)
    
    # System capabilities - minimal response
    capabilities = {
        "version": "3.1",
        "detection_engine": "ai_detection_v3",
        "verdict_engine": "verdict_engine",
        "flow": "single_authority"
    }
    return JsonResponse(capabilities)


class SystemCapabilitiesView(APIView):
    """DRF version of system capabilities endpoint"""
    permission_classes = [permissions.AllowAny]  # Public endpoint

    def get(self, request):
        # System capabilities - minimal response
        capabilities = {
            "version": "3.1",
            "detection_engine": "ai_detection_v3",
            "verdict_engine": "verdict_engine",
            "flow": "single_authority"
        }
        return Response(capabilities)


# ==========================================
# URL SCANNING ENDPOINTS
# ==========================================

@csrf_exempt
def scan_url(request):
    """
    Function-based view to scan content from a URL.
    POST /api/ai-scan/scan-url/
    Supports: Image, Video, Audio, Document, News
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)
        
    try:
        import json
        data = request.POST
        if not data and request.body:
            try:
                data = json.loads(request.body)
            except:
                pass
        
        url = data.get("url")
        scan_type = data.get("scan_type", "auto")
        
        if not url:
            return JsonResponse({"error": "URL is required"}, status=400)
            
        # Download content
        try:
            headers = {'User-Agent': 'DCATS-Forensic-Scanner/3.0'}
            response = requests.get(url, headers=headers, stream=True, timeout=30)
            # response.raise_for_status()  <-- Allow scanning of error pages (authentication portals, 404s, etc)
            
            # Determine filename
            import os
            import mimetypes
            from urllib.parse import urlparse
            
            parsed = urlparse(url)
            path_name = os.path.basename(parsed.path)
            
            # Guess extension from content-type if missing in url
            c_type = response.headers.get('content-type', '').split(';')[0]
            ext_from_mime = mimetypes.guess_extension(c_type)
            
            if not path_name or '.' not in path_name:
                filename = f"url_scan_{uuid.uuid4().hex[:8]}{ext_from_mime or '.bin'}"
            else:
                # Ensure extension matches content-type if possible, but trust URL if present
                filename = path_name
                
            # Unique filename
            filename = f"{uuid.uuid4().hex}_{filename}"
            filepath = os.path.join(UPLOAD_DIR, filename)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    
            # Use unified analysis
            # Note: scan_file_with_signals detects content type by magic bytes
            result = scan_file_with_signals(filepath)
            
            # Enrich result with URL metadata
            result["source_url"] = url
            result["scan_type_requested"] = scan_type
            
            # Extract verdict info
            metadata_dict = result.get("evidence_basis", {}).get("metadata", {}) or {}
            
            scan_data_for_verdict = {
                "ai_score": result.get("ai_score", 0.0),
                "neural_confidence": result.get("ai_score", 0.0) / 100.0,
                "file_path": filepath,
                "metadata": metadata_dict,
                "is_screenshot": result.get("is_screenshot", False)
            }
            verdict_result = decide_verdict_from_scan(scan_data_for_verdict)
            
            # Save to Scan model with file
            from django.core.files import File
            
            # Get user or create a system user for unauthenticated requests
            if request.user and request.user.is_authenticated:
                user = request.user
            else:
                # Create/get system user for unauthenticated scans
                from django.contrib.auth import get_user_model
                User = get_user_model()
                user, _ = User.objects.get_or_create(
                    username='system',
                    defaults={
                        'email': 'system@dcats.local',
                        'role': 'SYSTEM'
                    }
                )
            
            # Create a Scan object
            # We open the temp file again to save it to Django Storage (Media)
            with open(filepath, 'rb') as f_obj:
                django_file = File(f_obj, name=filename)
                
                scan_obj = Scan.objects.create(
                    user=user,
                    file=django_file,
                    scan_title=url[:200], # Limit title length
                    ai_score=result.get("ai_score", 0.0),
                    status=verdict_result["verdict"],
                    origin_verdict=verdict_result["verdict"],
                    verdict=verdict_result["verdict"],
                    integrity_status="ANALYZED",
                    ai_indicators=result.get("details", {}).get("indicators", []),
                    tutor_verdict=verdict_result["verdict"],
                    tutor_color=verdict_result["color"],
                    tutor_reason=verdict_result["reason"],
                    tutor_confidence=verdict_result.get("confidence", 0.0),
                    source_attribution={"url": url, "type": scan_type, "content_type": c_type},
                    # Save enriched metadata
                    scan_metadata=metadata_dict
                )
            
            result["scan_id"] = scan_obj.id
            result["verdict"] = verdict_result["verdict"]
            result["color"] = verdict_result["color"]
            result["reason"] = verdict_result["reason"]
            
            # Clean up temp file (Scan model saved a copy to media root)
            if os.path.exists(filepath):
                os.remove(filepath)
                
            return JsonResponse(result)
            
        except requests.RequestException as e:
            return JsonResponse({"error": f"Network Error: {str(e)}"}, status=400)
        except Exception as e:
            logger.error(f"URL Scan internal error: {e}", exc_info=True)
            return JsonResponse({"error": f"Processing Error: {str(e)}"}, status=500)
            
    except Exception as e:
        logger.error(f"URL Scan wrapper error: {e}")
        return JsonResponse({"error": str(e)}, status=500)


class UrlScanView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return scan_url(request)




