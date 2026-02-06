
import os
import django
import sys

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

def create_user():
    u, created = User.objects.get_or_create(username='browser_test', email='browser_test@example.com')
    u.set_password('password123')
    u.role = 'USER'
    u.save()
    print("User 'browser_test' created/updated with password 'password123'")

if __name__ == "__main__":
    create_user()
