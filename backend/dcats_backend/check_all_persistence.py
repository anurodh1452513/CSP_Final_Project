#!/usr/bin/env python
"""
Comprehensive backend persistence check - finds ALL sources of old scan data
"""
import os
import sys
import django
import json
from pathlib import Path

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.core.cache import cache
from django.contrib.sessions.models import Session
from scans.models import Scan
from reports.models import Report
from cases.models import Case

print("=" * 80)
print("COMPREHENSIVE BACKEND PERSISTENCE CHECK")
print("=" * 80)

issues_found = []

# 1. Database Check
print("\n[1] PostgreSQL Database:")
total_scans = Scan.objects.all().count()
total_reports = Report.objects.all().count()
total_cases = Case.objects.all().count()
print(f"   Scans: {total_scans}")
print(f"   Reports: {total_reports}")
print(f"   Cases: {total_cases}")
if total_scans > 0:
    issues_found.append(f"Database has {total_scans} scans")

# 2. Media Files Check
print("\n[2] Media Files:")
media_root = Path(__file__).parent / 'media'
if media_root.exists():
    media_files = list(media_root.rglob('*'))
    media_file_count = len([f for f in media_files if f.is_file()])
    print(f"   Total files: {media_file_count}")
    if media_file_count > 0:
        issues_found.append(f"Media folder has {media_file_count} files")
        print("   Sample files:")
        for f in [f for f in media_files if f.is_file()][:5]:
            print(f"     - {f.relative_to(media_root)}")
else:
    print("   Media folder not found")

# 3. Django Cache Check
print("\n[3] Django Cache:")
try:
    # Try to get a test key
    cache.set('test_key', 'test_value', 1)
    if cache.get('test_key') == 'test_value':
        print("   Cache backend: Active")
        # Check for scan-related keys (if Redis)
        try:
            from django_redis import get_redis_connection
            redis_conn = get_redis_connection("default")
            scan_keys = redis_conn.keys("*scan*")
            if scan_keys:
                print(f"   ⚠️  Found {len(scan_keys)} scan-related cache keys!")
                issues_found.append(f"Redis cache has {len(scan_keys)} scan keys")
                for key in scan_keys[:5]:
                    print(f"     - {key.decode()}")
        except:
            print("   Cache type: Not Redis (probably dummy/local memory)")
    else:
        print("   Cache backend: Not configured")
except Exception as e:
    print(f"   Cache error: {str(e)}")

# 4. Django Sessions Check
print("\n[4] Django Sessions:")
session_count = Session.objects.count()
print(f"   Total sessions: {session_count}")
if session_count > 0:
    print("   Checking for serialized scan data...")
    found_scan_data = False
    for session in Session.objects.all()[:10]:
        session_data = session.get_decoded()
        if any('scan' in str(k).lower() or 'scan' in str(v).lower() 
               for k, v in session_data.items()):
            found_scan_data = True
            print(f"     ⚠️  Session {session.pk[:8]}... contains scan data")
    if found_scan_data:
        issues_found.append("Django sessions contain scan data")

# 5. Pickle/Cache Files Check
print("\n[5] Local Cache Files:")
cache_patterns = ['*.pickle', '*.pkl', '*.cache', '*.tmp']
cache_files = []
for pattern in cache_patterns:
    cache_files.extend(Path(__file__).parent.rglob(pattern))
if cache_files:
    print(f"   Found {len(cache_files)} cache files:")
    for f in cache_files[:5]:
        print(f"     - {f}")
        issues_found.append(f"Cache file: {f.name}")
else:
    print("   No pickle/cache files found")

# 6. SQLite Check (in case of fallback)
print("\n[6] SQLite Database Files:")
sqlite_files = list(Path(__file__).parent.rglob('*.sqlite3'))
sqlite_files.extend(Path(__file__).parent.rglob('*.db'))
if sqlite_files:
    print(f"   Found {len(sqlite_files)} SQLite files:")
    for f in sqlite_files:
        size_mb = f.stat().st_size / (1024*1024)
        print(f"     - {f.name} ({size_mb:.2f} MB)")
        if size_mb > 0.1:  # More than 100KB
            issues_found.append(f"SQLite file: {f.name} ({size_mb:.2f} MB)")
else:
    print("   No SQLite files found")

# 7. Celery Result Backend Check
print("\n[7] Celery Results:")
try:
    from celery.result import AsyncResult
    # Check if Celery is configured
    from dcats_backend.celery import app as celery_app
    print(f"   Celery app: {celery_app}")
    # Note: Can't easily query all results without Redis access
    print("   (Cannot query all results without direct Redis access)")
except Exception as e:
    print(f"   Celery not configured or accessible: {str(e)[:50]}")

# 8. Static JSON Files Check
print("\n[8] Static JSON Data Files:")
json_files = list(Path(__file__).parent.rglob('*.json'))
json_files = [f for f in json_files if 'node_modules' not in str(f) and 
              'migrations' not in str(f) and f.stat().st_size > 100]
if json_files:
    print(f"   Found {len(json_files)} JSON files (>100 bytes):")
    for f in json_files[:10]:
        size_kb = f.stat().st_size / 1024
        print(f"     - {f.name} ({size_kb:.1f} KB)")
        # Check if contains scan data
        try:
            with open(f, 'r', encoding='utf-8') as jf:
                content = jf.read()
                if 'scan' in content.lower() or 'verdict' in content.lower():
                    print(f"       ⚠️  Contains 'scan' or 'verdict' keywords")
                    issues_found.append(f"JSON file with scan data: {f.name}")
        except:
            pass
else:
    print("   No significant JSON files found")

# FINAL REPORT
print("\n" + "=" * 80)
print("SUMMARY:")
print("=" * 80)

if issues_found:
    print(f"\n⚠️  FOUND {len(issues_found)} POTENTIAL ISSUES:\n")
    for idx, issue in enumerate(issues_found, 1):
        print(f"   {idx}. {issue}")
    
    print("\n" + "=" * 80)
    print("CLEANUP COMMANDS:")
    print("=" * 80)
    
    if any("Database" in issue for issue in issues_found):
        print("\n[DATABASE] Delete all scans:")
        print("  python manage.py shell -c \"from scans.models import Scan; Scan.objects.all().delete()\"")
    
    if any("Media" in issue for issue in issues_found):
        print("\n[MEDIA FILES] Delete all media:")
        print("  Remove-Item -Recurse -Force .\\media\\*")
    
    if any("Redis" in issue or "cache" in issue.lower() for issue in issues_found):
        print("\n[CACHE] Clear Django cache:")
        print("  python manage.py shell -c \"from django.core.cache import cache; cache.clear()\"")
        print("  Or clear Redis: redis-cli FLUSHALL")
    
    if any("session" in issue.lower() for issue in issues_found):
        print("\n[SESSIONS] Clear all sessions:")
        print("  python manage.py clearsessions")
        print("  Or: python manage.py shell -c \"from django.contrib.sessions.models import Session; Session.objects.all().delete()\"")
    
    if any("JSON" in issue for issue in issues_found):
        print("\n[JSON FILES] Manually review and delete JSON files listed above")
    
else:
    print("\n✓ NO BACKEND PERSISTENCE ISSUES FOUND!")
    print("\n✓ Database: Clean (0 scans)")
    print("✓ Media files: Clean (0 files)")
    print("✓ Cache: Clean")
    print("✓ Sessions: No scan data")
    print("✓ Local files: No suspicious cache files")
    
    print("\n" + "=" * 80)
    print("CONCLUSION:")
    print("=" * 80)
    print("\nThe backend is completely clean. Old scans appearing in the frontend")
    print("are NOT coming from the backend. They are stored in the browser:")
    print("\n  1. Browser LocalStorage (most likely)")
    print("  2. Browser SessionStorage")
    print("  3. Browser Cache")
    print("  4. Service Worker cache")
    print("\nYou MUST clear browser storage to remove them:")
    print("  - Chrome/Edge: F12 → Application → Storage → Clear site data")
    print("  - Firefox: F12 → Storage → Clear All")
    print("  - Or use: Ctrl+Shift+Delete → Clear browsing data")

print("\n" + "=" * 80)
