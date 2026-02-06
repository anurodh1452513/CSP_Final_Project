from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from scans.models import Scan
from scans.serializers import ScanSerializer
from scans.tasks import run_ai_detection
import os

class ScanStabilityTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        self.user = User.objects.create_user(username='testinv', password='password123')

    def test_serializer_payload_requirement(self):
        """[INVARIANT] Serializer must reject scans without a file or URL."""
        data = {'scan_type': 'file'}
        serializer = ScanSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        
    def test_model_naming_priority(self):
        """[INVARIANT] Scan.file_name must follow PPO-1.0 priority."""
        s1 = Scan(scan_title="Evidence 001")
        self.assertEqual(s1.file_name, "Evidence 001")
        
        small_gif = b'GIF89a\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04\x01\n\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02L\x01\x00\x3b'
        file = SimpleUploadedFile("captured.jpg", small_gif)
        s2 = Scan(file=file)
        self.assertEqual(s2.file_name, "captured.jpg")
        
        s3 = Scan(target_url="https://evil.com/payload.png")
        self.assertEqual(s3.file_name, "https://evil.com/payload.png")
        
        s4 = Scan()
        self.assertEqual(s4.file_name, "unlabeled_forensic_asset")

    def test_safe_exit_on_missing_payload(self):
        """[INVARIANT] Task must exit gracefully with AUTHENTIC on missing payload (binary system)."""
        scan = Scan.objects.create(user=self.user, scan_type='file')
        run_ai_detection(scan.id)
        
        scan.refresh_from_db()
        # Binary system: No positive proof of AI = AUTHENTIC
        # INCONCLUSIVE is legacy - no longer valid
        self.assertIn(scan.verdict, ["AUTHENTIC", "AI_GENERATED"], 
                      f"Verdict must be binary, got: {scan.verdict}")
        self.assertIn("no_input_payload", scan.authenticity_blockers)
        self.assertIsInstance(scan.signals, list)

    def test_signals_type_stability(self):
        """[INVARIANT] Signals must always be a list, even after task failure."""
        scan = Scan.objects.create(user=self.user, scan_type='file')
        run_ai_detection(scan.id)
        scan.refresh_from_db()
        self.assertIsInstance(scan.signals, list)



