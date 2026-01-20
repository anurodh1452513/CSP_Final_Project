"""
DCATS Production Integrity Check
Verifies ACTUAL system components without simulation/mocks.
"""
import os
import django
import sys
import subprocess
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings_new')
django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from scans.models import Scan, SystemLog

print("=" * 80)
print("PRODUCTION SYSTEM INTEGRITY CHECK")
print("=" * 80)
print()

# 1. EXIFTOOL BINARY CHECK (REAL EXECUTION)
print("1. EXTERNAL TOOLS")
print("-" * 30)
exif_path = getattr(settings, 'EXIFTOOL_PATH', None)
if exif_path:
    path_obj = Path(exif_path)
    if path_obj.exists():
        try:
            # ACTUALLY RUN THE BINARY
            result = subprocess.run([str(path_obj), '-ver'], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"[OK] ExifTool Binary: Version {result.stdout.strip()}")
            else:
                print(f"[FAIL] ExifTool Execution Failed: {result.stderr.strip()}")
        except Exception as e:
            print(f"[FAIL] ExifTool Run Error: {e}")
    else:
        print(f"[FAIL] ExifTool Path Invalid: {exif_path}")
else:
    print("[FAIL] EXIFTOOL_PATH not set in settings")
print()

# 2. DATABASE CONNECTIVITY (REAL QUERY)
print("2. DATABASE INTEGRITY")
print("-" * 30)
try:
    User = get_user_model()
    user_count = User.objects.count()
    print(f"[OK] Database Connected")
    print(f"     - Users: {user_count}")
    print(f"     - Scans: {Scan.objects.count()}")
    print(f"     - Logs:  {SystemLog.objects.count()}")
    
    # Check Admin
    if User.objects.filter(is_superuser=True).exists():
        print(f"[OK] Superuser Account Present")
    else:
        print(f"[WARN] No Superuser Found")
except Exception as e:
    print(f"[FAIL] Database Error: {e}")
print()

# 3. FILE SYSTEM (REAL ACCESS)
print("3. FILE SYSTEM")
print("-" * 30)
media_root = getattr(settings, 'MEDIA_ROOT', None)
if media_root:
    media_path = Path(media_root)
    if not media_path.exists():
        try:
            media_path.mkdir(parents=True, exist_ok=True)
            print(f"[OK] Created MEDIA_ROOT: {media_root}")
        except Exception as e:
            print(f"[FAIL] Cannot create MEDIA_ROOT: {e}")
    
    if os.access(media_path, os.W_OK):
        print(f"[OK] Storage Writable: {media_root}")
    else:
        print(f"[FAIL] Storage Read-Only: {media_root}")
else:
    print("[FAIL] MEDIA_ROOT not set")
print()

# 4. CONFIGURATION LOAD
print("4. SERVICE CONFIGURATION")
print("-" * 30)
try:
    from osint.services import AIDetectionService, SocialFootprintService
    
    # Verify Class Loading
    ai_service = AIDetectionService()
    print(f"[OK] AI Service Loaded (Logic Ready)")
    
    footprint_service = SocialFootprintService()
    print(f"[OK] Tracing Service Loaded (Logic Ready)")
    
    # Verify API Keys (Presence check only, no mock requests)
    vt_key = getattr(settings, 'VIRUSTOTAL_API_KEY', '')
    if vt_key:
        print(f"[OK] VirusTotal Configuration found")
    else:
        print(f"[NOTE] VirusTotal API Key not configured (Optional)")
        
except Exception as e:
    print(f"[FAIL] Service Config Error: {e}")

print()
print("=" * 80)
print("INTEGRITY CHECK COMPLETE")
print("=" * 80)
