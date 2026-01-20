
import os
import sys
import django
import json

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings_new')
django.setup()

from rest_framework.test import APIRequestFactory, force_authenticate
from osint.views import OSINTLookupView
from users.models import User

def test_lookup(tool, query):
    print(f"\n--- Testing {tool.upper()} for: {query} ---")
    factory = APIRequestFactory()
    view = OSINTLookupView.as_view()
    
    # Create or get test user
    try:
        user = User.objects.get(email='test_osint@example.com')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username=f'testuser_{os.urandom(4).hex()}',
            email='test_osint@example.com',
            password='testpassword123',
            role='ADMIN'
        )
    
    request = factory.post('/api/v1/osint/lookup/', {'tool': tool, 'query': query}, format='json')
    force_authenticate(request, user=user)
    
    response = view(request)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.data, indent=2))

if __name__ == "__main__":
    # Test WHOIS
    test_lookup('whois', 'google.com')
    
    # Test DNS
    test_lookup('dns', 'google.com')
    
    # Test IP
    test_lookup('ip', '8.8.8.8')
    
    # Test with non-existent domain for WHOIS fallback
    test_lookup('whois', 'thisdomaindefinitelydoesnotexist12345.com')
