import os
import django
import sys
import json
from django.test import RequestFactory
from django.contrib.auth import get_user_model

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), 'dcats_backend'))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dcats_backend.settings_new")
django.setup()

from logs.models import AuditLog, SecurityEvent
from logs.utils import log_user_login, log_failed_login, get_client_ip

User = get_user_model()

def verify_login_tracking():
    print("Verifying Login Tracking System...")
    
    # Create a test user if not exists
    email = "test_tracker@dcats.com"
    password = "SafePassword123!"
    user, created = User.objects.get_or_create(username=email, email=email, defaults={'role': 'USER'})
    if created:
        user.set_password(password)
        user.save()
        print(f"Created test user: {email}")
    else:
        print(f"Using existing test user: {email}")
    
    # 1. Test Successful Login Logging
    print("\n1. Testing Successful Login Logging...")
    factory = RequestFactory()
    request = factory.post('/api/token/')
    request.META['REMOTE_ADDR'] = '192.168.1.100'
    request.META['HTTP_USER_AGENT'] = 'TestAgent/1.0'
    
    log_user_login(user, request, login_method='EMAIL', success=True, details={'role': 'USER'})
    
    # Verify log entry
    latest_log = AuditLog.objects.filter(user=user, action='LOGIN').order_by('-timestamp').first()
    
    if latest_log:
        print("  [PASS] AuditLog entry created")
        if latest_log.ip_address == '192.168.1.100':
            print("  [PASS] IP Address captured correctly")
        else:
            print(f"  [FAIL] IP Address mismatch: {latest_log.ip_address}")
            
        if latest_log.user_agent == 'TestAgent/1.0':
            print("  [PASS] User Agent captured correctly")
        else:
             print(f"  [FAIL] User Agent mismatch: {latest_log.user_agent}")
             
        changes = latest_log.changes
        if changes.get('login_method') == 'EMAIL' and changes.get('success') is True:
             print("  [PASS] Metadata (method, success) captured correctly")
        else:
             print(f"  [FAIL] Metadata mismatch: {changes}")
    else:
        print("  [FAIL] No AuditLog entry found")

    # 2. Test Failed Login Logging
    print("\n2. Testing Failed Login Logging...")
    request = factory.post('/api/token/')
    request.META['REMOTE_ADDR'] = '10.0.0.5'
    
    log_failed_login("unknown@hacker.com", request, reason='Invalid credentials', login_method='EMAIL')
    
    # Verify security event
    latest_event = SecurityEvent.objects.filter(event_type='FAILED_LOGIN').order_by('-timestamp').first()
    
    if latest_event:
        print("  [PASS] SecurityEvent entry created")
        if latest_event.ip_address == '10.0.0.5':
             print("  [PASS] IP Address captured correctly")
        else:
             print(f"  [FAIL] IP Address mismatch: {latest_event.ip_address}")
        
        if "unknown@hacker.com" in latest_event.description:
             print("  [PASS] Description contains email")
        else:
             print("  [FAIL] Description missing email")
    else:
         print("  [FAIL] No SecurityEvent entry found")

    print("\nVerification Complete!")

if __name__ == "__main__":
    verify_login_tracking()
