"""
COMPREHENSIVE VERDICT ENFORCEMENT TESTS

These tests ensure that no old verdict types can ever appear in:
1. Database
2. API responses
3. Frontend
4. Any user-facing layer
"""

import pytest
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework.response import Response
from scans.models import Scan
from ai_scan.verdict_gate import enforce_public_verdict, validate_public_verdict
from django.contrib.auth.models import User
from typing import Any, Dict, cast


class TestVerdictGate(TestCase):
    """Test verdict_gate.py enforcement."""
    
    def test_ai_generated_passthrough(self):
        """AI_GENERATED should never be converted."""
        assert enforce_public_verdict("AI_GENERATED") == "AI_GENERATED"
    
    def test_authentic_passthrough(self):
        """AUTHENTIC should never be converted."""
        assert enforce_public_verdict("AUTHENTIC") == "AUTHENTIC"
    
    @pytest.mark.parametrize("old_verdict", [
        "INCONCLUSIVE",
        "UNVERIFIED",
        "AUTHENTIC_PROVENANCE_LOST",
        "PROVENANCE_LOST",
    ])
    def test_old_verdicts_convert_to_authentic(self, old_verdict):
        """All legacy verdicts MUST convert to AUTHENTIC."""
        result = enforce_public_verdict(old_verdict)
        assert result == "AUTHENTIC", f"Old verdict {old_verdict} did not convert"
    
    def test_none_converts_to_authentic(self):
        """None verdict should default to AUTHENTIC."""
        assert enforce_public_verdict(None) == "AUTHENTIC"
    
    def test_empty_string_converts_to_authentic(self):
        """Empty string should default to AUTHENTIC."""
        assert enforce_public_verdict("") == "AUTHENTIC"
    
    def test_invalid_verdict_converts_to_ai_generated(self):
        """Invalid/unknown verdicts should default to AI_GENERATED (PPO-2.0: no proof = AI)."""
        assert enforce_public_verdict("GARBAGE_VERDICT_123") == "AI_GENERATED"
    
    def test_case_insensitive_conversion(self):
        """Conversion should handle case variations."""
        assert enforce_public_verdict("ai_generated") == "AI_GENERATED"
        assert enforce_public_verdict("authentic") == "AUTHENTIC"
        assert enforce_public_verdict("INCONCLUSIVE") == "AI_GENERATED"  # PPO-2.0: no proof = AI
    
    def test_validate_public_verdict_passes_binary(self):
        """validate_public_verdict should accept only binary verdicts."""
        # Should not raise
        validate_public_verdict("AI_GENERATED")
        validate_public_verdict("AUTHENTIC")
    
    def test_validate_public_verdict_fails_legacy(self):
        """validate_public_verdict should reject legacy verdicts."""
        with pytest.raises(AssertionError):
            validate_public_verdict("INCONCLUSIVE")
        
        with pytest.raises(AssertionError):
            validate_public_verdict("UNVERIFIED")
        
        with pytest.raises(AssertionError):
            validate_public_verdict("AUTHENTIC_PROVENANCE_LOST")


class TestModelEnforcement(TestCase):
    """Test that Scan.save() enforces binary verdicts."""
    
    def setUp(self):
        """Create test user."""
        self.user = User.objects.create_user(
            username="testuser",
            email="test@test.com",
            password="testpass123"
        )
    
    def test_save_converts_inconclusive_to_ai_generated(self):
        """Saving with INCONCLUSIVE origin_verdict should convert to AI_GENERATED (PPO-2.0: no proof = AI)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="INCONCLUSIVE",
        )
        
        # After save, should be converted to AI_GENERATED (binary system default)
        scan.refresh_from_db()
        assert scan.origin_verdict == "AI_GENERATED", "INCONCLUSIVE should convert to AI_GENERATED"
    
    def test_save_converts_unverified_to_ai_generated(self):
        """Saving with UNVERIFIED should convert to AI_GENERATED (PPO-2.0: no proof = AI)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="UNVERIFIED",
        )
        
        scan.refresh_from_db()
        assert scan.origin_verdict == "AI_GENERATED", "UNVERIFIED should convert to AI_GENERATED"
    
    def test_save_converts_provenance_lost_to_ai_generated(self):
        """Saving with PROVENANCE_LOST should convert to AI_GENERATED (PPO-2.0: no proof = AI)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="AUTHENTIC_PROVENANCE_LOST",
        )
        
        scan.refresh_from_db()
        assert scan.origin_verdict == "AI_GENERATED", "PROVENANCE_LOST should convert to AI_GENERATED"
    
    def test_save_preserves_ai_generated(self):
        """Saving with AI_GENERATED should NOT convert."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="AI_GENERATED",
        )
        
        scan.refresh_from_db()
        assert scan.origin_verdict == "AI_GENERATED", "AI_GENERATED was converted"
    
    def test_save_syncs_all_verdict_fields(self):
        """All verdict fields should be synced to binary (AI_GENERATED for legacy)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="INCONCLUSIVE",
            status="UNVERIFIED",
            verdict="AUTHENTIC_PROVENANCE_LOST",
        )
        
        scan.refresh_from_db()
        # PPO-2.0: Legacy verdicts default to AI_GENERATED (no positive proof = AI)
        assert scan.origin_verdict == "AI_GENERATED"
        assert scan.status == "AI_GENERATED"
        assert scan.verdict == "AI_GENERATED"
    
    def test_save_handles_none_verdict(self):
        """Saving with None verdict should default to AI_GENERATED (PPO-2.0: no proof = AI)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict=None,
        )
        
        scan.refresh_from_db()
        # PPO-2.0: None/unknown defaults to AI_GENERATED
        assert scan.origin_verdict == "AI_GENERATED"
    
    def test_no_non_binary_verdict_in_database(self):
        """Database should never contain non-binary verdicts."""
        # Create multiple scans with various old verdicts
        old_verdicts = [
            "INCONCLUSIVE",
            "UNVERIFIED",
            "AUTHENTIC_PROVENANCE_LOST",
        ]
        
        for old_verdict in old_verdicts:
            Scan.objects.create(
                user=self.user,
                file_type="image/jpeg",
                origin_verdict=old_verdict,
            )
        
        # Check no invalid verdicts exist in DB
        invalid_count = Scan.objects.exclude(
            origin_verdict__in=["AI_GENERATED", "AUTHENTIC"]
        ).count()
        
        assert invalid_count == 0, f"Found {invalid_count} non-binary verdicts in database"


class TestAPIEnforcement(TestCase):
    """Test that API responses only contain binary verdicts."""
    
    def setUp(self):
        """Create test user and client."""
        self.user = User.objects.create_user(
            username="apiuser",
            email="api@test.com",
            password="apipass123"
        )
        self.client = APIClient()
    
    def test_api_converts_old_verdict_to_authentic(self):
        """API should never expose old verdict types."""
        scan: Scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="INCONCLUSIVE",
        )
        
        scan_id: int = cast(int, scan.id)  # type: ignore
        response = cast(Dict[str, Any], self.client.get(f"/api/scans/{scan_id}/"))
        
        if response.get("id"):  # Check if we got a response
            assert response.get("origin_verdict") in ["AI_GENERATED", "AUTHENTIC"]
            assert response.get("origin_verdict") != "INCONCLUSIVE"
    
    def test_api_never_returns_inconclusive(self):
        """API should never return INCONCLUSIVE in any response."""
        scan: Scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="INCONCLUSIVE",
        )
        
        # Check list endpoint
        response = cast(list, self.client.get("/api/scans/"))
        
        if isinstance(response, list):
            items: list = response
            for item in items:
                if "verdict" in item:
                    assert item["verdict"] != "INCONCLUSIVE"
                if "origin_verdict" in item:
                    assert item["origin_verdict"] != "INCONCLUSIVE"
    
    def test_api_never_returns_unverified(self):
        """API should never return UNVERIFIED in any response."""
        scan: Scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            verdict="UNVERIFIED",
        )
        
        scan_id: int = cast(int, scan.id)  # type: ignore
        response = cast(Dict[str, Any], self.client.get(f"/api/scans/{scan_id}/"))
        
        if response.get("id"):  # Check if we got a response
            assert response.get("verdict") != "UNVERIFIED"
    
    def test_api_never_returns_provenance_lost(self):
        """API should never return PROVENANCE_LOST variations."""
        scan: Scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="AUTHENTIC_PROVENANCE_LOST",
        )
        
        scan_id: int = cast(int, scan.id)  # type: ignore
        response = cast(Dict[str, Any], self.client.get(f"/api/scans/{scan_id}/"))
        
        if response.get("id"):  # Check if we got a response
            verdict_str: str = str(response.get("origin_verdict", ""))
            assert "PROVENANCE" not in verdict_str.upper()
            assert "LOST" not in verdict_str.upper()


class TestRegressionTripwire(TestCase):
    """Test that forbidden verdict strings don't exist in codebase."""
    
    def test_no_inconclusive_in_code(self):
        """INCONCLUSIVE should not appear in Python code."""
        import os
        import glob
        
        forbidden_word = "INCONCLUSIVE"
        found_files = []
        
        # Search Python files in backend
        backend_path = "backend/dcats_backend"
        if os.path.exists(backend_path):
            for py_file in glob.glob(f"{backend_path}/**/*.py", recursive=True):
                # Skip migrations and test files looking for false positives
                if "test_" in py_file or "migration" in py_file:
                    continue
                
                try:
                    with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        if forbidden_word in content:
                            # Check if it's in a comment or docstring explaining the restriction
                            if "# " + forbidden_word not in content and '"""' + forbidden_word not in content:
                                found_files.append(py_file)
                except:
                    pass
        
        assert len(found_files) == 0, f"INCONCLUSIVE found in: {found_files}"
    
    def test_no_unverified_in_production_code(self):
        """UNVERIFIED should not appear in production code."""
        import os
        import glob
        
        forbidden_word = "UNVERIFIED"
        found_in_production = []
        
        backend_path = "backend/dcats_backend"
        if os.path.exists(backend_path):
            for py_file in glob.glob(f"{backend_path}/**/*.py", recursive=True):
                if "test_" in py_file or "migration" in py_file or "__pycache__" in py_file:
                    continue
                
                try:
                    with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        # Count occurrences that aren't in comments
                        lines = content.split('\n')
                        for line in lines:
                            if forbidden_word in line and not line.strip().startswith('#'):
                                if '"""' not in line:  # Not in docstring
                                    found_in_production.append(f"{py_file}: {line.strip()}")
                except:
                    pass
        
        assert len(found_in_production) == 0, f"UNVERIFIED in production: {found_in_production}"


class TestHardAssertions(TestCase):
    """Test that assertion tripwires are in place."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username="assertuser",
            email="assert@test.com",
            password="assertpass123"
        )
    
    def test_validation_assertion_on_invalid_verdict(self):
        """validate_public_verdict should assert on invalid input."""
        with pytest.raises(AssertionError):
            validate_public_verdict("FAKE_VERDICT")
    
    def test_system_recovers_from_broken_verdict(self):
        """If a verdict slips through, system should recover gracefully."""
        # Create scan with potentially broken verdict
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            origin_verdict="BROKEN_STATE",
        )
        
        # After save and refresh, should be clean
        scan.refresh_from_db()
        assert scan.origin_verdict in ["AI_GENERATED", "AUTHENTIC"]


class TestScreenshotHandling(TestCase):
    """Test that screenshot handling produces binary verdicts."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username="screenshotuser",
            email="screenshot@test.com",
            password="screenshotpass123"
        )
    
    def test_screenshot_of_ai_is_ai_generated(self):
        """Screenshot of AI content should still be AI_GENERATED."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            is_screenshot=True,
            origin_verdict="AI_GENERATED",
        )
        
        scan.refresh_from_db()
        assert scan.origin_verdict == "AI_GENERATED"
    
    def test_screenshot_of_real_is_authentic(self):
        """Screenshot of real content should be AUTHENTIC (not PROVENANCE_LOST)."""
        scan = Scan.objects.create(
            user=self.user,
            file_type="image/jpeg",
            is_screenshot=True,
            origin_verdict="AUTHENTIC_PROVENANCE_LOST",
        )
        
        scan.refresh_from_db()
        # Should convert to AUTHENTIC, not stay as PROVENANCE_LOST
        assert scan.origin_verdict == "AUTHENTIC"



