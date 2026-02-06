#!/usr/bin/env python
"""
NUCLEAR OPTION: Complete backend cleanup - deletes ALL data from all sources
WARNING: This will DELETE everything including user accounts!
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from reports.models import Report
from cases.models import Case
from django.contrib.sessions.models import Session
from django.contrib.auth import get_user_model
from django.core.cache import cache
import shutil
from pathlib import Path

print("=" * 80)
print("⚠️  NUCLEAR CLEANUP - PERMANENT DATA DELETION")
print("=" * 80)
print("\nThis will DELETE ALL:")
print("  - Scans (hard delete from database)")
print("  - Reports (hard delete from database)")
print("  - Cases (hard delete from database)")
print("  - Media files (permanent file deletion)")
print("  - Django cache (clear all)")
print("  - Sessions (delete all)")
print("\nUSER ACCOUNTS WILL BE PRESERVED")
print("=" * 80)

response = input("\nType 'DELETE_EVERYTHING' to proceed: ")
if response != 'DELETE_EVERYTHING':
    print("\n❌ Aborted. No changes made.")
    sys.exit(0)

print("\n🔥 Starting deletion process...\n")

# 1. Delete all scans (hard delete)
scan_count = Scan.objects.all().count()
if scan_count > 0:
    Scan.objects.all().delete()
    print(f"✓ Deleted {scan_count} scans from database")
else:
    print("✓ No scans to delete")

# 2. Delete all reports
report_count = Report.objects.all().count()
if report_count > 0:
    Report.objects.all().delete()
    print(f"✓ Deleted {report_count} reports from database")
else:
    print("✓ No reports to delete")

# 3. Delete all cases
case_count = Case.objects.all().count()
if case_count > 0:
    Case.objects.all().delete()
    print(f"✓ Deleted {case_count} cases from database")
else:
    print("✓ No cases to delete")

# 4. Delete all media files
media_root = Path(__file__).parent / 'media'
if media_root.exists():
    deleted_files = 0
    for item in media_root.rglob('*'):
        if item.is_file():
            item.unlink()
            deleted_files += 1
    print(f"✓ Deleted {deleted_files} media files")
else:
    print("✓ No media folder found")

# 5. Clear Django cache
cache.clear()
print("✓ Cleared Django cache")

# 6. Delete all sessions
session_count = Session.objects.count()
if session_count > 0:
    Session.objects.all().delete()
    print(f"✓ Deleted {session_count} sessions")
else:
    print("✓ No sessions to delete")

# 7. Verify cleanup
User = get_user_model()
print(f"\n{'=' * 80}")
print("VERIFICATION:")
print("=" * 80)
print(f"✓ Scans remaining: {Scan.objects.all().count()}")
print(f"✓ Reports remaining: {Report.objects.all().count()}")
print(f"✓ Cases remaining: {Case.objects.all().count()}")
print(f"✓ Sessions remaining: {Session.objects.count()}")
print(f"✓ Users preserved: {User.objects.count()}")

print(f"\n{'=' * 80}")
print("✅ BACKEND COMPLETELY CLEANED!")
print("=" * 80)
print("\nNext steps:")
print("1. Restart Django server: python manage.py runserver")
print("2. Clear browser data:")
print("   - Chrome/Edge: F12 → Application → Storage → Clear site data")
print("   - Or: Ctrl+Shift+Delete → Clear all browsing data")
print("3. Refresh frontend (Ctrl+F5)")
print("\n✓ Backend is now in pristine state with 0 scans, 0 reports, 0 cases")
print("=" * 80)
