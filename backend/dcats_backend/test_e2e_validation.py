#!/usr/bin/env python
"""End-to-End Validation Script for DCATS Project"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from ai_scan.verdict_engine import decide_verdict, AnalysisInput, AI_GENERATED, AUTHENTIC
from ai_scan.verdict_gate import enforce_public_verdict, VALID_VERDICTS, LEGACY_VERDICTS

def test_verdict_logic():
    """Test all verdict logic scenarios"""
    print("=== VERDICT LOGIC TESTS ===")
    
    tests = [
        ("Strong AI (90%)", AnalysisInput(neural_confidence=0.90), AI_GENERATED),
        ("C2PA AI Verified", AnalysisInput(c2pa_ai_verified=True), AI_GENERATED),
        ("AI Platform Sig", AnalysisInput(ai_platform_signature_verified=True), AI_GENERATED),
        ("Weak AI + Camera", AnalysisInput(neural_confidence=0.60, real_camera_verified=True, genuine_exif_pipeline=True, bayer_pattern_consistent=True), AUTHENTIC),
        ("Weak AI no Camera", AnalysisInput(neural_confidence=0.60), AI_GENERATED),
        ("No AI signals", AnalysisInput(neural_confidence=0.20), AUTHENTIC),
        ("GPS+Time proof", AnalysisInput(neural_confidence=0.55, has_gps_coordinates=True, has_capture_timestamp=True), AUTHENTIC),
        ("AI Disclosure", AnalysisInput(has_ai_disclosure=True, disclosure_confidence='HIGH'), AI_GENERATED),
    ]
    
    passed = 0
    for name, input_data, expected in tests:
        result = decide_verdict(input_data)
        status = "PASS" if result.verdict == expected else "FAIL"
        if result.verdict == expected:
            passed += 1
        print(f"  {name}: {result.verdict} (expected {expected}) - {status}")
    
    print(f"\nVerdict Tests: {passed}/{len(tests)} passed")
    return passed == len(tests)

def test_legacy_conversion():
    """Test legacy verdict conversion"""
    print("\n=== LEGACY VERDICT CONVERSION ===")
    
    legacy_tests = ['ANALYZING', 'PENDING', 'LIKELY_AI', 'UNCERTAIN', 'INCONCLUSIVE', 'UNKNOWN', 'ERROR']
    all_converted = True
    
    for legacy in legacy_tests:
        converted = enforce_public_verdict(legacy)
        status = "OK" if converted == AI_GENERATED else "FAIL"
        if converted != AI_GENERATED:
            all_converted = False
        print(f"  {legacy} -> {converted} ({status})")
    
    print(f"\nLegacy Conversion: {'ALL PASS' if all_converted else 'SOME FAILED'}")
    return all_converted

def test_api_keys():
    """Test API keys are configured"""
    print("\n=== API CONFIGURATION ===")
    from django.conf import settings
    
    keys = [
        'SIGHTENGINE_API_USER',
        'SIGHTENGINE_API_SECRET', 
        'VIRUSTOTAL_API_KEY',
        'SHODAN_API_KEY',
        'IPINFO_API_KEY',
    ]
    
    all_present = True
    for key in keys:
        value = getattr(settings, key, None)
        status = "OK" if value else "MISSING"
        if not value:
            all_present = False
        print(f"  {key}: {status}")
    
    return all_present

def test_exiftool():
    """Test ExifTool availability"""
    print("\n=== EXIFTOOL CHECK ===")
    from pathlib import Path
    from django.conf import settings
    
    exif_path = Path(settings.BASE_DIR).parent / 'bin' / 'exiftool-13.44_64' / 'exiftool-13.44_64' / 'exiftool.exe'
    exists = exif_path.exists()
    print(f"  ExifTool: {'FOUND' if exists else 'MISSING'} ({exif_path})")
    return exists

def test_database_models():
    """Test database model constraints"""
    print("\n=== DATABASE MODEL CHECK ===")
    from scans.models import Scan
    
    # Check STATUS_CHOICES
    status_choices = [c[0] for c in Scan.STATUS_CHOICES]
    binary_only = set(status_choices) == {'AUTHENTIC', 'AI_GENERATED'}
    print(f"  STATUS_CHOICES binary only: {'YES' if binary_only else 'NO'} ({status_choices})")
    
    # Check ORIGIN_CHOICES
    origin_choices = [c[0] for c in Scan.ORIGIN_CHOICES]
    origin_binary = set(origin_choices) == {'AUTHENTIC', 'AI_GENERATED'}
    print(f"  ORIGIN_CHOICES binary only: {'YES' if origin_binary else 'NO'} ({origin_choices})")
    
    return binary_only and origin_binary

if __name__ == '__main__':
    print("=" * 60)
    print("DCATS END-TO-END VALIDATION")
    print("=" * 60)
    
    results = []
    results.append(("Verdict Logic", test_verdict_logic()))
    results.append(("Legacy Conversion", test_legacy_conversion()))
    results.append(("API Keys", test_api_keys()))
    results.append(("ExifTool", test_exiftool()))
    results.append(("Database Models", test_database_models()))
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    all_pass = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_pass = False
        print(f"  {name}: {status}")
    
    print("\n" + ("ALL TESTS PASSED" if all_pass else "SOME TESTS FAILED"))
    sys.exit(0 if all_pass else 1)
