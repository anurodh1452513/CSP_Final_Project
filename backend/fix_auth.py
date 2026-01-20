
import os
from pathlib import Path
import sys
import django
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
DJANGO_PROJECT_DIR = BASE_DIR / "dcats_backend"
sys.path.insert(0, str(DJANGO_PROJECT_DIR))
load_dotenv(BASE_DIR.parent / '.env')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def fix_admin_auth():
    email = os.getenv("DCATS_ADMIN_EMAIL")
    username_target = os.getenv("DCATS_ADMIN_USERNAME")
    password_target = os.getenv("DCATS_ADMIN_PASSWORD")
    legacy_username = os.getenv("DCATS_ADMIN_LEGACY_USERNAME")

    if not all([email, username_target, password_target, legacy_username]):
        raise ValueError(
            "Missing required env vars: DCATS_ADMIN_EMAIL, DCATS_ADMIN_USERNAME, "
            "DCATS_ADMIN_PASSWORD, DCATS_ADMIN_LEGACY_USERNAME"
        )
    
    # Check if admin exists with the old username
    try:
        u = User.objects.get(username=legacy_username)
        print(f"Found user '{legacy_username}'. Updating username to '{username_target}'...")
        u.username = username_target
        u.email = email
        u.role = "ADMIN"
        u.is_staff = True
        u.is_superuser = True
        u.set_password(password_target) # Ensure password is known
        u.save()
        print("Successfully updated admin username and password.")
    except User.DoesNotExist:
        print(f"User '{legacy_username}' not found.")
        
        # Check if already updated
        if User.objects.filter(username=username_target).exists():
            print(f"User '{username_target}' already exists. Resetting password to configured value just in case.")
            u = User.objects.get(username=username_target)
            u.set_password(password_target)
            u.save()
        else:
            print(f"Creating new superuser '{username_target}'...")
            User.objects.create_superuser(
                username=username_target,
                email=email,
                password=password_target,
                first_name="Admin",
                role="ADMIN"
            )
            print("Created.")

if __name__ == "__main__":
    fix_admin_auth()
