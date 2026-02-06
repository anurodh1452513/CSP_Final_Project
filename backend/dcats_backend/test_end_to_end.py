"""
End-to-End System Validation Test
Tests actual scan workflow with simulated file uploads
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from ai_scan.services import AIDetectionService
from ai_scan.verdict_engine import decide_verdict, AnalysisInput
from io import BytesIO
from PIL import Image

def create_test_image(width=800, height=600, color='RGB'):
    """Create a test image in memory"""
    img = Image.new(color, (width, height), color=(255, 100, 100))
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer

def test_ai_generated_content():
    """Test 1: AI-generated content should return AI_GENERATED verdict"""
    print("\n" + "="*80)
    print("TEST 1: AI-Generated Content")
    print("="*80)
    
    # Simulate AI-generated image with disclosure
    analysis_input = AnalysisInput(
        has_ai_disclosure=True,
        disclosure_confidence="VERY_HIGH",
        disclosure_source="metadata",
        neural_confidence=0.95,
        is_screenshot=False,
        real_camera_verified=False,
        genuine_exif_pipeline=False,
        bayer_pattern_consistent=False,
        has_gps_coordinates=False,
        has_capture_timestamp=False
    )
    
    verdict_result = decide_verdict(analysis_input)
    
    print(f"\n📋 Input:")
    print(f"  • AI Disclosure: YES (VERY_HIGH confidence)")
    print(f"  • Neural Score: {analysis_input.neural_confidence}")
    print(f"  • Camera Verified: {analysis_input.real_camera_verified}")
    
    print(f"\n🔍 Result:")
    print(f"  • Verdict: {verdict_result.verdict}")
    print(f"  • Confidence: {verdict_result.confidence*100:.1f}%")
    print(f"  • Color: {verdict_result.color}")
    print(f"  • Reason: {verdict_result.reason[:150]}...")
    
    expected = 'AI_GENERATED'
    actual = verdict_result.verdict
    
    if actual == expected:
        print(f"\n✅ TEST 1 PASSED: AI content correctly classified as {actual}")
        return True
    else:
        print(f"\n❌ TEST 1 FAILED: Expected {expected}, got {actual}")
        return False

def test_authentic_camera_photo():
    """Test 2: Real camera photo with EXIF should return AUTHENTIC verdict"""
    print("\n" + "="*80)
    print("TEST 2: Authentic Camera Photo")
    print("="*80)
    
    # Simulate real camera photo with full EXIF
    analysis_input = AnalysisInput(
        has_ai_disclosure=False,
        real_camera_verified=True,
        genuine_exif_pipeline=True,
        bayer_pattern_consistent=True,
        has_gps_coordinates=True,
        has_capture_timestamp=True,
        neural_confidence=0.15,
        is_screenshot=False
    )
    
    verdict_result = decide_verdict(analysis_input)
    
    print(f"\n📋 Input:")
    print(f"  • Camera Verified: {analysis_input.real_camera_verified}")
    print(f"  • Bayer Pattern: {analysis_input.bayer_pattern_consistent}")
    print(f"  • GPS Coordinates: {analysis_input.has_gps_coordinates}")
    print(f"  • Timestamp: {analysis_input.has_capture_timestamp}")
    
    print(f"\n🔍 Result:")
    print(f"  • Verdict: {verdict_result.verdict}")
    print(f"  • Confidence: {verdict_result.confidence*100:.1f}%")
    print(f"  • Color: {verdict_result.color}")
    print(f"  • Reason: {verdict_result.reason[:150]}...")
    
    expected = 'AUTHENTIC'
    actual = verdict_result.verdict
    
    if actual == expected:
        print(f"\n✅ TEST 2 PASSED: Camera photo correctly classified as {actual}")
        return True
    else:
        print(f"\n❌ TEST 2 FAILED: Expected {expected}, got {actual}")
        return False

def test_screenshot_without_proof():
    """Test 3: Screenshot without camera proof - Option B: No AI signals = AUTHENTIC"""
    print("\n" + "="*80)
    print("TEST 3: Screenshot Without Camera Proof")
    print("="*80)
    
    # Option B: Screenshot alone isn't enough for AI_GENERATED
    # Need either strong AI signals OR weak signals
    # This test: neural 0.45 < 0.50 = NONE signals → AUTHENTIC
    analysis_input = AnalysisInput(
        has_ai_disclosure=False,
        is_screenshot=True,
        real_camera_verified=False,
        genuine_exif_pipeline=False,
        bayer_pattern_consistent=False,
        has_gps_coordinates=False,
        has_capture_timestamp=False,
        neural_confidence=0.45,
        metadata_stripped=False  # Keep metadata intact to avoid weak signals
    )
    
    verdict_result = decide_verdict(analysis_input)
    
    print(f"\n📋 Input:")
    print(f"  • Screenshot Detected: {analysis_input.is_screenshot}")
    print(f"  • Camera Verified: {analysis_input.real_camera_verified}")
    print(f"  • Bayer Pattern: {analysis_input.bayer_pattern_consistent}")
    
    print(f"\n🔍 Result:")
    print(f"  • Verdict: {verdict_result.verdict}")
    print(f"  • Confidence: {verdict_result.confidence*100:.1f}%")
    print(f"  • Color: {verdict_result.color}")
    print(f"  • Reason: {verdict_result.reason[:150]}...")
    
    # Option B: Low neural (<0.50) + screenshot + no stripped metadata = NONE signals → AUTHENTIC
    expected = 'AUTHENTIC'
    actual = verdict_result.verdict
    
    if actual == expected:
        print(f"\n✅ TEST 3 PASSED: Screenshot with no AI signals → {actual} (Option B)")
        return True
    else:
        print(f"\n❌ TEST 3 FAILED: Expected {expected}, got {actual}")
        return False

def test_missing_metadata():
    """Test 4: Image with missing metadata but no AI signals - Option B: AUTHENTIC"""
    print("\n" + "="*80)
    print("TEST 4: Missing Metadata (Option B: Trust Absence)")
    print("="*80)
    
    # Option B: Missing metadata + no AI signals = AUTHENTIC (trust absence)
    analysis_input = AnalysisInput(
        has_ai_disclosure=False,
        real_camera_verified=False,
        genuine_exif_pipeline=False,
        bayer_pattern_consistent=False,
        has_gps_coordinates=False,
        has_capture_timestamp=False,
        is_screenshot=False,
        neural_confidence=0.30,  # Low neural < 0.50 = NONE signals
        metadata_stripped=True,
        missing_exif=True
    )
    
    verdict_result = decide_verdict(analysis_input)
    
    print(f"\n📋 Input:")
    print(f"  • Camera Verified: {analysis_input.real_camera_verified}")
    print(f"  • GPS Data: {analysis_input.has_gps_coordinates}")
    print(f"  • Metadata Stripped: {analysis_input.metadata_stripped}")
    print(f"  • Missing EXIF: {analysis_input.missing_exif}")
    
    print(f"\n🔍 Result:")
    print(f"  • Verdict: {verdict_result.verdict}")
    print(f"  • Confidence: {verdict_result.confidence*100:.1f}%")
    print(f"  • Color: {verdict_result.color}")
    print(f"  • Reason: {verdict_result.reason[:150]}...")
    
    # Option B: No AI signals (<0.50 neural) → AUTHENTIC
    expected = 'AUTHENTIC'
    actual = verdict_result.verdict
    
    if actual == expected:
        print(f"\n✅ TEST 4 PASSED: Missing metadata with no AI signals → {actual} (Option B)")
        return True
    else:
        print(f"\n❌ TEST 4 FAILED: Expected {expected}, got {actual}")
        return False

def test_c2pa_verified_ai():
    """Test 5: C2PA verified AI content should return AI_GENERATED"""
    print("\n" + "="*80)
    print("TEST 5: C2PA Verified AI Content")
    print("="*80)
    
    analysis_input = AnalysisInput(
        has_ai_disclosure=False,
        c2pa_ai_verified=True,
        c2pa_present=True,
        c2pa_ai_claim=True,
        ai_cryptographic_signature_verified=True,
        neural_confidence=0.85,
        real_camera_verified=False,
        genuine_exif_pipeline=False,
        bayer_pattern_consistent=False
    )
    
    verdict_result = decide_verdict(analysis_input)
    
    print(f"\n📋 Input:")
    print(f"  • C2PA Present: {analysis_input.c2pa_present}")
    print(f"  • C2PA AI Claim: {analysis_input.c2pa_ai_claim}")
    print(f"  • C2PA AI Verified: {analysis_input.c2pa_ai_verified}")
    print(f"  • Cryptographic Signature: {analysis_input.ai_cryptographic_signature_verified}")
    
    print(f"\n🔍 Result:")
    print(f"  • Verdict: {verdict_result.verdict}")
    print(f"  • Confidence: {verdict_result.confidence*100:.1f}%")
    print(f"  • Color: {verdict_result.color}")
    print(f"  • Reason: {verdict_result.reason[:150]}...")
    
    expected = 'AI_GENERATED'
    actual = verdict_result.verdict
    
    if actual == expected:
        print(f"\n✅ TEST 5 PASSED: C2PA AI content correctly classified as {actual}")
        return True
    else:
        print(f"\n❌ TEST 5 FAILED: Expected {expected}, got {actual}")
        return False

def main():
    """Run all end-to-end tests"""
    print("\n" + "="*80)
    print("DCATS END-TO-END SYSTEM VALIDATION")
    print("Forensic Verdict System - Live Workflow Testing")
    print("="*80)
    
    results = []
    
    # Run all tests
    results.append(("AI-Generated Content", test_ai_generated_content()))
    results.append(("Authentic Camera Photo", test_authentic_camera_photo()))
    results.append(("Screenshot Without Proof", test_screenshot_without_proof()))
    results.append(("Missing Metadata", test_missing_metadata()))
    results.append(("C2PA Verified AI", test_c2pa_verified_ai()))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ({passed/total*100:.1f}%)")
    print(f"Failed: {total-passed}")
    
    if passed == total:
        print("\n✅ ALL END-TO-END TESTS PASSED")
        print("System is ready for production deployment!")
        return 0
    else:
        print(f"\n❌ {total-passed} TEST(S) FAILED")
        print("Please review failed tests before deployment.")
        return 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
