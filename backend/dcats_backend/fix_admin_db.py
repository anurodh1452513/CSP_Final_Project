import os
import sys
import django

# Add the project directory to the Python path
project_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_path)

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

def fix_admin_user():
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Admin credentials
    admin_username = 'anurodh'
    admin_email = 'anurodh@dcats.com'
    admin_password = 'narendra16#'  # Change this to a secure password
    
    try:
        # Try to get the admin user by username or email
        admin = User.objects.filter(username=admin_username).first() or \
                User.objects.filter(email=admin_email).first()
        
        if admin:
            print(f"Found existing admin user: {admin.email}")
            print(f"Current role: {getattr(admin, 'role', 'N/A')}, is_staff: {admin.is_staff}, is_superuser: {admin.is_superuser}")
        else:
            print("Creating new admin user...")
            admin = User(username=admin_username, email=admin_email)
        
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
        print("\nYou can now log in with these credentials at /admin/")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nPlease make sure:")
        print("1. You have run migrations: python manage.py migrate")
        print("2. The database is properly configured in settings.py")
        print("3. You have the correct database permissions")

if __name__ == "__main__":
    fix_admin_user()
