import pytest
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from rest_framework import status
from scans.models import Scan
from users.models import User
from unittest.mock import patch


class ScanViewSetTest(TestCase):
    """Test cases for ScanViewSet API endpoints."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    @patch('scans.tasks.run_ai_detection_sync')
    def test_create_scan_immediate_results(self, mock_run_ai_detection):
        """Test creating a scan with immediate AI detection results."""
        # Mock the AI detection to return immediate results
        mock_run_ai_detection.return_value = {
            'ai_score': 85.0,
            'verdict': 'AI_GENERATED',
            'status': 'AI_GENERATED',
            'reasons': 'High AI confidence detected',
            'confidence': 0.85,
            'signals': {'structural': True},
            'indicators': ['AI signature detected'],
            'contextual_assessment': {},
            'evidence_basis': {'ai_signals': ['structural_anomalies']},
            'authenticity_blockers': [],
            'detected_signals': ['structural_anomalies']
        }

        # Create a test file
        test_file = SimpleUploadedFile(
            "test_image.jpg",
            b"fake image content",
            content_type="image/jpeg"
        )

        # Make POST request to create scan
        response = self.client.post(
            '/api/v1/scans/',
            {
                'file': test_file,
                'scan_type': 'file'
            },
            format='multipart'
        )

        # Assert response status
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Assert scan was created
        scan_id = response.data.get('id')  # type: ignore
        self.assertIsNotNone(scan_id)

        # Refresh from database
        scan = Scan.objects.get(id=scan_id)

        # Assert immediate results were set
        self.assertEqual(scan.ai_score, 85.0)
        self.assertEqual(scan.verdict, 'AI_GENERATED')
        self.assertEqual(scan.status, 'AI_GENERATED')
        self.assertEqual(scan.interpretation_reasoning, 'High AI confidence detected')
        self.assertEqual(scan.neural_confidence, 85.0)  # 0.85 * 100
        self.assertTrue(scan.ai_structural_signals)
        self.assertIn('AI signature detected', scan.manipulation_indicators)
        self.assertEqual(scan.origin_verdict, 'AI_GENERATED')

        # Assert AI detection was called
        mock_run_ai_detection.assert_called_once_with(scan_id)

    def test_create_scan_without_file(self):
        """Test creating a scan without a file fails."""
        response = self.client.post(
            '/api/v1/scans/',
            {
                'scan_type': 'file'
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_scan_url_type(self):
        """Test creating a URL scan."""
        response = self.client.post(
            '/api/v1/scans/',
            {
                'scan_type': 'url',
                'target_url': 'https://example.com/image.jpg'
            }
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        scan_id = response.data.get('id')  # type: ignore
        scan = Scan.objects.get(id=scan_id)

        self.assertEqual(scan.scan_type, 'url')
        self.assertEqual(scan.target_url, 'https://example.com/image.jpg')



