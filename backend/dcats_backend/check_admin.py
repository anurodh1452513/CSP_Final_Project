"""
Quick test script to check if admin user exists and create one if needed
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from users.models import User

print("=" * 60)
print("CHECKING ADMIN USER STATUS")
print("=" * 60)

# Check for admin users
admin_users = User.objects.filter(is_staff=True)
print(f"\nTotal admin users: {admin_users.count()}")

if admin_users.exists():
    for admin in admin_users:
        print(f"\n✅ Admin found:")
        print(f"   Email: {admin.email}")
        print(f"   Username: {admin.username}")
        print(f"   Is superuser: {admin.is_superuser}")
        print(f"   Role: {getattr(admin, 'role', 'N/A')}")
else:
    print("\n❌ No admin users found in database")
    print("\nTo create an admin user, run:")
    print("   python manage.py createsuperuser")

# Check total users
total_users = User.objects.count()
print(f"\nTotal users in database: {total_users}")

print("\n" + "=" * 60)
