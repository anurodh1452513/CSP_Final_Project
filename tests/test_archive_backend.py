import os
import sys
import django
from django.conf import settings

# Add backend to path
backend_path = os.path.join(os.getcwd(), 'backend', 'dcats_backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from scans.models import Scan
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

def test_archive():
    print("🚀 Starting Archive Backend Test...")
    
    # Get or create a test user
    user, created = User.objects.get_or_create(username="test_archiver", email="test@example.com")
    if created:
        user.set_password("password123")
        user.save()
    
    # Create a dummy scan
    scan = Scan.objects.create(
        user=user,
        scan_title="Test Archive Scan",
        file_type="image/jpeg",
        status="AUTHENTIC",
        verdict="AUTHENTIC",
        origin_verdict="AUTHENTIC"
    )
    print(f"✅ Created scan ID: {scan.id}")
    
    # 1. Verify it's not archived initially
    assert not scan.is_archived
    print("✅ Verified scan is NOT archived initially.")
    
    # 2. Archive it
    scan.is_archived = True
    scan.archived_at = timezone.now()
    scan.save()
    print("✅ Marked scan as archived.")
    
    # 3. Reload and verify
    scan.refresh_from_db()
    assert scan.is_archived
    assert scan.archived_at is not None
    print("✅ Verified scan is archived in database.")
    
    # 4. Check querysets (simulating ScanViewSet.get_queryset)
    active_scans = Scan.objects.filter(is_archived=False)
    assert scan not in active_scans
    print("✅ Verified archived scan is EXCLUDED from active scans list.")
    
    all_scans = Scan.objects.all()
    assert scan in all_scans
    print("✅ Verified archived scan is INCLUDED in all scans list.")
    
    # Cleanup
    scan.delete()
    print("✅ Deleted test scan.")
    print("\n🎉 Backend Archive Test Passed!")

if __name__ == "__main__":
    try:
        test_archive()
    except Exception as e:
        print(f"❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
