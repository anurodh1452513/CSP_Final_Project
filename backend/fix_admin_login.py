import os
import django
from django.contrib.auth import get_user_model

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

def fix_admin_user():
    User = get_user_model()
    
    # Admin credentials - change these if needed
    admin_username = 'anurodh'
    admin_email = 'anurodh@dcats.com'
    admin_password = 'narendra16#'
    
    try:
        # Try to get the admin user
        admin = User.objects.get(email=admin_email)
        print(f"Found existing admin user: {admin.email}")
        print(f"Current role: {admin.role}, is_staff: {admin.is_staff}, is_superuser: {admin.is_superuser}")
    except User.DoesNotExist:
        print(f"Admin user with email {admin_email} not found. Creating a new one...")
        admin = User.objects.create_user(
            username=admin_username,
            email=admin_email,
            password=admin_password
        )
    
    # Update admin permissions
    admin.role = 'ADMIN'
    admin.is_staff = True
    admin.is_superuser = True
    admin.two_factor_enabled = False  # Disable 2FA for now
    admin.set_password(admin_password)
    admin.save()
    
    print("\n✅ Admin user updated successfully!")
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}")
    print("\nYou can now log in with these credentials.")

if __name__ == "__main__":
    fix_admin_user()
