"""
COMPREHENSIVE END-TO-END SYSTEM TEST
Tests backend configuration, external APIs, verdict logic, and system integrity
"""
import os
import sys
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.conf import settings
from scans.models import Scan
from ai_scan.verdict_engine import decide_verdict, AnalysisInput
from users.models import User
import requests
import subprocess

print("=" * 100)
print("COMPREHENSIVE END-TO-END SYSTEM TEST")
print("=" * 100)
print()

# ========================================
# TEST 1: BACKEND CONFIGURATION
# ========================================
print("TEST 1: Backend Configuration Check")
print("-" * 100)

config_status = {}

# Check required settings
required_settings = [
    'SECRET_KEY',
    'DEBUG',
    'ALLOWED_HOSTS',
    'EXIFTOOL_PATH',
    'FFPROBE_PATH',
    'VIRUSTOTAL_API_KEY',
    'SIGHTENGINE_API_USER',
    'SIGHTENGINE_API_SECRET',
    'HIVE_API_KEY',
]

for setting in required_settings:
    value = getattr(settings, setting, None)
    if value and value != '' and value != ['localhost', '127.0.0.1']:
        config_status[setting] = f"✅ CONFIGURED"
    elif setting in ['DEBUG', 'ALLOWED_HOSTS']:
        config_status[setting] = f"✅ SET: {value}"
    else:
        config_status[setting] = "⚠️  NOT CONFIGURED (using default)"

for setting, status in config_status.items():
    print(f"  {setting:30} → {status}")

print()

# ========================================
# TEST 2: EXTERNAL TOOL AVAILABILITY
# ========================================
print("TEST 2: External Tool Availability")
print("-" * 100)

tools_status = {}

# Test ExifTool
try:
    exiftool_path = settings.EXIFTOOL_PATH
    if os.path.exists(exiftool_path):
        result = subprocess.run([exiftool_path, '-ver'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            version = result.stdout.strip()
            tools_status['ExifTool'] = f"✅ AVAILABLE (v{version})"
        else:
            tools_status['ExifTool'] = "❌ EXECUTABLE ERROR"
    else:
        tools_status['ExifTool'] = f"❌ NOT FOUND at {exiftool_path}"
except Exception as e:
    tools_status['ExifTool'] = f"❌ ERROR: {str(e)[:50]}"

# Test FFprobe
try:
    result = subprocess.run(['ffprobe', '-version'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        version_line = result.stdout.split('\n')[0]
        tools_status['FFprobe'] = f"✅ AVAILABLE ({version_line[:40]}...)"
    else:
        tools_status['FFprobe'] = "❌ EXECUTABLE ERROR"
except FileNotFoundError:
    tools_status['FFprobe'] = "❌ NOT FOUND (not in PATH)"
except Exception as e:
    tools_status['FFprobe'] = f"❌ ERROR: {str(e)[:50]}"

for tool, status in tools_status.items():
    print(f"  {tool:30} → {status}")

print()

# ========================================
# TEST 3: EXTERNAL API CONNECTIVITY
# ========================================
print("TEST 3: External API Connectivity (Non-intrusive checks)")
print("-" * 100)

api_status = {}

# Test Sightengine (just check if credentials are set)
if settings.SIGHTENGINE_API_USER and settings.SIGHTENGINE_API_SECRET:
    api_status['Sightengine'] = "✅ CREDENTIALS CONFIGURED"
else:
    api_status['Sightengine'] = "⚠️  CREDENTIALS NOT SET"

# Test Hive AI
if settings.HIVE_API_KEY:
    api_status['Hive AI'] = "✅ API KEY CONFIGURED"
else:
    api_status['Hive AI'] = "⚠️  API KEY NOT SET"

# Test VirusTotal
if settings.VIRUSTOTAL_API_KEY:
    api_status['VirusTotal'] = "✅ API KEY CONFIGURED"
else:
    api_status['VirusTotal'] = "⚠️  API KEY NOT SET"

for api, status in api_status.items():
    print(f"  {api:30} → {status}")

print()

# ========================================
# TEST 4: VERDICT ENGINE LOGIC TEST
# ========================================
print("TEST 4: Verdict Engine Logic (Option B - Balanced Trust)")
print("-" * 100)

verdict_tests = []

# Test Case 1: STRONG AI signals → AI_GENERATED
test_data_1 = AnalysisInput(
    neural_confidence=0.85,  # STRONG
    metadata_stripped=False,
    c2pa_present=False,
    reencoded=False,
    is_screenshot=False
)
verdict_result_1 = decide_verdict(test_data_1)
verdict_1 = verdict_result_1.verdict
expected_1 = "AI_GENERATED"
verdict_tests.append({
    'name': 'STRONG AI signals (0.85 confidence)',
    'expected': expected_1,
    'actual': verdict_1,
    'pass': verdict_1 == expected_1
})

# Test Case 2: WEAK AI signals (neural ≥50%) + NO camera proof → AI_GENERATED (Conservative)
# FIXED: is_screenshot alone is NOT an AI signal - need neural confidence ≥50%
test_data_2 = AnalysisInput(
    neural_confidence=0.60,  # WEAK signal (≥50%)
    metadata_stripped=True,
    c2pa_present=False,
    reencoded=False,
    is_screenshot=True  # Screenshots are NEUTRAL - neural confidence is the signal
)
verdict_result_2 = decide_verdict(test_data_2)
verdict_2 = verdict_result_2.verdict
expected_2 = "AI_GENERATED"  # WEAK signal (neural ≥50%) + no camera proof = AI_GENERATED
verdict_tests.append({
    'name': 'WEAK AI signals (neural 60%) + no camera proof',
    'expected': expected_2,
    'actual': verdict_2,
    'pass': verdict_2 == expected_2
})

# Test Case 3: NO AI signals + C2PA → AUTHENTIC
test_data_3 = AnalysisInput(
    neural_confidence=0.15,  # NONE
    metadata_stripped=False,
    c2pa_present=True,  # C2PA
    c2pa_authentic_verified=True,
    reencoded=False,
    is_screenshot=False
)
verdict_result_3 = decide_verdict(test_data_3)
verdict_3 = verdict_result_3.verdict
expected_3 = "AUTHENTIC"
verdict_tests.append({
    'name': 'NO AI signals + C2PA present',
    'expected': expected_3,
    'actual': verdict_3,
    'pass': verdict_3 == expected_3
})

# Test Case 4: NO AI signals, NO C2PA → AUTHENTIC (Trust absence)
test_data_4 = AnalysisInput(
    neural_confidence=0.20,  # NONE
    metadata_stripped=False,
    c2pa_present=False,
    reencoded=False,
    is_screenshot=False
)
verdict_result_4 = decide_verdict(test_data_4)
verdict_4 = verdict_result_4.verdict
expected_4 = "AUTHENTIC"  # Trust absence of AI signals
verdict_tests.append({
    'name': 'NO AI signals, NO C2PA (trust absence)',
    'expected': expected_4,
    'actual': verdict_4,
    'pass': verdict_4 == expected_4
})

# Test Case 5: Re-encoding alone should NOT trigger WEAK (fixed bug)
test_data_5 = AnalysisInput(
    neural_confidence=0.25,  # NONE
    metadata_stripped=False,
    c2pa_present=False,
    reencoded=True,  # Re-encoding alone should NOT trigger WEAK
    is_screenshot=False
)
verdict_result_5 = decide_verdict(test_data_5)
verdict_5 = verdict_result_5.verdict
expected_5 = "AUTHENTIC"  # NO AI signals → AUTHENTIC (trust absence)
verdict_tests.append({
    'name': 'Re-encoding alone (NO AI signals)',
    'expected': expected_5,
    'actual': verdict_5,
    'pass': verdict_5 == expected_5
})

# Test Case 6: WEAK AI signals + camera proof → AUTHENTIC (Deterministic override)
test_data_6 = AnalysisInput(
    neural_confidence=0.60,  # WEAK
    metadata_stripped=False,
    c2pa_present=False,
    reencoded=False,
    is_screenshot=False,
    real_camera_verified=True,  # Camera proof
    genuine_exif_pipeline=True,
    bayer_pattern_consistent=True
)
verdict_result_6 = decide_verdict(test_data_6)
verdict_6 = verdict_result_6.verdict
expected_6 = "AUTHENTIC"  # Camera proof overrides WEAK signals
verdict_tests.append({
    'name': 'WEAK AI signals + camera proof (override)',
    'expected': expected_6,
    'actual': verdict_6,
    'pass': verdict_6 == expected_6
})

for test in verdict_tests:
    status = "✅ PASS" if test['pass'] else "❌ FAIL"
    print(f"  {test['name']:50} → Expected: {test['expected']:20} | Actual: {test['actual']:20} | {status}")

print()

# ========================================
# TEST 5: DATABASE INTEGRITY
# ========================================
print("TEST 5: Database Integrity Check")
print("-" * 100)

try:
    total_scans = Scan.objects.count()
    active_scans = Scan.objects.filter(is_deleted=False).count()
    deleted_scans = Scan.objects.filter(is_deleted=True).count()
    
    print(f"  Total scans in database: {total_scans}")
    print(f"  Active scans (is_deleted=False): {active_scans}")
    print(f"  Soft-deleted scans (is_deleted=True): {deleted_scans}")
    
    if deleted_scans > 0:
        print(f"  ⚠️  {deleted_scans} soft-deleted scans found (run permanent_delete.py to clean)")
    else:
        print("  ✅ No soft-deleted scans (database clean)")
    
    # Check for invalid verdicts - BINARY SYSTEM ONLY (AI_GENERATED or AUTHENTIC)
    # PPO-2.0: No LIKELY_AI, UNCERTAIN, LIKELY_AUTHENTIC, or other intermediate states allowed
    invalid_verdicts = Scan.objects.exclude(
        verdict__in=['AI_GENERATED', 'AUTHENTIC']
    ).exclude(verdict='').count()  # Empty string allowed during transition
    
    if invalid_verdicts > 0:
        print(f"  ❌ {invalid_verdicts} scans with invalid verdicts found!")
        print(f"     ⚠️  CLEANUP REQUIRED: Run migration 0007_cleanup_old_verdicts.py")
    else:
        print("  ✅ All verdicts are valid (binary system: AI_GENERATED or AUTHENTIC only)")

except Exception as e:
    print(f"  ❌ DATABASE ERROR: {str(e)}")

print()

# ========================================
# TEST 6: USER AUTHENTICATION
# ========================================
print("TEST 6: User Authentication System")
print("-" * 100)

try:
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    print(f"  Total users: {total_users}")
    print(f"  Active users: {active_users}")
    print("  ✅ User system operational")
except Exception as e:
    print(f"  ❌ USER SYSTEM ERROR: {str(e)}")

print()

# ========================================
# SUMMARY
# ========================================
print("=" * 100)
print("📊 TEST SUMMARY")
print("=" * 100)

# Count passing tests
config_pass = sum(1 for s in config_status.values() if '✅' in s)
tools_pass = sum(1 for s in tools_status.values() if '✅' in s)
api_pass = sum(1 for s in api_status.values() if '✅' in s)
verdict_pass = sum(1 for t in verdict_tests if t['pass'])

print(f"Configuration:     {config_pass}/{len(config_status)} items properly configured")
print(f"External Tools:    {tools_pass}/{len(tools_status)} tools available")
print(f"API Keys:          {api_pass}/{len(api_status)} services configured")
print(f"Verdict Logic:     {verdict_pass}/{len(verdict_tests)} test cases passing")
print()

critical_issues = []

# Check critical issues
if 'ExifTool' in tools_status and '❌' in tools_status['ExifTool']:
    critical_issues.append("⚠️  ExifTool not available - metadata extraction will fail")

if not settings.SIGHTENGINE_API_USER or not settings.SIGHTENGINE_API_SECRET:
    critical_issues.append("⚠️  Sightengine credentials not configured - AI detection may be limited")

if verdict_pass < len(verdict_tests):
    critical_issues.append("❌ CRITICAL: Verdict logic has failing tests!")

if critical_issues:
    print("🔴 CRITICAL ISSUES FOUND:")
    for issue in critical_issues:
        print(f"   {issue}")
else:
    print("✅ NO CRITICAL ISSUES - System ready for testing")

print()
print("=" * 100)
print("📝 RECOMMENDATIONS")
print("=" * 100)

recommendations = []

if not settings.SIGHTENGINE_API_USER:
    recommendations.append("Configure Sightengine API credentials in .env file")

if not settings.HIVE_API_KEY:
    recommendations.append("Configure Hive AI API key for enhanced AI detection")

if not settings.VIRUSTOTAL_API_KEY:
    recommendations.append("Configure VirusTotal API key for OSINT features")

if 'ExifTool' in tools_status and '❌' in tools_status['ExifTool']:
    recommendations.append("Install ExifTool or verify EXIFTOOL_PATH in .env")

if recommendations:
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
else:
    print("✅ All recommended services are configured")

print()
print("=" * 100)
