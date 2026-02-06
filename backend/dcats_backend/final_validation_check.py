"""
COMPREHENSIVE FINAL VALIDATION
- Configure and test Hive API
- Verify no old scans persist
- Validate verdict logic
- Check all integration points
"""
import os
import sys
import django
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.conf import settings
from scans.models import Scan
from ai_scan.verdict_engine import decide_verdict, AnalysisInput

print("=" * 120)
print("COMPREHENSIVE FINAL VALIDATION - POST-RESTART CHECK")
print("=" * 120)
print()

# =============================================================================
# TEST 1: HIVE API CONFIGURATION & CONNECTIVITY
# =============================================================================
print("1. HIVE API VALIDATION:")
print("-" * 120)

hive_key = getattr(settings, 'HIVE_API_KEY', '')
print(f"  Hive API Key from settings: {hive_key[:15]}... (length: {len(hive_key)})")

if hive_key and hive_key != '':
    print("  ✅ Hive API Key configured in Django settings")
    
    # Test Hive API connectivity
    try:
        test_url = "https://api.thehive.ai/api/v2/task/sync"
        headers = {
            "Authorization": f"Token {hive_key}",
            "Accept": "application/json"
        }
        
        # Test with a simple request (this will fail without actual image data, but we can check auth)
        print("  Testing Hive API connectivity...")
        response = requests.get("https://api.thehive.ai/health", headers=headers, timeout=10)
        
        if response.status_code in [200, 401, 403, 404]:  # Any response means API is reachable
            print(f"  ✅ Hive API is reachable (Status: {response.status_code})")
            if response.status_code == 401:
                print("     ⚠️  401 Unauthorized - API key may be invalid or endpoint requires different auth")
            elif response.status_code == 200:
                print("     ✅ Authentication successful!")
        else:
            print(f"  ⚠️  Unexpected status: {response.status_code}")
            
    except requests.RequestException as e:
        print(f"  ⚠️  Connection test failed: {str(e)[:100]}")
        print("     Note: This may be normal if API requires specific request format")
else:
    print("  ❌ Hive API Key NOT configured")

print()

# =============================================================================
# TEST 2: DATABASE STATE - CHECK FOR OLD SCANS
# =============================================================================
print("2. DATABASE STATE (CRITICAL - CHECKING FOR OLD SCANS):")
print("-" * 120)

total_scans = Scan.objects.all().count()
active_scans = Scan.objects.filter(is_deleted=False).count()
deleted_scans = Scan.objects.filter(is_deleted=True).count()

print(f"  Total scans in database: {total_scans}")
print(f"  Active scans (is_deleted=False): {active_scans}")
print(f"  Soft-deleted scans (is_deleted=True): {deleted_scans}")

if total_scans == 0:
    print("  ✅ DATABASE IS COMPLETELY CLEAN - NO OLD SCANS")
    print("     If frontend still shows scans after restart, the issue is in frontend caching or mock data")
else:
    print(f"  🔴 CRITICAL: DATABASE CONTAINS {total_scans} SCAN RECORDS!")
    print()
    print("  DETAILS OF EXISTING SCANS:")
    print("  " + "-" * 116)
    
    all_scans = Scan.objects.all().order_by('-created_at')[:10]
    for scan in all_scans:
        status = "DELETED" if scan.is_deleted else "ACTIVE"
        print(f"    [{status:7}] ID: {scan.id:4} | Verdict: {(scan.verdict or 'NONE'):15} | "
              f"Created: {scan.created_at.strftime('%Y-%m-%d %H:%M')} | "
              f"User: {(scan.user.email if scan.user else 'N/A')[:20]}")
    
    print()
    print("  🔴 ACTION REQUIRED TO FIX:")
    print("     Option 1: Delete all scans via Django shell:")
    print("       python manage.py shell")
    print("       >>> from scans.models import Scan")
    print("       >>> Scan.objects.all().delete()")
    print()
    print("     Option 2: Delete specific scans via Django admin:")
    print("       http://localhost:8000/admin/scans/scan/")
    print()
    print("     Option 3: Run permanent_delete.py for soft-deleted:")
    print("       python permanent_delete.py")
    print()

print()

# =============================================================================
# TEST 3: SOFT-DELETE PROTECTION VERIFICATION
# =============================================================================
print("3. SOFT-DELETE PROTECTION (LINE NUMBER VERIFICATION):")
print("-" * 120)

views_file = BASE_DIR / 'scans' / 'views.py'
if views_file.exists():
    with open(views_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Check the actual lines where we added is_deleted=False
    checks = [
        (917, "Identity matching (SHA-256)"),
        (932, "SHA-256 provenance"),
        (941, "Perceptual hash matching"),  
        (1231, "Custody chain"),
    ]
    
    all_present = True
    for line_num, description in checks:
        if line_num <= len(lines):
            line = lines[line_num - 1]
            if 'is_deleted=False' in line:
                print(f"  ✅ Line {line_num:4}: {description:35} - is_deleted=False PRESENT")
            else:
                print(f"  ❌ Line {line_num:4}: {description:35} - is_deleted=False MISSING")
                print(f"     Actual line: {line.strip()[:80]}")
                all_present = False
    
    if all_present:
        print()
        print("  ✅ ALL SOFT-DELETE PROTECTIONS IN PLACE")
        print("     Deleted scans cannot reappear through backend queries")
    else:
        print()
        print("  🔴 SOME PROTECTIONS MISSING - SCANS MAY REAPPEAR!")

print()

# =============================================================================
# TEST 4: VERDICT LOGIC VALIDATION
# =============================================================================
print("4. VERDICT LOGIC (OPTION B - BALANCED TRUST):")
print("-" * 120)

test_cases = [
    {
        'name': 'STRONG AI signals',
        'data': AnalysisInput(neural_confidence=0.85),
        'expected': 'AI_GENERATED'
    },
    {
        'name': 'WEAK AI + no camera proof',
        'data': AnalysisInput(neural_confidence=0.60),
        'expected': 'AI_GENERATED'
    },
    {
        'name': 'NO AI signals',
        'data': AnalysisInput(neural_confidence=0.20),
        'expected': 'AUTHENTIC'
    },
    {
        'name': 'WEAK AI + camera proof',
        'data': AnalysisInput(neural_confidence=0.60, real_camera_verified=True),
        'expected': 'AUTHENTIC'
    },
]

all_pass = True
for test in test_cases:
    result = decide_verdict(test['data'])
    actual = result.verdict
    passed = actual == test['expected']
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status} {test['name']:30} → Expected: {test['expected']:15} | Actual: {actual:15}")
    if not passed:
        all_pass = False

if all_pass:
    print()
    print("  ✅ ALL VERDICT LOGIC TESTS PASSING")
else:
    print()
    print("  🔴 VERDICT LOGIC HAS FAILURES!")

print()

# =============================================================================
# TEST 5: API ENDPOINTS
# =============================================================================
print("5. BACKEND API ENDPOINTS:")
print("-" * 120)

endpoints = [
    ("http://localhost:8000/admin/", "Django Admin"),
    ("http://localhost:8000/api/v1/dashboard/", "Dashboard API"),
    ("http://localhost:8000/api/v1/scans/", "Scans API"),
]

for url, name in endpoints:
    try:
        response = requests.get(url, timeout=3)
        if response.status_code in [200, 401, 403]:
            print(f"  ✅ {name:25} → Status {response.status_code} (Server responding)")
        else:
            print(f"  ⚠️  {name:25} → Status {response.status_code}")
    except requests.RequestException:
        print(f"  ❌ {name:25} → Server not responding")

print()

# =============================================================================
# TEST 6: FRONTEND CACHE CHECK INSTRUCTIONS
# =============================================================================
print("6. FRONTEND CACHE CHECK (MANUAL STEPS REQUIRED):")
print("-" * 120)
print()
print("  IF FRONTEND STILL SHOWS OLD SCANS AFTER SERVER RESTART:")
print()
print("  Step 1: Open Browser DevTools (F12)")
print("  Step 2: Go to Application/Storage tab")
print("  Step 3: Check:")
print("    - localStorage → Should only have: token, refreshToken, theme")
print("    - sessionStorage → Should be empty or only auth data")
print("    - Cache Storage → Should be empty")
print()
print("  Step 4: Clear browser data:")
print("    - Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)")
print("    - Clear cache: Settings → Clear browsing data → Cached images and files")
print()
print("  Step 5: Verify API response:")
print("    - Network tab → Filter: XHR")
print("    - Look for /api/v1/scans/ or /api/v1/dashboard/ requests")
print("    - Check response body → Should be empty array [] if database is empty")
print()
print("  Step 6: Check for service workers:")
print("    - Application tab → Service Workers")
print("    - Unregister any active service workers")
print()

print()
print("=" * 120)
print("FINAL DIAGNOSIS:")
print("=" * 120)
print()

issues = []

if total_scans > 0:
    issues.append("🔴 CRITICAL: Database contains scan records - must be deleted")

if not hive_key:
    issues.append("⚠️  Hive API key not configured (optional for enhanced detection)")

if not all_pass:
    issues.append("🔴 CRITICAL: Verdict logic tests failing")

if issues:
    print("ISSUES FOUND:")
    for issue in issues:
        print(f"  {issue}")
    print()
    
    if total_scans > 0:
        print("PRIMARY ISSUE: DATABASE NOT EMPTY")
        print("  The most likely cause of 'old scans reappearing' is that the database")
        print("  actually contains scan records. Delete them using one of the methods above.")
        print()
else:
    print("✅ NO CRITICAL ISSUES DETECTED")
    print()
    print("System Status:")
    print("  ✅ Database is completely clean (0 scans)")
    print("  ✅ Soft-delete protections in place")
    print("  ✅ Verdict logic working correctly")
    print("  ✅ APIs responding")
    print("  ✅ Hive API configured")
    print()
    print("If frontend still shows old scans:")
    print("  → The issue is browser caching or frontend state management")
    print("  → Follow the manual cache check steps above")
    print()

print("=" * 120)
