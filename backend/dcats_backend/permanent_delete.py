"""
PERMANENT DELETE SCRIPT
Converts soft-deletes to hard-deletes and removes all is_deleted=True records.
This ensures deleted scans never reappear.
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from django.utils import timezone

print("=" * 80)
print("PERMANENT DELETE SCRIPT - HARD DELETE SOFT-DELETED RECORDS")
print("=" * 80)
print()

# Check for soft-deleted records
soft_deleted = Scan.objects.filter(is_deleted=True)
count = soft_deleted.count()

if count == 0:
    print("✅ No soft-deleted records found.")
    print("   Database is clean.")
else:
    print(f"⚠️  Found {count} soft-deleted records in database:")
    print()
    
    for scan in soft_deleted[:10]:  # Show first 10
        print(f"   - Scan {scan.pk}: {scan.scan_title or 'Untitled'}")
        print(f"     Deleted: {scan.deleted_at}")
        print(f"     Status: {scan.status}")
        print()
    
    if count > 10:
        print(f"   ... and {count - 10} more")
    
    print()
    print("=" * 80)
    print("⚠️  WARNING: This will PERMANENTLY delete these records!")
    print("They will NOT be recoverable after this operation.")
    print("=" * 80)
    print()
    
    response = input("Proceed with PERMANENT deletion? (type 'DELETE' to confirm): ").strip()
    
    if response == 'DELETE':
        print()
        print("🗑️  Permanently deleting soft-deleted records...")
        
        # HARD DELETE
        deleted_count = soft_deleted.delete()[0]
        
        print(f"✅ Successfully deleted {deleted_count} records from database")
        print("   These records are now permanently removed")
        print("   They will NEVER reappear in frontend")
    else:
        print("❌ Deletion cancelled. Soft-deleted records remain in database.")
        print("   These records are hidden from normal queries but still exist.")

print()
print("=" * 80)
print("📊 CURRENT DATABASE STATUS")
print("=" * 80)

total_scans = Scan.objects.count()
active_scans = Scan.objects.filter(is_deleted=False).count()
deleted_scans = Scan.objects.filter(is_deleted=True).count()

print(f"Total scans in database: {total_scans}")
print(f"Active scans (is_deleted=False): {active_scans}")
print(f"Soft-deleted scans (is_deleted=True): {deleted_scans}")

print()

if deleted_scans == 0:
    print("✅ DATABASE CLEAN")
    print("   No soft-deleted records remain")
    print("   All queries will return only active scans")
else:
    print("⚠️  SOFT-DELETED RECORDS STILL EXIST")
    print("   These are hidden from normal queries")
    print("   Run this script again to permanently delete them")

print("=" * 80)
