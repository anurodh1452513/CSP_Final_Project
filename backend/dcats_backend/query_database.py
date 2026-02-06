#!/usr/bin/env python
"""
Direct database query script - checks actual PostgreSQL database for scan records
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 70)
print("DATABASE QUERY REPORT - PostgreSQL Direct Check")
print("=" * 70)

# Check users
user_count = User.objects.count()
print(f"\n✓ Total Users: {user_count}")

# Check scans
total_scans = Scan.objects.all().count()
active_scans = Scan.objects.filter(is_deleted=False).count()
deleted_scans = Scan.objects.filter(is_deleted=True).count()

print(f"\n✓ Total Scans (ALL): {total_scans}")
print(f"✓ Active Scans (is_deleted=False): {active_scans}")
print(f"✓ Deleted Scans (is_deleted=True): {deleted_scans}")

if total_scans > 0:
    print(f"\n⚠️  WARNING: Found {total_scans} scan records in PostgreSQL database!")
    print("\nLast 10 scans:")
    for scan in Scan.objects.all().order_by('-created_at')[:10]:
        print(f"  ID {scan.id}: {scan.verdict}, "
              f"Created: {scan.created_at.strftime('%Y-%m-%d %H:%M')}, "
              f"Deleted: {scan.is_deleted}, "
              f"User: {scan.user.email if scan.user else 'None'}")
    
    print(f"\n{'=' * 70}")
    print("PERMANENT DELETION OPTIONS:")
    print("=" * 70)
    print("\n1. SOFT DELETE (set is_deleted=True, keeps records):")
    print("   python manage.py shell -c \"from scans.models import Scan; Scan.objects.all().update(is_deleted=True)\"")
    
    print("\n2. HARD DELETE (permanently remove from database):")
    print("   python manage.py shell -c \"from scans.models import Scan; Scan.objects.all().delete()\"")
    
    print("\n3. NUCLEAR OPTION (reset ALL tables, including users):")
    print("   python manage.py flush --noinput")
    
else:
    print(f"\n✓ Database is CLEAN - no scan records found!")
    print("✓ Old scans appearing in frontend are NOT from backend database")
    print("✓ Check: Browser cache, Local Storage, Session Storage, Service Workers")

print(f"\n{'=' * 70}")
