"""
COMPREHENSIVE SYSTEM VALIDATION SCRIPT
Tests all critical components of the DCATS system end-to-end.

This validates:
1. Backend API Configuration (API keys, database)
2. Verdict Logic (no default fallbacks)
3. Metadata Extraction (including GPS)
4. Hash Lock System
5. OSINT Tools Integration
6. Database Integrity
"""

import os
import sys
import django
import logging
import json
from pathlib import Path

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.conf import settings
from scans.models import Scan
from ai_scan.verdict_engine import decide_verdict, AnalysisInput
from ai_scan.verdict_integration import decide_verdict_from_scan

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def print_section(title):
    """Print formatted section header"""
    logger.info("\n" + "="*80)
    logger.info(f"  {title}")
    logger.info("="*80)


def test_api_keys():
    """Test 1: Verify all API keys are configured"""
    print_section("TEST 1: API KEYS CONFIGURATION")
    
    api_keys = {
        "VirusTotal": getattr(settings, 'VIRUSTOTAL_API_KEY', ''),
        "Shodan": getattr(settings, 'SHODAN_API_KEY', ''),
        "Sightengine User": getattr(settings, 'SIGHTENGINE_API_USER', ''),
        "Sightengine Secret": getattr(settings, 'SIGHTENGINE_API_SECRET', ''),
        "Hive": getattr(settings, 'HIVE_API_KEY', ''),
        "ExifTool Path": getattr(settings, 'EXIFTOOL_PATH', ''),
    }
    
    all_configured = True
    for name, value in api_keys.items():
        status = "✅ Configured" if value else "❌ Missing"
        logger.info(f"  {name}: {status}")
        if not value and name not in ["ExifTool Path"]:
            all_configured = False
    
    # Check if ExifTool exists
    exiftool_path = Path(api_keys["ExifTool Path"])
    if exiftool_path.exists():
        logger.info(f"  ExifTool: ✅ Found at {exiftool_path}")
    else:
        logger.info(f"  ExifTool: ⚠️ Path configured but file not found")
    
    return all_configured


def test_verdict_logic():
    """Test 2: Verify verdict logic has no default fallbacks"""
    print_section("TEST 2: VERDICT LOGIC (NO DEFAULT FALLBACKS)")
    
    test_cases = [
        {
            "name": "AI with C2PA proof",
            "input": AnalysisInput(c2pa_ai_verified=True, neural_confidence=0.9),
            "expected_verdict": "AI_GENERATED",
            "should_not_be": "AUTHENTIC"
        },
        {
            "name": "Real camera with GPS",
            "input": AnalysisInput(
                real_camera_verified=True,
                has_gps_coordinates=True,
                has_capture_timestamp=True,
                neural_confidence=0.3
            ),
            "expected_verdict": "AUTHENTIC",
            "should_not_be": "AI_GENERATED"
        },
        {
            "name": "Neural 90% (strong AI signal)",
            "input": AnalysisInput(neural_confidence=0.90),
            "expected_verdict": "AI_GENERATED",
            "should_not_be": "AUTHENTIC"
        },
        {
            "name": "Neural 60% + camera proof (weak override)",
            "input": AnalysisInput(
                neural_confidence=0.60,
                real_camera_verified=True,
                genuine_exif_pipeline=True
            ),
            "expected_verdict": "AUTHENTIC",
            "should_not_be": "AI_GENERATED"
        },
        {
            "name": "Neural 60% no camera (conservative)",
            "input": AnalysisInput(neural_confidence=0.60),
            "expected_verdict": "AI_GENERATED",
            "should_not_be": "AUTHENTIC"
        },
        {
            "name": "No AI signals (trust absence)",
            "input": AnalysisInput(neural_confidence=0.2),
            "expected_verdict": "AUTHENTIC",
            "should_not_be": "AI_GENERATED"
        },
    ]
    
    all_passed = True
    for test in test_cases:
        result = decide_verdict(test["input"])
        
        if result.verdict == test["expected_verdict"]:
            logger.info(f"  ✅ {test['name']}: {result.verdict} (confidence: {result.confidence:.2f})")
        else:
            logger.error(f"  ❌ {test['name']}: Got {result.verdict}, expected {test['expected_verdict']}")
            all_passed = False
        
        # Verify no default fallback
        if result.verdict == test["should_not_be"]:
            logger.error(f"  ❌ CRITICAL: {test['name']} returned wrong verdict {result.verdict}!")
            all_passed = False
    
    return all_passed


def test_metadata_extraction():
    """Test 3: Verify metadata extraction capabilities"""
    print_section("TEST 3: METADATA EXTRACTION")
    
    try:
        from osint.services import ExifToolService
        
        # Check if ExifTool is available
        exiftool_path = getattr(settings, 'EXIFTOOL_PATH', '')
        if not exiftool_path or not Path(exiftool_path).exists():
            logger.warning("  ⚠️ ExifTool not found - metadata extraction may be limited")
            return False
        
        logger.info(f"  ✅ ExifTool available at: {exiftool_path}")
        
        # Test with a sample image
        sample_dirs = [
            BASE_DIR / "tests" / "assets",
            BASE_DIR / "ai_scan" / "sample_images",
        ]
        
        test_image = None
        for sample_dir in sample_dirs:
            if sample_dir.exists():
                images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
                if images:
                    test_image = images[0]
                    break
        
        if test_image:
            logger.info(f"  📸 Testing with: {test_image.name}")
            result = ExifToolService.analyze(str(test_image))
            
            if result and isinstance(result, dict) and result.get('status') == 'success':
                metadata = result.get('data', {})
                logger.info(f"  ✅ Metadata extracted via {result.get('tool', 'Unknown')}")
                
                # Check for GPS capability
                if isinstance(metadata, dict):
                    raw_metadata = metadata.get('raw', {}) if 'raw' in metadata else metadata
                    if isinstance(raw_metadata, dict):
                        gps_fields = [k for k in raw_metadata.keys() if 'gps' in k.lower() or 'latitude' in k.lower() or 'longitude' in k.lower()]
                        if gps_fields:
                            logger.info(f"  ✅ GPS fields detected: {', '.join(gps_fields[:3])}")
                        else:
                            logger.info(f"  ℹ️ No GPS data in test image (not an error)")
                
                return True
            else:
                logger.warning("  ⚠️ No metadata extracted from test image")
                return False
        else:
            logger.warning("  ⚠️ No test image found for metadata extraction test")
            return False
            
    except Exception as e:
        logger.error(f"  ❌ Metadata extraction test failed: {e}")
        return False


def test_hash_lock_system():
    """Test 4: Verify perceptual hash lock system"""
    print_section("TEST 4: PERCEPTUAL HASH LOCK SYSTEM")
    
    try:
        from forensics.hash_fingerprint import generate_fingerprint, is_same_image, should_lock_verdict
        
        # Test hash generation
        sample_dirs = [
            BASE_DIR / "tests" / "assets",
            BASE_DIR / "ai_scan" / "sample_images",
        ]
        
        test_image = None
        for sample_dir in sample_dirs:
            if sample_dir.exists():
                images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
                if images:
                    test_image = images[0]
                    break
        
        if not test_image:
            logger.warning("  ⚠️ No test image found")
            return False
        
        # Test fingerprint generation
        fp = generate_fingerprint(str(test_image))
        if fp and fp.get('phash'):
            logger.info(f"  ✅ Hash generation works: pHash={fp['phash'][:16]}...")
        else:
            logger.error("  ❌ Hash generation failed")
            return False
        
        # Test hash matching
        fp2 = generate_fingerprint(str(test_image))
        is_match, distances, confidence = is_same_image(
            fp['phash'], fp2['phash'],
            fp.get('ahash'), fp2.get('ahash'),
            fp.get('dhash'), fp2.get('dhash')
        )
        
        if is_match and distances['phash'] == 0:
            logger.info(f"  ✅ Hash matching works: confidence={confidence}")
        else:
            logger.error("  ❌ Hash matching failed for identical images")
            return False
        
        # Test verdict locking logic
        lock_cases = [
            ("AI with C2PA", "AI_GENERATED", {"c2pa_ai_verified": True}, True),
            ("AI neural only", "AI_GENERATED", {"neural_confidence": 0.7}, False),
            ("Real camera", "AUTHENTIC", {"real_camera_verified": True}, True),
            ("Real no camera", "AUTHENTIC", {}, False),
        ]
        
        all_lock_tests_passed = True
        for name, verdict, evidence, should_lock in lock_cases:
            result = should_lock_verdict(verdict, evidence)
            if result == should_lock:
                logger.info(f"  ✅ Lock logic: {name} -> {'LOCK' if should_lock else 'NO LOCK'}")
            else:
                logger.error(f"  ❌ Lock logic failed: {name}")
                all_lock_tests_passed = False
        
        return all_lock_tests_passed
        
    except Exception as e:
        logger.error(f"  ❌ Hash lock test failed: {e}")
        return False


def test_database_integrity():
    """Test 5: Verify database models and fields"""
    print_section("TEST 5: DATABASE INTEGRITY")
    
    try:
        # Check Scan model fields
        required_fields = [
            'verdict_locked',
            'locked_reason',
            'matched_content_id',
            'hash_match_confidence',
            'perceptual_hash_phash',
            'perceptual_hash_ahash',
            'perceptual_hash_dhash',
            'tutor_verdict',
            'tutor_reason',
            'tutor_confidence',
        ]
        
        all_present = True
        for field_name in required_fields:
            if hasattr(Scan, field_name):
                logger.info(f"  ✅ {field_name}")
            else:
                logger.error(f"  ❌ Missing field: {field_name}")
                all_present = False
        
        # Test database connection
        try:
            scan_count = Scan.objects.count()
            logger.info(f"  ✅ Database accessible: {scan_count} scans in database")
        except Exception as e:
            logger.error(f"  ❌ Database connection failed: {e}")
            return False
        
        return all_present
        
    except Exception as e:
        logger.error(f"  ❌ Database integrity test failed: {e}")
        return False


def test_osint_tools():
    """Test 6: Verify OSINT tools configuration"""
    print_section("TEST 6: OSINT TOOLS STATUS")
    
    try:
        # Get API keys directly from settings
        tools_status = {
            "VirusTotal": bool(getattr(settings, 'VIRUSTOTAL_API_KEY', '')),
            "Shodan": bool(getattr(settings, 'SHODAN_API_KEY', '')),
            "ExifTool": Path(getattr(settings, 'EXIFTOOL_PATH', '')).exists(),
            "Sightengine": bool(getattr(settings, 'SIGHTENGINE_API_USER', '') and getattr(settings, 'SIGHTENGINE_API_SECRET', '')),
        }
        
        all_ready = True
        for tool, ready in tools_status.items():
            status = "✅ Ready" if ready else "❌ Not configured"
            logger.info(f"  {tool}: {status}")
            if not ready:
                all_ready = False
        
        return all_ready
        
    except Exception as e:
        logger.error(f"  ❌ OSINT tools test failed: {e}")
        return False


def main():
    """Run all validation tests"""
    logger.info("\n" + "█"*80)
    logger.info("█" + " "*78 + "█")
    logger.info("█" + "  DCATS COMPREHENSIVE SYSTEM VALIDATION".center(78) + "█")
    logger.info("█" + " "*78 + "█")
    logger.info("█"*80)
    
    results = {}
    
    # Run all tests
    results["API Keys"] = test_api_keys()
    results["Verdict Logic"] = test_verdict_logic()
    results["Metadata Extraction"] = test_metadata_extraction()
    results["Hash Lock System"] = test_hash_lock_system()
    results["Database Integrity"] = test_database_integrity()
    results["OSINT Tools"] = test_osint_tools()
    
    # Print summary
    print_section("VALIDATION SUMMARY")
    
    passed = 0
    failed = 0
    warnings = 0
    
    for test_name, result in results.items():
        if result is True:
            logger.info(f"  ✅ PASS: {test_name}")
            passed += 1
        elif result is False:
            logger.error(f"  ❌ FAIL: {test_name}")
            failed += 1
        else:
            logger.warning(f"  ⚠️ WARNING: {test_name}")
            warnings += 1
    
    logger.info(f"\n  Total: {passed} passed, {failed} failed, {warnings} warnings")
    
    if failed == 0:
        logger.info("\n  🎉 ALL CRITICAL TESTS PASSED!")
        logger.info("\n  ✅ System is ready for operation")
        logger.info("  ✅ No default/fallback verdicts detected")
        logger.info("  ✅ Verdict logic follows defined feature logic strictly")
        return 0
    else:
        logger.error("\n  ⚠️ SOME TESTS FAILED - Review errors above")
        return 1


if __name__ == "__main__":
    sys.exit(main())
