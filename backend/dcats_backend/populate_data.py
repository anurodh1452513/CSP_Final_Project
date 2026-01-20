import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings_new')
django.setup()

from django.contrib.auth import get_user_model
from cases.models import Case
from scans.models import Scan
from reports.models import Report

User = get_user_model()

def populate():
    # 1. Create Users
    print("Creating users...")
    admin_email = "admin@dcats.com"
    if not User.objects.filter(username="admin").exists():
        admin = User.objects.create_superuser(
            username="admin",
            email=admin_email,
            password="admin123",
            first_name="Admin",
            last_name="User",
            role='ADMIN'
        )
        print(f"Created Admin: {admin_email}")
    else:
        admin = User.objects.get(username="admin")
        print(f"Admin already exists: {admin_email}")

    analyst_email = "analyst@dcats.com"
    if not User.objects.filter(username="analyst").exists():
        analyst = User.objects.create_user(
            username="analyst",
            email=analyst_email,
            password="password123",
            first_name="Jane",
            last_name="Doe",
            role='INVESTIGATOR'
        )
        print(f"Created Analyst: {analyst_email}")
    else:
        analyst = User.objects.get(username="analyst")

    # 2. Create Cases
    print("Creating cases...")
    case1, created = Case.objects.get_or_create(
        title="Deepfake Campaign #492",
        defaults={
            'description': "Investigation into a coordinated deepfake campaign targeting public officials.",
            'status': 'OPEN',
            'investigator': admin,
        }
    )
    
    case2, created = Case.objects.get_or_create(
        title="Audio Verification Request",
        defaults={
            'description': "Verification of leaked audio recording from unknown source.",
            'status': 'CLOSED',
            'investigator': analyst,
        }
    )

    # 3. Create Scans
    print("Creating scans...")
    if not Scan.objects.filter(file_name="suspicious_video.mp4").exists():
        Scan.objects.create(
            file_name="suspicious_video.mp4",
            file_type="video/mp4",
            user=admin,
            ai_score=0.98,
            source_platform='Twitter',
            status="FAKE",
            scan_metadata={"resolution": "1080p", "duration": "45s"},
            manipulation_indicators=["Inconsistent lighting", "Unnatural blinking"]
        )
    
    if not Scan.objects.filter(file_name="meeting_audio.wav").exists():
        Scan.objects.create(
            file_name="meeting_audio.wav",
            file_type="audio/wav",
            user=analyst,
            ai_score=0.05,
            source_platform='Other',
            status="AUTHENTIC",
            scan_metadata={"format": "wav", "sample_rate": "44100Hz"},
            manipulation_indicators=[]
        )

    # 4. Create Reports
    print("Creating reports...")
    if not Report.objects.filter(title="Q3 Disinformation Analysis").exists():
        Report.objects.create(
            title="Q3 Disinformation Analysis",
            content="Summary of disinformation trends observed in Q3...",
            generated_by=admin,
            case=case1, 
        )

    print("Data population complete.")

if __name__ == '__main__':
    populate()
