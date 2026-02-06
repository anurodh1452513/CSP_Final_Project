"""
Test script to verify database persistence
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 60)
print("DATABASE PERSISTENCE TEST")
print("=" * 60)

# Check current scan count
initial_count = Scan.objects.count()
print(f"\n1. Initial scan count: {initial_count}")

# Check database configuration
from django.conf import settings
db_config = settings.DATABASES['default']
print(f"\n2. Database Configuration:")
print(f"   Engine: {db_config['ENGINE']}")
print(f"   Name: {db_config['NAME']}")
print(f"   Host: {db_config.get('HOST', 'N/A')}")

# Try to create a test scan
try:
    user, _ = User.objects.get_or_create(
        username='test_user',
        defaults={'email': 'test@test.com', 'role': 'USER'}
    )
    
    test_scan = Scan.objects.create(
        user=user,
        scan_title="Test Scan - Persistence Check",
        ai_score=50.0,
        status="AUTHENTIC",
        verdict="AUTHENTIC"
    )
    
    print(f"\n3. Test scan created: ID={test_scan.id}")
    
    # Verify it was saved
    saved_scan = Scan.objects.filter(id=test_scan.id).first()
    if saved_scan:
        print(f"   ✅ Scan successfully saved to database")
        print(f"   Title: {saved_scan.scan_title}")
    else:
        print(f"   ❌ Scan NOT found in database after creation!")
    
    # Check final count
    final_count = Scan.objects.count()
    print(f"\n4. Final scan count: {final_count}")
    print(f"   Difference: +{final_count - initial_count}")
    
    # Clean up test scan
    test_scan.delete()
    print(f"\n5. Test scan deleted")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
