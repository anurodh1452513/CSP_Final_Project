"""
COMPREHENSIVE VERDICT LOGIC TEST SUITE
Tests the strict 5-step forensic verdict logic against real-world scenarios
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_scan.verdict_engine import decide_verdict, AnalysisInput

def test_verdict_logic():
    """
    Test Cases as specified in forensic requirements
    """
    
    print("=" * 80)
    print("COMPREHENSIVE VERDICT LOGIC TEST SUITE")
    print("Testing 5-Step Forensic Logic")
    print("=" * 80)
    
    test_cases = []
    
    # ============================================================================
    # Test Case 1: AI image from known AI platform
    # ============================================================================
    print("\n[TEST CASE 1] AI image from known AI platform")
    print("-" * 80)
    
    input1 = AnalysisInput(
        has_ai_disclosure=True,
        disclosure_confidence="HIGH",
        disclosure_source="metadata",
        # Metadata can be any state
        missing_exif=True,
        metadata_stripped=True
    )
    
    result1 = decide_verdict(input1)
    expected1 = "AI_GENERATED"
    status1 = "PASS" if result1.verdict == expected1 else "FAIL"
    
    print(f"Input: AI source attribution: YES, Metadata: stripped")
    print(f"Expected: {expected1}")
    print(f"Got: {result1.verdict}")
    print(f"Reason: {result1.reason}")
    print(f"Status: [{status1}]")
    
    test_cases.append({
        "name": "AI platform image",
        "pass": status1 == "PASS"
    })
    
    # ============================================================================
    # Test Case 2: Camera photo with full EXIF
    # ============================================================================
    print("\n[TEST CASE 2] Camera photo with full EXIF")
    print("-" * 80)
    
    input2 = AnalysisInput(
        # No AI attribution
        has_ai_disclosure=False,
        known_ai_source=False,
        
        # Full camera proof
        real_camera_verified=True,
        genuine_exif_pipeline=True,
        bayer_pattern_consistent=True,
        has_gps_coordinates=True,
        has_capture_timestamp=True,
        
        # Not screenshot
        is_screenshot=False,
        metadata_stripped=False,
        missing_exif=False
    )
    
    result2 = decide_verdict(input2)
    expected2 = "AUTHENTIC"
    status2 = "PASS" if result2.verdict == expected2 else "FAIL"
    
    print(f"Input: Camera make/model: present, GPS: present, Timestamp: present")
    print(f"Expected: {expected2}")
    print(f"Got: {result2.verdict}")
    print(f"Reason: {result2.reason}")
    print(f"Status: [{status2}]")
    
    test_cases.append({
        "name": "Full EXIF camera photo",
        "pass": status2 == "PASS"
    })
    
    # ============================================================================
    # Test Case 3: Screenshot of a real photo
    # ============================================================================
    print("\n[TEST CASE 3] Screenshot of a real photo")
    print("-" * 80)
    
    input3 = AnalysisInput(
        # Screenshot detected
        is_screenshot=True,
        
        # Camera metadata missing
        real_camera_verified=False,
        metadata_stripped=True,
        missing_exif=True
    )
    
    result3 = decide_verdict(input3)
    expected3 = "AUTHENTIC"  # Option B: No AI signals detected
    status3 = "PASS" if result3.verdict == expected3 else "FAIL"
    
    print(f"Input: Screenshot: YES, Camera metadata: MISSING")
    print(f"Expected: {expected3}")
    print(f"Got: {result3.verdict}")
    print(f"Reason: {result3.reason}")
    print(f"Status: [{status3}]")
    
    test_cases.append({
        "name": "Screenshot of real photo",
        "pass": status3 == "PASS"
    })
    
    # ============================================================================
    # Test Case 4: WhatsApp/Telegram reupload (OPTION B UPDATE)
    # Real photo but metadata stripped. No AI signals detected.
    # Expected: AUTHENTIC (trust absence of AI signals)
    # ============================================================================
    print("\n[TEST CASE 4] Real image shared via WhatsApp/Telegram")
    print("-" * 80)
    
    input4 = AnalysisInput(
        # Platform re-save detected
        downloaded_content=True,
        
        # EXIF stripped
        metadata_stripped=True,
        missing_exif=True,
        
        # No camera provenance
        real_camera_verified=False,
        genuine_exif_pipeline=False,
        
        # No AI signals (this is a real photo, just stripped metadata)
        neural_confidence=0.0,
        known_ai_source=False
    )
    
    result4 = decide_verdict(input4)
    expected4 = "AUTHENTIC"  # Changed from AI_GENERATED - no AI signals
    status4 = "PASS" if result4.verdict == expected4 else "FAIL"
    
    print(f"Input: Platform re-save: YES, EXIF: stripped, Camera proof: NONE")
    print(f"Expected: {expected4} (Option B: No AI signals detected)")
    print(f"Got: {result4.verdict}")
    print(f"Reason: {result4.reason}")
    print(f"Status: [{status4}]")
    
    test_cases.append({
        "name": "WhatsApp/Telegram reupload",
        "pass": status4 == "PASS"
    })
    
    # ============================================================================
    # Test Case 5: Renamed image file (OPTION B UPDATE)
    # Metadata missing but no AI signals.
    # Expected: AUTHENTIC (trust absence of AI signals)
    # ============================================================================
    print("\n[TEST CASE 5] Renamed image file")
    print("-" * 80)
    
    input5 = AnalysisInput(
        # Filename changed (but this doesn't affect metadata)
        # Metadata missing
        metadata_stripped=True,
        missing_exif=True,
        
        # No camera proof
        real_camera_verified=False,
        
        # No AI signals
        neural_confidence=0.0,
        known_ai_source=False
    )
    
    result5 = decide_verdict(input5)
    expected5 = "AUTHENTIC"  # Changed from AI_GENERATED - no AI signals
    status5 = "PASS" if result5.verdict == expected5 else "FAIL"
    
    print(f"Input: Filename: changed, Metadata: MISSING, Camera proof: NONE")
    print(f"Expected: {expected5} (Option B: No AI signals detected)")
    print(f"Got: {result5.verdict}")
    print(f"Reason: {result5.reason}")
    print(f"Status: [{status5}]")
    
    test_cases.append({
        "name": "Renamed image file",
        "pass": status5 == "PASS"
    })
    
    # ============================================================================
    # Test Case 6: Small image/thumbnail (OPTION B UPDATE)
    # Low resolution, no metadata, but no AI signals.
    # Expected: AUTHENTIC (trust absence of AI signals)
    # ============================================================================
    print("\n[TEST CASE 6] Small image/thumbnail")
    print("-" * 80)
    
    input6 = AnalysisInput(
        # Very low resolution (this is external context, not in AnalysisInput)
        # No EXIF
        missing_exif=True,
        
        # No device or OS information
        metadata_stripped=True,
        
        # No camera proof
        real_camera_verified=False,
        
        # No AI signals
        neural_confidence=0.0,
        known_ai_source=False
    )
    
    result6 = decide_verdict(input6)
    expected6 = "AUTHENTIC"  # Changed from AI_GENERATED - no AI signals
    status6 = "PASS" if result6.verdict == expected6 else "FAIL"
    
    print(f"Input: Resolution: low, EXIF: NONE, Device/OS: NONE")
    print(f"Expected: {expected6} (Option B: No AI signals detected)")
    print(f"Got: {result6.verdict}")
    print(f"Reason: {result6.reason}")
    print(f"Status: [{status6}]")
    
    test_cases.append({
        "name": "Small thumbnail image",
        "pass": status6 == "PASS"
    })
    
    # ============================================================================
    # Test Case 7: Neural AI signals detected
    # ============================================================================
    print("\n[TEST CASE 7] Neural AI signals detected")
    print("-" * 80)
    
    input7 = AnalysisInput(
        # No usable metadata
        missing_exif=True,
        metadata_stripped=True,
        
        # Neural/structural AI signals: YES
        neural_confidence=0.92,
        
        # For current implementation, neural alone isn't enough
        # Need context or high threshold
        # But with missing metadata, should default to AI_GENERATED anyway
        real_camera_verified=False
    )
    
    result7 = decide_verdict(input7)
    expected7 = "AI_GENERATED"
    status7 = "PASS" if result7.verdict == expected7 else "FAIL"
    
    print(f"Input: Metadata: NONE, Neural AI signals: HIGH (92%)")
    print(f"Expected: {expected7}")
    print(f"Got: {result7.verdict}")
    print(f"Reason: {result7.reason}")
    print(f"Status: [{status7}]")
    
    test_cases.append({
        "name": "Neural AI signals detected",
        "pass": status7 == "PASS"
    })
    
    # ============================================================================
    # Test Case 8: Missing identity and location (OPTION B UPDATE)
    # No GPS, timestamp, or metadata BUT no AI signals detected.
    # Expected: AUTHENTIC (trust absence of AI signals)
    # ============================================================================
    print("\n[TEST CASE 8] Clean image but missing identity and location")
    print("-" * 80)
    
    input8 = AnalysisInput(
        # No GPS
        has_gps_coordinates=False,
        
        # No timestamp
        has_capture_timestamp=False,
        
        # No timezone (implied by missing timestamp)
        # No creator identity (not in our current model, but metadata_stripped covers this)
        metadata_stripped=True,
        
        # No camera proof
        real_camera_verified=False,
        
        # No AI signals
        neural_confidence=0.0,
        known_ai_source=False
    )
    
    result8 = decide_verdict(input8)
    expected8 = "AUTHENTIC"  # Changed from AI_GENERATED - no AI signals
    status8 = "PASS" if result8.verdict == expected8 else "FAIL"
    
    print(f"Input: GPS: NONE, Timestamp: NONE, Timezone: NONE, Identity: NONE")
    print(f"Expected: {expected8} (Option B: No AI signals detected)")
    print(f"Got: {result8.verdict}")
    print(f"Reason: {result8.reason}")
    print(f"Status: [{status8}]")
    
    test_cases.append({
        "name": "Missing identity and location",
        "pass": status8 == "PASS"
    })
    
    # ============================================================================
    # Additional Test: Camera photo WITHOUT GPS (studio photo)
    # ============================================================================
    print("\n[ADDITIONAL TEST] Studio camera photo (no GPS)")
    print("-" * 80)
    
    input9 = AnalysisInput(
        # Full camera proof except GPS
        real_camera_verified=True,
        genuine_exif_pipeline=True,
        bayer_pattern_consistent=True,
        
        # Has timestamp but no GPS (indoor/studio photo)
        has_capture_timestamp=True,
        has_gps_coordinates=False,
        
        # Not screenshot
        is_screenshot=False,
        metadata_stripped=False,
        missing_exif=False
    )
    
    result9 = decide_verdict(input9)
    expected9 = "AUTHENTIC"
    status9 = "PASS" if result9.verdict == expected9 else "FAIL"
    
    print(f"Input: Camera: verified, Bayer: YES, Timestamp: YES, GPS: NO")
    print(f"Expected: {expected9} (camera sensor proof sufficient)")
    print(f"Got: {result9.verdict}")
    print(f"Reason: {result9.reason}")
    print(f"Status: [{status9}]")
    print(f"Note: This tests that GPS is not mandatory when camera sensor proof exists")
    
    test_cases.append({
        "name": "Studio photo without GPS",
        "pass": status9 == "PASS"
    })
    
    # ============================================================================
    # SUMMARY
    # ============================================================================
    print("\n\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for tc in test_cases if tc["pass"])
    failed = len(test_cases) - passed
    
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Pass Rate: {passed/len(test_cases)*100:.1f}%")
    
    print("\nTest Breakdown:")
    for i, tc in enumerate(test_cases, 1):
        status = "✓ PASS" if tc["pass"] else "✗ FAIL"
        print(f"  {i}. {tc['name']}: {status}")
    
    if failed == 0:
        print("\n✅ ALL TESTS PASSED - Verdict logic is correct")
        return 0
    else:
        print(f"\n❌ {failed} TESTS FAILED - Review verdict logic")
        return 1


if __name__ == "__main__":
    sys.exit(test_verdict_logic())
