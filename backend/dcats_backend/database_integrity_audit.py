"""
DATABASE INTEGRITY AUDIT & CLEANUP SCRIPT
Ensures no legacy verdicts or corrupted data exists in the database.
"""

import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from django.db.models import Q

print("=" * 80)
print("DATABASE INTEGRITY AUDIT & CLEANUP")
print("=" * 80)
print()

# VALID VERDICTS (Option B - Balanced)
VALID_VERDICTS = {'AI_GENERATED', 'AUTHENTIC'}

print("🔍 STEP 1: Checking for invalid verdicts in database...")
print("-" * 80)

# Check status field
invalid_status = Scan.objects.exclude(status__in=VALID_VERDICTS)
invalid_status_count = invalid_status.count()

if invalid_status_count > 0:
    print(f"⚠️  Found {invalid_status_count} scans with invalid STATUS:")
    for scan in invalid_status[:5]:  # Show first 5
        print(f"   - Scan {scan.pk}: status='{scan.status}'")
    if invalid_status_count > 5:
        print(f"   ... and {invalid_status_count - 5} more")
else:
    print("✅ All STATUS fields are valid (AI_GENERATED or AUTHENTIC)")

print()

# Check origin_verdict field
invalid_origin = Scan.objects.exclude(origin_verdict__in=VALID_VERDICTS)
invalid_origin_count = invalid_origin.count()

if invalid_origin_count > 0:
    print(f"⚠️  Found {invalid_origin_count} scans with invalid ORIGIN_VERDICT:")
    for scan in invalid_origin[:5]:
        print(f"   - Scan {scan.pk}: origin_verdict='{scan.origin_verdict}'")
    if invalid_origin_count > 5:
        print(f"   ... and {invalid_origin_count - 5} more")
else:
    print("✅ All ORIGIN_VERDICT fields are valid")

print()

# Check verdict field
invalid_verdict = Scan.objects.exclude(verdict__in=VALID_VERDICTS)
invalid_verdict_count = invalid_verdict.count()

if invalid_verdict_count > 0:
    print(f"⚠️  Found {invalid_verdict_count} scans with invalid VERDICT:")
    for scan in invalid_verdict[:5]:
        print(f"   - Scan {scan.pk}: verdict='{scan.verdict}'")
    if invalid_verdict_count > 5:
        print(f"   ... and {invalid_verdict_count - 5} more")
else:
    print("✅ All VERDICT fields are valid")

print()
print("=" * 80)

# CLEANUP SECTION
total_invalid = invalid_status_count + invalid_origin_count + invalid_verdict_count

if total_invalid > 0:
    print("🧹 STEP 2: CLEANUP REQUIRED")
    print("-" * 80)
    print(f"Found {total_invalid} invalid verdict entries that need cleanup.")
    print()
    
    response = input("Do you want to AUTO-FIX these records? (yes/no): ").strip().lower()
    
    if response == 'yes':
        print()
        print("🔧 Fixing invalid verdicts...")
        print("-" * 80)
        
        # Fix status field
        if invalid_status_count > 0:
            print(f"Fixing {invalid_status_count} STATUS fields...")
            # Convert all invalid to AI_GENERATED (conservative approach)
            Scan.objects.exclude(status__in=VALID_VERDICTS).update(status='AI_GENERATED')
            print(f"✅ Fixed {invalid_status_count} STATUS fields → AI_GENERATED")
        
        # Fix origin_verdict field
        if invalid_origin_count > 0:
            print(f"Fixing {invalid_origin_count} ORIGIN_VERDICT fields...")
            Scan.objects.exclude(origin_verdict__in=VALID_VERDICTS).update(origin_verdict='AI_GENERATED')
            print(f"✅ Fixed {invalid_origin_count} ORIGIN_VERDICT fields → AI_GENERATED")
        
        # Fix verdict field
        if invalid_verdict_count > 0:
            print(f"Fixing {invalid_verdict_count} VERDICT fields...")
            Scan.objects.exclude(verdict__in=VALID_VERDICTS).update(verdict='AI_GENERATED')
            print(f"✅ Fixed {invalid_verdict_count} VERDICT fields → AI_GENERATED")
        
        print()
        print("✅ ALL INVALID VERDICTS FIXED!")
    else:
        print("⚠️  Cleanup skipped. Database still contains invalid verdicts.")
        print("   These old records will NOT affect new scans (fresh analysis always performed).")
        print("   But they should be cleaned up for database integrity.")
else:
    print("✅ STEP 2: NO CLEANUP NEEDED")
    print("-" * 80)
    print("Database is clean - all verdicts are valid!")

print()
print("=" * 80)
print("🔍 STEP 3: Verifying database integrity...")
print("-" * 80)

# Re-check after cleanup
final_invalid_status = Scan.objects.exclude(status__in=VALID_VERDICTS).count()
final_invalid_origin = Scan.objects.exclude(origin_verdict__in=VALID_VERDICTS).count()
final_invalid_verdict = Scan.objects.exclude(verdict__in=VALID_VERDICTS).count()

total_remaining = final_invalid_status + final_invalid_origin + final_invalid_verdict

if total_remaining == 0:
    print("✅ VERIFICATION PASSED")
    print("   - All STATUS fields valid")
    print("   - All ORIGIN_VERDICT fields valid")
    print("   - All VERDICT fields valid")
    print()
    print("🎯 Database is clean and ready for Option B logic!")
else:
    print(f"❌ VERIFICATION FAILED: {total_remaining} invalid records remain")
    print("   Manual intervention required.")

print()
print("=" * 80)
print("📊 DATABASE STATISTICS")
print("-" * 80)

total_scans = Scan.objects.count()
ai_generated = Scan.objects.filter(status='AI_GENERATED').count()
authentic = Scan.objects.filter(status='AUTHENTIC').count()

print(f"Total Scans: {total_scans}")
print(f"AI_GENERATED: {ai_generated} ({ai_generated/total_scans*100 if total_scans > 0 else 0:.1f}%)")
print(f"AUTHENTIC: {authentic} ({authentic/total_scans*100 if total_scans > 0 else 0:.1f}%)")

print()
print("=" * 80)
print("🚀 AUDIT COMPLETE")
print("=" * 80)

if total_remaining == 0 and total_scans > 0:
    print("✅ Database integrity verified")
    print("✅ All verdicts conform to Option B (Balanced) logic")
    print("✅ No legacy 'forensic safe default' data detected")
    print("✅ System ready for production")
elif total_scans == 0:
    print("ℹ️  Database is empty (no scans found)")
    print("✅ Ready for fresh scans with Option B logic")
else:
    print("⚠️  Database cleanup incomplete")
    print("   Run this script again and select 'yes' to auto-fix")
