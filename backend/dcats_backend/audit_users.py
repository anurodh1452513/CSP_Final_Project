import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from users.models import User
from django.db.models import Count

def audit_users():
    print("--- User Audit ---")
    
    # Check for duplicate emails
    emails = User.objects.values('email').annotate(c=Count('id')).filter(c__gt=1)
    if emails:
        print("\nDuplicate Emails Found:")
        for e in emails:
            email = e['email']
            count = e['c']
            users = User.objects.filter(email=email)
            print(f"\nEmail: '{email}' (counts: {count})")
            for u in users:
                print(f"  - ID: {u.id}, Username: {u.username}, Role: {u.role}, Staff: {u.is_staff}, Active: {u.is_active}")
    else:
        print("\nNo duplicate emails found.")
        
    # Check for duplicate usernames
    usernames = User.objects.values('username').annotate(c=Count('id')).filter(c__gt=1)
    if usernames:
        print("\nDuplicate Usernames Found:")
        for u_entry in usernames:
            username = u_entry['username']
            count = u_entry['c']
            users = User.objects.filter(username=username)
            print(f"\nUsername: '{username}' (counts: {count})")
            for u in users:
                print(f"  - ID: {u.id}, Email: {u.email}, Role: {u.role}")
    else:
        print("\nNo duplicate usernames found.")

    # List all users for general overview
    print("\nAll Users:")
    for u in User.objects.all():
        print(f"ID: {u.id}, Username: {u.username}, Email: {u.email}, Role: {u.role}")

if __name__ == "__main__":
    audit_users()
