import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from users.models import User

def cleanup_users():
    target_email = "narendra11@gmail.com"
    target_username = "narendra"
    
    print(f"--- User Cleanup ---")
    print(f"Target to KEEP: {target_username} ({target_email})")
    
    # Check if target exists
    target_user = User.objects.filter(username=target_username).first()
    
    if not target_user:
        print(f"CRITICAL: Target user {target_username} not found! Creating it now...")
        # Verify if email exists under different username
        email_user = User.objects.filter(email=target_email).first()
        if email_user:
             print(f"User with email {target_email} exists as '{email_user.username}'. Renaming to '{target_username}'...")
             email_user.username = target_username
             email_user.set_password("Nari225@")
             email_user.is_superuser = True
             email_user.is_staff = True
             email_user.role = 'ADMIN'
             email_user.save()
             target_user = email_user
        else:
            target_user = User.objects.create_superuser(
                username=target_username,
                email=target_email,
                password="Nari225@"
            )
            target_user.role = 'ADMIN'
            target_user.save()
            print("Target user created.")
    else:
        # Ensure target has correct properties
        if target_user.email != target_email:
            print(f"Updating email for {target_username} to {target_email}")
            target_user.email = target_email
        target_user.is_superuser = True
        target_user.is_staff = True
        target_user.role = 'ADMIN'
        target_user.set_password("Nari225@")
        target_user.save()
        print("Target user verified and updated.")

    # Delete others
    users_to_delete = User.objects.exclude(id=target_user.id)
    count = users_to_delete.count()
    
    if count > 0:
        print(f"\nDeleting {count} other users...")
        for u in users_to_delete:
            print(f" - Deleting: ID {u.id} | {u.username} | {u.email} | {u.role}")
            u.delete()
        print("\nCleanup complete.")
    else:
        print("\nNo other users to delete.")

    # Final Verification
    print("\n--- Final User List ---")
    for u in User.objects.all():
        print(f"ID: {u.id} | Username: {u.username} | Email: {u.email} | Role: {u.role}")

if __name__ == "__main__":
    cleanup_users()
