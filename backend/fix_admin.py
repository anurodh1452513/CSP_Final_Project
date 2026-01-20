import os
import sys
import django
from pathlib import Path

# Add the project directory to the Python path
project_path = str(Path(__file__).resolve().parent / 'dcats_backend')
sys.path.append(project_path)

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command

def main():
    User = get_user_model()
    
    # Get admin credentials from environment or use defaults
    admin_email = os.getenv('ADMIN_EMAIL', 'admin@dcats.com')
    admin_username = os.getenv('ADMIN_USERNAME', 'admin')
    admin_password = os.getenv('ADMIN_PASSWORD', 'admin')
    
    # Create or update admin user
    admin, created = User.objects.update_or_create(
        email=admin_email,
        defaults={
            'username': admin_username,
            'is_staff': True,
            'is_superuser': True,
            'is_active': True,
            'role': 'ADMIN',
            'two_factor_enabled': False  # Disable 2FA for now to test login
        }
    )
    
    # Set password
    admin.set_password(admin_password)
    admin.save()
    
    # Run migrations
    print("Running migrations...")
    call_command('migrate', '--noinput')
    
    # Create default admin if doesn't exist
    print("Creating admin user...")
    call_command('createsuperuser', '--noinput', '--username', admin_username, '--email', admin_email)
    
    # Update the admin user with correct role
    admin = User.objects.get(email=admin_email)
    admin.role = 'ADMIN'
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    
    print(f"\n✅ Admin user created/updated successfully!")
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}")
    print("\nYou can now log in with these credentials.")

if __name__ == "__main__":
    main()
