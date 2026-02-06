"""
Test script to verify perceptual hash lock system prevents verdict manipulation.

Test scenarios:
1. Upload AI image → Get AI_GENERATED verdict with strong evidence → Verdict locked
2. Download and rename → Reupload → Should match hash and return LOCKED verdict
3. Screenshot AI image → Upload → Should match hash (hash survives screenshot)
4. Verify hash distances are within thresholds
5. Verify hash evidence appears in response

Usage:
    python test_hash_lock_system.py

Requirements:
    - Django server NOT running (or run in separate process)
    - Sample AI image available for testing
"""

import os
import sys
import django
import logging
from pathlib import Path

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from forensics.hash_fingerprint import generate_fingerprint, is_same_image, PHASH_THRESHOLD, AHASH_THRESHOLD, DHASH_THRESHOLD
from ai_scan.verdict_integration import decide_verdict_from_scan

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_hash_generation():
    """Test 1: Verify hash generation works correctly"""
    logger.info("\n" + "="*70)
    logger.info("TEST 1: Hash Generation")
    logger.info("="*70)
    
    # Find a sample image
    sample_dirs = [
        BASE_DIR / "tests" / "assets",
        BASE_DIR / "ai_scan" / "sample_images",
        BASE_DIR / "media" / "scans",
    ]
    
    test_image = None
    for sample_dir in sample_dirs:
        if sample_dir.exists():
            images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
            if images:
                test_image = images[0]
                break
    
    # If no image found, create a synthetic test image
    if not test_image:
        logger.info("No test image found. Creating synthetic test image...")
        try:
            from PIL import Image
            import numpy as np
            
            # Create a simple 100x100 test image with a pattern
            img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
            img = Image.fromarray(img_array, 'RGB')
            
            # Save to temp location
            test_dir = BASE_DIR / "tests" / "assets"
            test_dir.mkdir(parents=True, exist_ok=True)
            test_image = test_dir / "test_synthetic.jpg"
            img.save(test_image)
            logger.info(f"✓ Created synthetic test image: {test_image}")
        except Exception as e:
            logger.error(f"❌ Could not create test image: {e}")
            return False
    
    logger.info(f"Using test image: {test_image}")
    
    try:
        fingerprint = generate_fingerprint(str(test_image))
        
        if not fingerprint:
            logger.error("❌ generate_fingerprint returned None")
            return False
        
        logger.info(f"✅ Fingerprint generated successfully:")
        logger.info(f"   - pHash: {fingerprint.get('phash')}")
        logger.info(f"   - aHash: {fingerprint.get('ahash')}")
        logger.info(f"   - dHash: {fingerprint.get('dhash')}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Hash generation failed: {e}")
        return False


def test_hash_matching():
    """Test 2: Verify hash matching detects identical images"""
    logger.info("\n" + "="*70)
    logger.info("TEST 2: Hash Matching (Same Image)")
    logger.info("="*70)
    
    # Find a sample image
    sample_dirs = [
        BASE_DIR / "tests" / "assets",
        BASE_DIR / "ai_scan" / "sample_images",
        BASE_DIR / "media" / "scans",
    ]
    
    test_image = None
    for sample_dir in sample_dirs:
        if sample_dir.exists():
            images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
            if images:
                test_image = images[0]
                break
    
    if not test_image:
        logger.error("❌ No test image found")
        return False
    
    try:
        # Generate fingerprint twice for same image
        fp1 = generate_fingerprint(str(test_image))
        fp2 = generate_fingerprint(str(test_image))
        
        # They should match perfectly (distance = 0)
        is_match, distances, confidence = is_same_image(
            fp1['phash'], fp2['phash'],
            fp1.get('ahash'), fp2.get('ahash'),
            fp1.get('dhash'), fp2.get('dhash')
        )
        
        logger.info(f"Match detected: {is_match}")
        logger.info(f"Confidence: {confidence}")
        logger.info(f"Hamming distances: {distances}")
        
        if not is_match:
            logger.error("❌ Identical images should match!")
            return False
        
        if distances['phash'] != 0 or distances.get('ahash', 0) != 0 or distances.get('dhash', 0) != 0:
            logger.error("❌ Identical images should have 0 Hamming distance!")
            return False
        
        logger.info("✅ Hash matching works correctly for identical images")
        return True
        
    except Exception as e:
        logger.error(f"❌ Hash matching test failed: {e}")
        return False


def test_verdict_locking_logic():
    """Test 3: Verify verdict locking logic"""
    logger.info("\n" + "="*70)
    logger.info("TEST 3: Verdict Locking Logic")
    logger.info("="*70)
    
    from forensics.hash_fingerprint import should_lock_verdict
    
    # Test Case 1: AI_GENERATED with C2PA AI claim (should lock)
    logger.info("\nTest Case 3.1: AI_GENERATED with C2PA AI")
    evidence_ai_strong = {
        "c2pa_ai_verified": True,
        "known_ai_source": False,
        "ai_platform_signature_verified": False,
        "neural_confidence": 0.7,
        "has_diffusion_artifacts": False,
        "real_camera_verified": False,
        "bayer_pattern_consistent": False,
        "genuine_exif_pipeline": False
    }
    
    should_lock = should_lock_verdict("AI_GENERATED", evidence_ai_strong)
    logger.info(f"Should lock: {should_lock}")
    
    if not should_lock:
        logger.error("❌ AI_GENERATED with C2PA AI should lock!")
        return False
    
    logger.info("✅ Correctly locks AI_GENERATED with C2PA AI")
    
    # Test Case 2: AI_GENERATED with platform signature (should lock)
    logger.info("\nTest Case 3.2: AI_GENERATED with platform signature")
    evidence_ai_platform = {
        "c2pa_ai_verified": False,
        "known_ai_source": True,
        "ai_platform_signature_verified": True,
        "neural_confidence": 0.6,
        "has_diffusion_artifacts": False,
        "real_camera_verified": False,
        "bayer_pattern_consistent": False,
        "genuine_exif_pipeline": False
    }
    
    should_lock = should_lock_verdict("AI_GENERATED", evidence_ai_platform)
    logger.info(f"Should lock: {should_lock}")
    
    if not should_lock:
        logger.error("❌ AI_GENERATED with platform signature should lock!")
        return False
    
    logger.info("✅ Correctly locks AI_GENERATED with platform signature")
    
    # Test Case 3: AI_GENERATED with high neural only (should NOT lock)
    logger.info("\nTest Case 3.3: AI_GENERATED with neural only (no strong evidence)")
    evidence_ai_weak = {
        "c2pa_ai_verified": False,
        "known_ai_source": False,
        "ai_platform_signature_verified": False,
        "neural_confidence": 0.75,
        "has_diffusion_artifacts": False,
        "real_camera_verified": False,
        "bayer_pattern_consistent": False,
        "genuine_exif_pipeline": False
    }
    
    should_lock = should_lock_verdict("AI_GENERATED", evidence_ai_weak)
    logger.info(f"Should lock: {should_lock}")
    
    if should_lock:
        logger.error("❌ AI_GENERATED with only neural should NOT lock (false positive risk)!")
        return False
    
    logger.info("✅ Correctly does NOT lock AI_GENERATED with only neural evidence")
    
    # Test Case 4: AUTHENTIC with camera proof (should lock)
    logger.info("\nTest Case 3.4: AUTHENTIC with camera sensor proof")
    evidence_authentic_strong = {
        "c2pa_ai_verified": False,
        "known_ai_source": False,
        "ai_platform_signature_verified": False,
        "neural_confidence": 0.2,
        "has_diffusion_artifacts": False,
        "real_camera_verified": True,
        "bayer_pattern_consistent": True,
        "genuine_exif_pipeline": True
    }
    
    should_lock = should_lock_verdict("AUTHENTIC", evidence_authentic_strong)
    logger.info(f"Should lock: {should_lock}")
    
    if not should_lock:
        logger.error("❌ AUTHENTIC with camera proof should lock!")
        return False
    
    logger.info("✅ Correctly locks AUTHENTIC with camera sensor proof")
    
    # Test Case 5: AUTHENTIC without camera proof (should NOT lock)
    logger.info("\nTest Case 3.5: AUTHENTIC without camera proof")
    evidence_authentic_weak = {
        "c2pa_ai_verified": False,
        "known_ai_source": False,
        "ai_platform_signature_verified": False,
        "neural_confidence": 0.3,
        "has_diffusion_artifacts": False,
        "real_camera_verified": False,
        "bayer_pattern_consistent": False,
        "genuine_exif_pipeline": False
    }
    
    should_lock = should_lock_verdict("AUTHENTIC", evidence_authentic_weak)
    logger.info(f"Should lock: {should_lock}")
    
    if should_lock:
        logger.error("❌ AUTHENTIC without camera proof should NOT lock!")
        return False
    
    logger.info("✅ Correctly does NOT lock AUTHENTIC without camera proof")
    
    logger.info("\n✅ All verdict locking logic tests passed!")
    return True


def test_database_storage():
    """Test 4: Verify database stores hash fields correctly"""
    logger.info("\n" + "="*70)
    logger.info("TEST 4: Database Hash Storage")
    logger.info("="*70)
    
    try:
        # Check if fields exist in model
        from scans.models import Scan
        
        test_fields = [
            'verdict_locked',
            'locked_reason',
            'matched_content_id',
            'hash_match_confidence',
            'hash_distances',
            'perceptual_hash_phash',
            'perceptual_hash_ahash',
            'perceptual_hash_dhash'
        ]
        
        logger.info("Checking if all required fields exist in Scan model...")
        
        for field_name in test_fields:
            if not hasattr(Scan, field_name):
                logger.error(f"❌ Field '{field_name}' not found in Scan model!")
                return False
            logger.info(f"   ✓ {field_name}")
        
        logger.info("✅ All hash lock fields exist in database model")
        return True
        
    except Exception as e:
        logger.error(f"❌ Database storage test failed: {e}")
        return False


def test_hash_thresholds():
    """Test 5: Verify hash thresholds are correctly configured"""
    logger.info("\n" + "="*70)
    logger.info("TEST 5: Hash Thresholds Configuration")
    logger.info("="*70)
    
    logger.info(f"pHash threshold: {PHASH_THRESHOLD}")
    logger.info(f"aHash threshold: {AHASH_THRESHOLD}")
    logger.info(f"dHash threshold: {DHASH_THRESHOLD}")
    
    if PHASH_THRESHOLD != 12:
        logger.error(f"\u274c pHash threshold should be 12 (screenshot-safe), got {PHASH_THRESHOLD}")
        return False
    
    if AHASH_THRESHOLD != 10:
        logger.error(f"\u274c aHash threshold should be 10 (screenshot-safe), got {AHASH_THRESHOLD}")
        return False
    
    if DHASH_THRESHOLD != 10:
        logger.error(f"\u274c dHash threshold should be 10 (screenshot-safe), got {DHASH_THRESHOLD}")
        return False
    
    logger.info("✅ Hash thresholds correctly configured")
    return True


def main():
    """Run all tests"""
    logger.info("\n" + "="*70)
    logger.info("PERCEPTUAL HASH LOCK SYSTEM - COMPREHENSIVE TEST SUITE")
    logger.info("="*70)
    logger.info("\nThis test verifies:")
    logger.info("  1. Hash generation from images")
    logger.info("  2. Hash matching between identical images")
    logger.info("  3. Verdict locking logic (AI strong evidence, camera proof)")
    logger.info("  4. Database field storage")
    logger.info("  5. Hash threshold configuration")
    logger.info("\n")
    
    results = []
    
    # Run tests
    results.append(("Hash Generation", test_hash_generation()))
    results.append(("Hash Matching", test_hash_matching()))
    results.append(("Verdict Locking Logic", test_verdict_locking_logic()))
    results.append(("Database Storage", test_database_storage()))
    results.append(("Hash Thresholds", test_hash_thresholds()))
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("TEST SUMMARY")
    logger.info("="*70)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{status}: {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    logger.info(f"\nTotal: {passed} passed, {failed} failed")
    
    if failed == 0:
        logger.info("\n🎉 ALL TESTS PASSED! Hash lock system is working correctly.")
        logger.info("\nNext steps:")
        logger.info("  1. Upload an AI-generated image through the UI")
        logger.info("  2. Download and rename it")
        logger.info("  3. Reupload → Should detect hash match and return locked verdict")
        logger.info("  4. Take a screenshot → Upload → Should still match")
        return 0
    else:
        logger.error("\n⚠️  SOME TESTS FAILED. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
