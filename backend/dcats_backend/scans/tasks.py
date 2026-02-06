from celery import shared_task
from scans.models import Scan, ForensicEvent
from ai_scan.services import scan_file_with_signals, human_readable_classification
import logging
import traceback
import os

logger = logging.getLogger("forensics")


# Forensic arbitration is now handled within the core engine (ai_scan/services.py)
# Legacy arbitration helper removed to prevent verdict hijacking.

# Keep helper for legacy compatibility if imported elsewhere
def is_camera_verified(meta, file_path=None):
    return False 

def run_ai_detection_sync(scan_id):
    """
    Synchronous wrapper for AI detection (used when called from threading).
    This calls the logic without Celery's bind=True complications.
    """
    # Just call the celery task function body directly with scan_id
    return run_ai_detection(scan_id=scan_id)

@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=10, retry_kwargs={"max_retries": 3})
def run_ai_detection(self=None, scan_id=None):
    """
    Background worker task for neural forensic analysis.
    Switched to Unified AI Engine (ai_scan) for reliability.
    """
    if scan_id is None:
        scan_id = self
        _self = None
    else:
        _self = self if hasattr(self, 'retry') else None
    
    try:
        scan = Scan.objects.get(id=scan_id)
    except Scan.DoesNotExist:
        logger.error(f"Task aborted: Scan {scan_id} does not exist.")
        # Return None - caller should handle this case
        return None

    # OPTION B: Always perform fresh analysis - no cached results
    # Every scan generates new verdict based on current evidence

    # 1. Timeline: Start
    ForensicEvent.objects.create(
        scan=scan,
        event_type="ANALYSIS_STARTED",
        details={"engine": "DCATS_UNIFIED_ENGINE_V2"}
    )

    # 🚀 Professional Naming (Refinement)
    if not scan.scan_title or scan.scan_title in ["Neural Forensic Instance", "network_resource"]:
        if scan.file:
            scan.scan_title = os.path.basename(scan.file.name)
        elif scan.target_url:
            from urllib.parse import urlparse
            try:
                domain = urlparse(scan.target_url).netloc or scan.target_url.split('/')[0]
                scan.scan_title = f"Web Intelligence: {domain}"
            except:
                scan.scan_title = f"Web Intelligence: {scan.target_url[:30]}"
        scan.save(update_fields=['scan_title'])

    try:
        if not scan.file and not scan.target_url:
            # ERROR: No input payload - generate proper verdict via verdict_engine
            logger.error(f"SCAN_VOID: No payload for scan_id={scan_id}")
            
            # Generate binary verdict through verdict_engine
            from ai_scan.verdict_engine import final_verdict
            from ai_scan.verdict_gate import enforce_public_verdict
            verdict = final_verdict({
                "neural_confidence": 0.0,
                "metadata_stripped": True,
                "ai_disclosure": False
            })
            verdict = enforce_public_verdict(verdict)
            
            scan.verdict = verdict
            scan.status = verdict
            scan.origin_verdict = verdict
            scan.ai_score = 0.0
            scan.neural_confidence = 0.0
            scan.interpretation_reasoning = "No file or URL was attached to this scan. Forensic analysis cannot be performed without input. Verdict assigned via forensic safe fallback."
            scan.authenticity_blockers = ["no_input_payload"]
            scan.contextual_assessment = {
                "likely_capture_type": "VOID_INPUT",
                "note": "Scan initiated without file or URL. No forensic analysis possible."
            }
            scan.signals = []
            scan.save()
            # Return result for synchronous callers
            return {
                "status": verdict,
                "verdict": verdict,
                "ai_score": 0.0,
                "confidence": 0.0,
                "reason": "No file or URL was attached to this scan.",
                "indicators": ["no_input_payload"],
                "signals": []
            }

        if not scan.file:
            # Must be a URL scan due to guarded return above
            logger.info(f"URL_SCAN_DETECTED: scan_id={scan_id} | URL={scan.target_url}")
            
            # Perform comprehensive multi-evidence analysis for URL scans
            from osint.services import SourceAttributionService, EvidenceFusionService
            
            # Get source attribution
            source_attribution = SourceAttributionService.analyze_source_attribution(
                url=scan.target_url or ''
            )
            
            # Use EvidenceFusionService for comprehensive analysis
            # For URL scans, we only have source evidence, no metadata or neural analysis
            source_analysis = EvidenceFusionService.analyze_source_evidence(
                source_url=scan.target_url or '',
                page_title='',
                surrounding_text='',
                filename='',
                referrer_url='',
                user_source=scan.scan_title or ''
            )
            
            # Since we have no file, metadata and neural scores are 0
            metadata_analysis = {"metadata_score": 0, "metadata_confidence": 0.0, "indicators_found": []}
            
            # Fuse evidence (will rely heavily on source attribution)
            fused_result = EvidenceFusionService.fuse_evidence(
                source_evidence=source_analysis,
                metadata_evidence=metadata_analysis,
                neural_signals=[],  # No neural analysis for URLs
                neural_confidence=0.0
            )
            
            # Use fused result for verdict
            verdict = fused_result['verdict']
            confidence = fused_result['confidence']
            explanation = fused_result['explanation']
            
            result = {
                "status": verdict,
                "ai_score": confidence * 100,  # Convert to 0-100 scale
                "confidence": confidence,
                "indicators": fused_result['evidence_breakdown']['source_evidence'].get('indicators_found', ["URL scan - multi-evidence analysis completed"]),
                "classification": {"label": verdict, "code": "URL_MULTI_EVIDENCE_ANALYSIS"},
                "verdict": verdict,
                "explanation": explanation,
                "signals": [],
                "source_attribution": source_attribution,
                "evidence_fusion": fused_result
            }
        else:
            # 2. Execute Unified Engine with timeout
            # This handles EXIF, SightEngine (if configured), and Internal Sensors
            logger.info(f"SCAN_START: Scanning file {scan.file.path} for scan_id={scan_id}")
            
            # Add a timeout wrapper
            import signal
            import threading
            
            scan_result: list = [None]
            scan_error: list = [None]
            
            def timeout_scan():
                try:
                    user_source = getattr(scan, 'scan_metadata', {}).get('user_source') if hasattr(scan, 'scan_metadata') else None
                    scan_result[0] = scan_file_with_signals(scan.file.path, user_source=user_source or '')
                except Exception as e:
                    scan_error[0] = e
            
            scan_thread = threading.Thread(target=timeout_scan)
            scan_thread.daemon = False
            scan_thread.start()
            scan_thread.join(timeout=30)  # 30 second timeout
            
            if scan_thread.is_alive():
                logger.error(f"SCAN_TIMEOUT: Scan took longer than 30 seconds")
                result = {
                    "status": "AI_GENERATED",
                    "ai_score": 1.0,
                    "confidence": 1.0,
                    "indicators": ["Scan timeout - forensic engine unable to complete analysis"],
                    "classification": {"label": "AI_GENERATED", "code": "SCAN_TIMEOUT"},
                    "verdict": "AI_GENERATED",
                    "explanation": "The forensic analysis timed out. Defaulting to AI_GENERATED.",
                    "signals": []
                }
            elif scan_error[0]:
                logger.error(f"SCAN_EXCEPTION: scan_id={scan_id} | Error: {scan_error[0]}")
                result = {
                    "status": "AUTHENTIC",
                    "ai_score": 0.0,
                    "confidence": 0.0,
                    "indicators": [f"Scan error: {str(scan_error[0])}"],
                    "classification": {"label": "AUTHENTIC", "code": "SCAN_ERROR"},
                    "verdict": "AUTHENTIC",
                    "explanation": "A system error occurred during analysis. Status set to AUTHENTIC.",
                    "signals": []
                }
            else:
                result = scan_result[0]
                if result:
                    logger.info(f"SCAN_COMPLETE: scan_id={scan_id} | Result: {result.get('status')} | Score: {result.get('ai_score')}")
                else:
                    # Fallback if scan_result[0] is None
                    result = {
                        "status": "AI_GENERATED",
                        "ai_score": 1.0,
                        "confidence": 1.0,
                        "indicators": ["Scan returned no result"],
                        "classification": {"label": "AI_GENERATED", "code": "NO_RESULT"},
                        "verdict": "AI_GENERATED",
                        "explanation": "The forensic engine returned no analysis result. Defaulting to AI_GENERATED.",
                        "signals": []
                    }
        
        # 2b. Extract EXIF metadata and location data for display
        from osint.services import ExifToolService, FFprobeService
        try:
            # Route to specialized extractor
            file_ext = os.path.splitext(scan.file.path)[1].lower()
            if file_ext in ['.mp4', '.mov', '.avi', '.mkv', '.webm']:
                exif_res = FFprobeService.analyze(scan.file.path)
            else:
                exif_res = ExifToolService.analyze(scan.file.path)

            if isinstance(exif_res, dict) and exif_res.get('status') == 'success':
                exif_data = exif_res.get('data', {})
                if not scan.scan_metadata:
                    scan.scan_metadata = {}
                scan.scan_metadata.update(exif_data)

                # Hoist technical tags for frontend compatibility
                raw = exif_data.get('raw', {})
                if isinstance(raw, dict):
                    technical_tags = {
                        'ISO': ['ISO', 'ISOSpeedRatings', 'PhotographicSensitivity'],
                        'ExposureTime': ['ExposureTime', 'ShutterSpeedValue'],
                        'Aperture': ['ApertureValue', 'FNumber', 'F-Number'],
                        'FocalLength': ['FocalLength', 'FocalLengthIn35mmFormat'],
                        'LensModel': ['LensModel', 'Lens', 'LensInfo'],
                        'MD5': ['MD5', 'FileHash-MD5'],
                        'SHA1': ['SHA1', 'FileHash-SHA1'],
                        'SHA256': ['SHA256', 'FileHash-SHA256']
                    }
                    for target_key, sources in technical_tags.items():
                        for source_key in sources:
                            if raw.get(source_key) is not None:
                                scan.scan_metadata[target_key] = raw[source_key]
                                break

                # Extract GPS coordinates from EXIF
                raw_meta = exif_data.get('raw', {})  # type: ignore[attr-defined]
                if not isinstance(raw_meta, dict):
                    # If raw_meta is not a dict, fallback to empty dict
                    raw_meta = {}
                lat = raw_meta.get('GPSLatitude') or raw_meta.get('latitude')
                lon = raw_meta.get('GPSLongitude') or raw_meta.get('longitude')
                alt = raw_meta.get('GPSAltitude') or raw_meta.get('altitude')

                if lat and lon:
                    # Parse coordinates (they may be in DMS format or decimal)
                    from decimal import Decimal, InvalidOperation
                    # Convert to decimal if necessary
                    def parse_coordinate(coord):
                        if isinstance(coord, (int, float)):
                            return Decimal(str(coord))
                        elif isinstance(coord, str):
                            # Remove direction letters (N, S, E, W)
                            coord = coord.replace('N', '').replace('S', '').replace('E', '').replace('W', '').strip()
                            # Handle DMS format (e.g., "40 deg 26' 47.00\" N")
                            if 'deg' in coord or '°' in coord or "'" in coord:
                                # Simple DMS parser
                                import re
                                parts = re.findall(r'[\d.]+', coord)
                                if len(parts) >= 2:
                                    degrees = float(parts[0])
                                    minutes = float(parts[1]) if len(parts) > 1 else 0
                                    seconds = float(parts[2]) if len(parts) > 2 else 0
                                    decimal = degrees + minutes/60 + seconds/3600
                                    return Decimal(str(decimal))
                            return Decimal(coord)
                        return None

                    try:
                        lat_decimal = parse_coordinate(lat)
                        lon_decimal = parse_coordinate(lon)

                        if lat_decimal and lon_decimal:
                            scan.gps_latitude = lat_decimal
                            scan.gps_longitude = lon_decimal
                            scan.location_source = 'EXIF_GPS'

                            if alt:
                                try:
                                    scan.gps_altitude = Decimal(str(alt))
                                except (InvalidOperation, ValueError):
                                    pass

                            # Store coordinate string for backward compatibility
                            scan.scan_metadata['CoordinateOrigin'] = f"{lat},{lon}"

                            # Reverse geocode to get address using ipinfo.io or Nominatim
                            try:
                                from scans.models import SystemSettings
                                settings = SystemSettings.load()
                                ipinfo_key = settings.ipinfo_api_key

                                if ipinfo_key:
                                    # Try ipinfo.io reverse geocoding (not available in free tier, but try)
                                    import requests
                                    # ipinfo.io doesn't support reverse geocoding, skip
                                    pass

                                # Use free Nominatim reverse geocoding
                                import requests
                                nominatim_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat_decimal}&lon={lon_decimal}"
                                headers = {'User-Agent': 'DCATS-Forensic/1.0'}
                                resp = requests.get(nominatim_url, headers=headers, timeout=5)
                                if resp.status_code == 200:
                                    geo_data = resp.json()
                                    address = geo_data.get('address', {})
                                    scan.location_address = geo_data.get('display_name', '')[:500]
                                    scan.location_city = address.get('city') or address.get('town') or address.get('village')
                                    scan.location_country = address.get('country')
                            except Exception as geo_err:
                                logger.warning(f"Reverse geocoding failed: {geo_err}")
                    except Exception as parse_err:
                        logger.warning(f"GPS coordinate parsing failed: {parse_err}")
                        
        except Exception as e:
            logger.warning(f"EXIF extraction in background task: {e}")
        

        # 3. Map Results directly from Hardened Engine
        # The engine (ai_scan/services.py) is now the sole source of truth
        # Ensure result is valid - if no result, generate through verdict_engine
        if not result:
            from ai_scan.verdict_engine import final_verdict
            from ai_scan.verdict_gate import enforce_public_verdict
            verdict = final_verdict({
                "neural_confidence": 0.0,
                "metadata_stripped": True,
                "ai_disclosure": False
            })
            result = {
                "ai_score": 0.0,
                "confidence": 0.0,
                "indicators": ["No scan result available"],
                "classification": {"label": enforce_public_verdict(verdict), "code": "NO_RESULT"},
                "verdict": enforce_public_verdict(verdict),
                "explanation": "No analysis result was generated. Verdict assigned via forensic safe fallback.",
                "signals": []
            }
        
        scan.ai_score = float(result.get('ai_score', 0.0))
        
        # Enforce binary verdict through verdict_gate - never use status field
        from ai_scan.verdict_gate import enforce_public_verdict
        scan.verdict = enforce_public_verdict(result.get('verdict'))
        scan.origin_verdict = scan.verdict  # Sync with origin_verdict for DB consistency
        
        # Map explanation
        scan.interpretation_reasoning = (
            result.get('reason') or 
            result.get('reasons') or 
            result.get('explanation') or 
            'Forensic analysis completed.'
        )
        
        # Backward compatibility status mapping
        scan.status = scan.verdict  # Simply sync status with verdict

        # FIX: Remove legacy 50% default
        scan.neural_confidence = result.get('confidence', 0.0) * 100
        if result.get('neural_confidence') is not None:
             scan.neural_confidence = float(result.get('neural_confidence'))
        if isinstance(result.get('signals'), dict):
            scan.ai_structural_signals = bool(result.get('signals', {}).get('structural', 0))
        else:
            scan.ai_structural_signals = False
        scan.manipulation_indicators = result.get('indicators', []) or result.get('authenticity_blockers', [])
        
        # 🟢 PPO-1.0 Forensic Provenance (Formal fields)
        scan.contextual_assessment = result.get('contextual_assessment', {})
        scan.evidence_basis = result.get('evidence_basis', {})
        scan.authenticity_blockers = result.get('authenticity_blockers', [])
        
        # [PPO-1.0] Propagate cryptographic proof flag
        evidence_basis = result.get('evidence_basis', {}) or {}
        if evidence_basis and "c2pa_verified_ai_origin" in evidence_basis.get('ai_signals', []):
            scan.has_cryptographic_proof = True
        else:
            # Check raw metadata for SPECIFIC C2PA keys - don't just search the whole string
            raw_meta = scan.scan_metadata.get('raw', {}) if isinstance(scan.scan_metadata, dict) else {}
            meta_str = str(raw_meta).lower() if raw_meta else ''
            if "jumdlabel" in meta_str and "c2pa" in meta_str:
                scan.has_cryptographic_proof = True
            elif "trainedalgorithmicmedia" in meta_str or "c2pa.created" in meta_str:
                scan.has_cryptographic_proof = True
        
        # 🛡️ DEFENSIVE: Ensure signals is ALWAYS a list to prevent frontend .map() crashes
        signals_data = result.get('signals')
        if isinstance(signals_data, list):
            scan.signals = signals_data
        elif isinstance(signals_data, dict):
            # Convert dict to list of signals if possible, or just empty list
            scan.signals = [] 
        else:
            scan.signals = []
        
        # Sync with legacy fields for UI compatibility
        scan.detected_signals = (scan.evidence_basis or {}).get('ai_signals', [])
        # Only overwrite if something meaningful is returned
        current_explanation = result.get('explanation', '')
        if current_explanation:
            scan.interpretation_reasoning = current_explanation
        
        # Store enhanced metadata if available
        if result and 'fusion' in result:
            if not scan.scan_metadata:
                scan.scan_metadata = {}
            scan.scan_metadata['fusion'] = result['fusion']
            scan.scan_metadata['sensors_available'] = result.get('sensors_available')
            scan.scan_metadata['authentic_blockers'] = result.get('authenticity_blockers')
            scan.scan_metadata['forensic_engine_version'] = result.get('forensic_engine_version')

        # DEBUG: Log the AI score and verdict being saved
        logger.info(f"SCAN_RESULT_SAVE: scan_id={scan_id} | ai_score={scan.ai_score} | verdict={scan.verdict}")

        # 6. Save Full Result Payload (for Dossier)
        if result and 'classification' not in result:
            result['classification'] = human_readable_classification(scan.status)
        scan.result = result
        scan.save()
        
        # 🔐 ELITE-TIER: Automatic Verdict Signing
        try:
            from ai_scan.verdict_signature import generate_verdict_signature
            
            signature_data = generate_verdict_signature(
                verdict=scan.verdict,
                confidence=getattr(scan, 'neural_confidence', 0.0),
                evidence_basis=scan.evidence_basis,
                scan_id=int(getattr(scan, 'pk', None) or getattr(scan, 'id', 0) or 0)
            )
            
            # Store signature in scan metadata
            if not scan.scan_metadata:
                scan.scan_metadata = {}
            scan.scan_metadata['verdict_signature'] = signature_data
            scan.save(update_fields=['scan_metadata'])
            
            logger.info(f"VERDICT_SIGNED: scan_id={scan_id} | signature={signature_data['signature'][:16]}...")
            
        except Exception as sig_err:
            logger.warning(f"Verdict signing failed (non-critical): {sig_err}")
        
        # 7. Timeline: Validated
        ForensicEvent.objects.create(
            scan=scan,
            event_type="VERDICT_FINALIZED",
            details={
                "verdict": scan.status,
                "score": scan.ai_score
            }
        )
        
        # 8. Cache Invalidation (Critical for UI Refresh)
        from django.core.cache import cache
        cache.clear()
        
        logger.info(f"Unified Analysis Complete: Scan {scan_id} | Status: {scan.status}")
        
        # 9. Return result for synchronous callers (run_ai_detection_sync)
        return result

    except Exception as e:
        logger.error(f"Unified Pipeline Error {scan_id}: {e}")
        traceback.print_exc()
        
        # Generate binary verdict through verdict_engine instead of ERROR
        from ai_scan.verdict_engine import final_verdict
        from ai_scan.verdict_gate import enforce_public_verdict
        verdict = final_verdict({
            "neural_confidence": 0.0,
            "metadata_stripped": True,
            "ai_disclosure": False
        })
        verdict = enforce_public_verdict(verdict)
        
        # Fallback State - Mark with binary verdict, not ERROR
        scan.status = verdict
        scan.verdict = verdict
        scan.origin_verdict = verdict
        scan.ai_score = 0.0
        scan.manipulation_indicators = [f"System Error: {str(e)}"]
        scan.save()
        
        ForensicEvent.objects.create(
            scan=scan,
            event_type="ANALYSIS_CRASHED",
            details={"error": str(e), "fallback_verdict": verdict}
        )
        
        # Return a result dict for synchronous callers
        return {
            "status": verdict,
            "verdict": verdict,
            "ai_score": 0.0,
            "confidence": 0.0,
            "reason": f"Analysis error: {str(e)}. Fallback verdict assigned.",
            "indicators": [f"System Error: {str(e)}"],
            "signals": []
        }



