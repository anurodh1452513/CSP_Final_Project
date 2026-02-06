"""
DCATS Test Suite - Complete Implementation Verification

Tests all 6 verdict scenarios:
✅ A1: C2PA Cryptographic Proof → AI_GENERATED (RED)
✅ A2: Known AI Platform → AI_GENERATED (RED)
✅ A3: Screenshot + Neural ≥90% → AI_GENERATED (RED)
✅ R1: Verified Real Camera → AUTHENTIC (GREEN)
✅ R2: Default Safe Fallback → AUTHENTIC (GREEN)
✅ Edge Cases: Neural 85%, Screenshot alone, Missing metadata

Run: python manage.py test ai_scan.tests.test_verdict_implementation
"""

import json
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile

User = get_user_model()

from ai_scan.verdict_engine import (
    decide_verdict,
    AnalysisInput,
    CanonicalVerdict,
    VerdictColor,
    detect_ai_platform,
)
from ai_scan.verdict_gate import enforce_public_verdict, validate_public_verdict
from ai_scan.audit_logger import log_verdict_decision, SignalCollection, get_verdict_statistics
from scans.models import Scan


class VerdictEngineTests(TestCase):
    """Test all verdict engine decision paths."""

    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    # ════════════════════════════════════════════════════════════════════════════════
    # 🔴 SCENARIO A1: CRYPTOGRAPHIC PROOF (C2PA)
    # ════════════════════════════════════════════════════════════════════════════════

    def test_a1_c2pa_cryptographic_proof_triggers_ai(self):
        """
        ✅ SCENARIO A1: C2PA AI Signature
        
        Input: C2PA manifest present with AI claim
        Expected: AI_GENERATED (RED) with reason about cryptographic proof
        Evidence: C2PA manifest with trainedAlgorithmicMedia claim
        """
        print("\n🧪 TEST A1: C2PA Cryptographic Proof")
        
        # Create analysis input with C2PA AI claim
        analysis = AnalysisInput(
            c2pa_present=True,
            c2pa_ai_claim=True,  # ← Critical: This triggers A1
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        # Decide verdict
        result = decide_verdict(analysis)
        
        # Assertions
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        self.assertIn("A1", result.reason)
        self.assertIn("C2PA", result.reason)
        self.assertIn("cryptographic", result.reason)
        
        # Log verdict
        signals = SignalCollection(
            c2pa_present=True,
            c2pa_ai_claim=True,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        entry = log_verdict_decision(
            verdict="AI_GENERATED",
            decision_path="A1",
            reason=result.reason,
            confidence_score=0.95,
            signals=signals,
        )
        
        print(f"  ✅ A1 PASS: {result.verdict} (RED) - {result.reason[:50]}...")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # 🔴 SCENARIO A2: KNOWN AI PLATFORM
    # ════════════════════════════════════════════════════════════════════════════════

    def test_a2_dall_e_platform_triggers_ai(self):
        """
        ✅ SCENARIO A2: Known AI Platform - DALL-E
        
        Input: Metadata contains DALL-E creator attribution
        Expected: AI_GENERATED (RED)
        Evidence: Platform name in file metadata
        """
        print("\n🧪 TEST A2: Known AI Platform (DALL-E)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=True,  # ← Critical: This triggers A2
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        self.assertIn("A2", result.reason)
        self.assertIn("platform", result.reason)
        
        print(f"  ✅ A2 PASS: {result.verdict} (RED) - {result.reason[:50]}...")
        return result

    def test_a2_midjourney_platform_triggers_ai(self):
        """Test A2 with Midjourney platform detection."""
        print("\n🧪 TEST A2b: Known AI Platform (Midjourney)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=True,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        
        print(f"  ✅ A2b PASS: {result.verdict} (RED)")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # 🔴 SCENARIO A3: SCREENSHOT + NEURAL ≥90%
    # ════════════════════════════════════════════════════════════════════════════════

    def test_a3_screenshot_plus_neural_90_triggers_ai(self):
        """
        ✅ SCENARIO A3: Screenshot + Neural ≥90%
        
        Input: Screenshot detected AND Neural confidence ≥90%
        Expected: AI_GENERATED (RED)
        Critical: BOTH conditions required (not one or the other)
        """
        print("\n🧪 TEST A3: Screenshot + Neural ≥90%")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=True,  # ← First condition
            neural_confidence=0.95,  # ← Second condition: ≥90%
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        # Option B: Neural ≥85% is STRONG signal (reason mentions this, not screenshot)
        self.assertIn("STRONG", result.reason.upper())
        
        print(f"  ✅ A3 PASS: {result.verdict} (RED) with neural 95%")
        return result

    def test_a3_screenshot_90_percent_exactly(self):
        """Test A3 with exactly 90% confidence (boundary condition)."""
        print("\n🧪 TEST A3b: Screenshot + Neural exactly 90%")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=True,
            neural_confidence=0.90,  # Exactly 90%
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        
        print(f"  ✅ A3b PASS: {result.verdict} (RED) at exactly 90%")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # ❌ CRITICAL: NEURAL ALONE CANNOT TRIGGER AI
    # ════════════════════════════════════════════════════════════════════════════════

    def test_neural_85_alone_does_trigger_ai(self):
        """
        ✅ Option B: Neural ≥85% IS a STRONG signal → AI_GENERATED
        
        In Option B (Balanced), neural confidence ≥85% is classified
        as a STRONG AI signal and triggers AI_GENERATED verdict.
        """
        print("\n🧪 TEST CRITICAL: Neural 85% alone TRIGGERS AI (Option B)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.85,  # ← STRONG signal threshold
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        # Option B: Neural ≥85% = STRONG signal = AI_GENERATED
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        
        print(f"  ✅ PASS: Neural 85% → {result.verdict} (RED)")
        print(f"     Reason: ≥85% is STRONG signal in Option B")
        return result

    def test_screenshot_with_weak_signal_triggers_ai(self):
        """
        ✅ Option B: Screenshot + metadata_stripped = WEAK signal
        Without camera proof, WEAK signals → AI_GENERATED (conservative)
        
        Screenshot with neural 50-85% is a WEAK signal.
        """
        print("\n🧪 TEST CRITICAL: Screenshot + WEAK signal TRIGGERS AI (Option B)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=True,  # ← Screenshot detected
            metadata_stripped=True,  # ← Metadata removed
            neural_confidence=0.75,  # ← WEAK signal (50-85%)
            real_camera_verified=False,  # ← No camera proof
        )
        
        result = decide_verdict(analysis)
        
        # Option B: WEAK signal + no camera proof = AI_GENERATED
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        
        print(f"  ✅ PASS: Screenshot + WEAK → {result.verdict} (RED)")
        print(f"     Reason: WEAK signal without camera proof in Option B")
        return result

    def test_neural_89_plus_screenshot_triggers_ai(self):
        """
        ✅ Option B: Neural 89% IS a STRONG signal → AI_GENERATED
        
        Threshold in Option B is 85%, not 90%.
        89% neural confidence is a STRONG signal.
        """
        print("\n🧪 TEST CRITICAL: Neural 89% + screenshot TRIGGERS AI (Option B)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=True,
            neural_confidence=0.89,  # ← STRONG signal (≥85%)
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        # Option B: Neural ≥85% = STRONG signal = AI_GENERATED
        self.assertEqual(result.verdict, CanonicalVerdict.AI_GENERATED)
        self.assertEqual(result.color, VerdictColor.RED)
        
        print(f"  ✅ PASS: Neural 89% → {result.verdict} (RED)")
        print(f"     Reason: 89% ≥ 85% threshold (Option B)")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # 🟢 SCENARIO R1: VERIFIED REAL CAMERA
    # ════════════════════════════════════════════════════════════════════════════════

    def test_r1_real_camera_verified_returns_authentic(self):
        """
        ✅ SCENARIO R1: Verified Real Camera
        
        Input: Sensor-level evidence (Bayer pattern + noise + hardware model)
        Expected: AUTHENTIC (GREEN)
        Evidence: Real camera capture with complete ISP pipeline
        """
        print("\n🧪 TEST R1: Verified Real Camera")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=True,  # ← Real camera evidence
        )
        
        result = decide_verdict(analysis)
        
        self.assertEqual(result.verdict, CanonicalVerdict.AUTHENTIC)
        self.assertEqual(result.color, VerdictColor.GREEN)
        # Option B uses [N1-VERIFIED] instead of R1
        self.assertIn("camera", result.reason.lower())
        
        print(f"  ✅ R1 PASS: {result.verdict} (GREEN)")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # 🟢 SCENARIO R2: DEFAULT SAFE FALLBACK
    # ════════════════════════════════════════════════════════════════════════════════

    def test_r2_default_safe_fallback_returns_authentic(self):
        """
        ✅ SCENARIO R2: Default Safe Fallback (MOST COMMON)
        
        Input: No AI evidence, no real camera evidence
        Expected: AUTHENTIC (GREEN) - safe default
        Reason: Absence of AI proof is not proof of AI
        
        This represents:
        - Real photos with metadata stripped (download, email, social media)
        - Screenshots of real images
        - Cropped/resized images
        - Any content where provenance is lost
        """
        print("\n🧪 TEST R2: Default Safe Fallback")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        # MUST default to AUTHENTIC (Option B: trust absence of AI signals)
        self.assertEqual(result.verdict, CanonicalVerdict.AUTHENTIC)
        self.assertEqual(result.color, VerdictColor.GREEN)  # Option B uses GREEN
        # Option B uses [N2-CLEAN] for no AI signals
        
        print(f"  ✅ R2 PASS: {result.verdict} (GREEN) - Honest State")
        print(f"     Most common case: real images with lost metadata")
        return result

    def test_r2_downloaded_image_returns_authentic(self):
        """
        Real-world scenario: Image downloaded from internet.
        Has no metadata, screenshot, or AI platform info.
        R2 rule: Mark as AUTHENTIC (safe default).
        """
        print("\n🧪 TEST R2b: Downloaded image (metadata lost)")
        
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        result = decide_verdict(analysis)
        
        # MUST default to AUTHENTIC (Option B: trust absence of AI signals)
        self.assertEqual(result.verdict, CanonicalVerdict.AUTHENTIC)
        self.assertEqual(result.color, VerdictColor.GREEN)  # Option B uses GREEN
        
        print(f"  ✅ R2b PASS: Downloaded image → {result.verdict} (GREEN)")
        return result

    # ════════════════════════════════════════════════════════════════════════════════
    # VERDICT GATE TESTS
    # ════════════════════════════════════════════════════════════════════════════════

    def test_verdict_gate_enforces_binary_only(self):
        """
        Test that verdict gate only accepts AI_GENERATED or AUTHENTIC.
        Rejects INCONCLUSIVE, UNVERIFIED, PROVENANCE_LOST, etc.
        """
        print("\n🧪 TEST: Verdict Gate - Binary Only Enforcement")
        
        # Valid: AI_GENERATED
        valid_ai = enforce_public_verdict("AI_GENERATED")
        self.assertEqual(valid_ai, "AI_GENERATED")
        print(f"  ✅ AI_GENERATED accepted")
        
        # Valid: AUTHENTIC
        valid_auth = enforce_public_verdict("AUTHENTIC")
        self.assertEqual(valid_auth, "AUTHENTIC")
        print(f"  ✅ AUTHENTIC accepted")
        
        # Invalid: INCONCLUSIVE
        invalid_inconc = enforce_public_verdict("INCONCLUSIVE")
        self.assertEqual(invalid_inconc, "AI_GENERATED")  # Option B: error fallback
        print(f"  ✅ INCONCLUSIVE rejected → defaults to AI_GENERATED")
        
        # Invalid: None (should be handled gracefully)
        invalid_none = enforce_public_verdict(None)  # type: ignore
        self.assertEqual(invalid_none, "AI_GENERATED")  # Option B: error fallback
        print(f"  ✅ None rejected → defaults to AI_GENERATED")
        
        print(f"  ✅ Tertiary enforcement PASS")

    # ════════════════════════════════════════════════════════════════════════════════
    # AI PLATFORM DETECTION TESTS
    # ════════════════════════════════════════════════════════════════════════════════

    def test_platform_detection_dalle(self):
        """Test detection of DALL-E in metadata."""
        print("\n🧪 TEST: Platform Detection - DALL-E")
        
        metadata = {
            "software": "DALL-E",
            "creator": "OpenAI DALL-E",
        }
        result = {}
        
        is_ai = detect_ai_platform(metadata, result)
        
        self.assertTrue(is_ai)
        print(f"  ✅ DALL-E detected")

    def test_platform_detection_midjourney(self):
        """Test detection of Midjourney in metadata."""
        print("\n🧪 TEST: Platform Detection - Midjourney")
        
        metadata = {
            "generator": "Midjourney",
        }
        result = {}
        
        is_ai = detect_ai_platform(metadata, result)
        
        self.assertTrue(is_ai)
        print(f"  ✅ Midjourney detected")

    def test_platform_detection_no_ai(self):
        """Test that normal camera metadata doesn't trigger platform detection."""
        print("\n🧪 TEST: Platform Detection - Normal Photo")
        
        metadata = {
            "software": "iPhone Camera",
            "camera_make": "Apple",
        }
        result = {}
        
        is_ai = detect_ai_platform(metadata, result)
        
        self.assertFalse(is_ai)
        print(f"  ✅ Normal photo not detected as AI platform")

    # ════════════════════════════════════════════════════════════════════════════════
    # AUDIT LOGGING TESTS
    # ════════════════════════════════════════════════════════════════════════════════

    def test_audit_logging_logs_verdicts(self):
        """Test that verdicts are properly logged to audit trail."""
        print("\n🧪 TEST: Audit Logging")
        
        signals = SignalCollection(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=True,
            neural_confidence=0.95,
            real_camera_verified=False,
        )
        
        entry = log_verdict_decision(
            verdict="AI_GENERATED",
            decision_path="A3",
            reason="Screenshot + neural 95%",
            confidence_score=0.95,
            signals=signals,
        )
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry["verdict"], "AI_GENERATED")
        self.assertEqual(entry["decision_path"], "A3")
        self.assertEqual(entry["confidence_score"], 0.95)
        
        print(f"  ✅ Verdict logged to audit trail")

    def test_audit_statistics(self):
        """Test that audit statistics are calculated correctly."""
        print("\n🧪 TEST: Audit Statistics")
        
        # Isolation: Clear audit log for today so counts are predictable
        from ai_scan.audit_logger import AUDIT_LOG_FILE
        if AUDIT_LOG_FILE.exists():
            with open(AUDIT_LOG_FILE, 'w') as f:
                f.write("") # Truncate

        # Log several verdicts
        for i in range(3):
            log_verdict_decision(
                verdict="AI_GENERATED",
                decision_path="A2",
                confidence_score=0.9,
            )
        
        for i in range(7):
            log_verdict_decision(
                verdict="AUTHENTIC",
                decision_path="R2",
                confidence_score=0.75,
            )
        
        stats = get_verdict_statistics()
        
        self.assertEqual(stats["ai_generated_count"], 3)
        self.assertEqual(stats["authentic_count"], 7)
        self.assertEqual(stats["total_verdicts"], 10)
        self.assertAlmostEqual(stats["ai_percentage"], 30.0, places=1)
        
        print(f"  ✅ Statistics: {stats['ai_generated_count']} AI, {stats['authentic_count']} Authentic")


class IntegrationTests(TestCase):
    """Integration tests for complete verdict workflow."""

    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_end_to_end_ai_generated_verdict(self):
        """
        End-to-end test: A1 scenario (C2PA) all the way to verdict.
        """
        print("\n🧪 TEST E2E: Full workflow - A1 (C2PA) → AI_GENERATED")
        
        # Create analysis
        analysis = AnalysisInput(
            c2pa_present=True,
            c2pa_ai_claim=True,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        # Decide verdict
        result = decide_verdict(analysis)
        
        # Enforce binary
        enforced = enforce_public_verdict(result.verdict)
        
        # Log verdict
        signals = SignalCollection(
            c2pa_present=True,
            c2pa_ai_claim=True,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        entry = log_verdict_decision(
            verdict=enforced,
            decision_path="A1",
            reason=result.reason,
            confidence_score=0.95,
            signals=signals,
        )
        
        # Assertions
        self.assertEqual(result.verdict, "AI_GENERATED")
        self.assertEqual(result.color, VerdictColor.RED)
        self.assertEqual(enforced, "AI_GENERATED")
        self.assertEqual(entry["verdict"], "AI_GENERATED")
        
        print(f"  ✅ E2E A1 PASS: {result.verdict} → {enforced} → logged")

    def test_end_to_end_authentic_verdict(self):
        """
        End-to-end test: R2 scenario (default) all the way to verdict.
        """
        print("\n🧪 TEST E2E: Full workflow - R2 (Default) → AUTHENTIC")
        
        # Create analysis (all false = default case)
        analysis = AnalysisInput(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        
        # Decide verdict
        result = decide_verdict(analysis)
        
        # Enforce binary
        enforced = enforce_public_verdict(result.verdict)
        
        # Log verdict
        signals = SignalCollection(
            c2pa_present=False,
            c2pa_ai_claim=False,
            known_ai_source=False,
            is_screenshot=False,
            neural_confidence=0.0,
            real_camera_verified=False,
        )
        entry = log_verdict_decision(
            verdict=enforced,
            decision_path="R2",
            reason=result.reason,
            confidence_score=0.75,
            signals=signals,
        )
        
        # Assertions
        self.assertEqual(result.verdict, "AUTHENTIC")
        self.assertEqual(result.color, VerdictColor.GREEN)  # Option B uses GREEN
        self.assertEqual(enforced, "AUTHENTIC")
        
        print(f"  ✅ E2E R2 PASS: {result.verdict} → {enforced} → logged")


if __name__ == '__main__':
    import unittest
    unittest.main()



