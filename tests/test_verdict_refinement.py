import os
import sys
import unittest
from unittest.mock import MagicMock

# Add backend to path so we can import dcats_backend as a package
backend_path = os.path.join(os.getcwd(), 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Import the modules using absolute paths
from dcats_backend.ai_scan.verdict_engine import decide_verdict, AnalysisInput, AISignalLevel

class TestVerdictRefinement(unittest.TestCase):
    def test_cryptographic_signature_is_strong(self):
        """Test that ai_cryptographic_signature_verified results in a STRONG signal."""
        inp = AnalysisInput(ai_cryptographic_signature_verified=True)
        result = decide_verdict(inp)
        print(f"\nDEBUG test_cryptographic_signature_is_strong: verdict={result.verdict}, reason={result.reason}")
        self.assertEqual(result.verdict, "AI_GENERATED")
        # Fixed assertion: Matches [A4-STRONG] if c2pa_ai_verified is False but this is True
        # Actually, if ai_cryptographic_signature_verified is True, it triggers STRONG signal.
        # But the reason block at 388 only checks specific ones.
        # Let's check:
        # 392: elif data.ai_platform_signature_verified or data.known_ai_source:
        # 395: elif data.neural_confidence >= 0.85:
        # 398: else: [A4-STRONG] Multiple definitive AI artifacts...
        self.assertIn("A4-STRONG", result.reason)
        
    def test_whatsapp_compression_neutrality(self):
        """Test that we can distinguish between social media compression and AI noise."""
        inp = AnalysisInput(
            neural_confidence=0.01,
            has_ai_pixel_patterns=False
        )
        # Missing camera metadata
        result = decide_verdict(inp)
        print(f"\nDEBUG test_whatsapp_compression_neutrality: verdict={result.verdict}, reason={result.reason}")
        self.assertEqual(result.verdict, "AUTHENTIC")
        self.assertIn("N2-CLEAN", result.reason)
        
    def test_weak_ai_without_camera_proof(self):
        """Test that weak AI signals without camera proof result in AI_GENERATED."""
        inp = AnalysisInput(neural_confidence=0.65) # WEAK signal (0.05-0.85)
        result = decide_verdict(inp)
        print(f"\nDEBUG test_weak_ai_without_camera_proof: verdict={result.verdict}, reason={result.reason}")
        self.assertEqual(result.verdict, "AI_GENERATED")
        self.assertIn("conservative", result.reason.lower())
        
    def test_weak_ai_with_camera_proof(self):
        """Test that weak AI signals WITH camera proof result in AUTHENTIC."""
        inp = AnalysisInput(
            neural_confidence=0.65, 
            c2pa_ai_verified=False
        )
        # In verdict_engine.py:
        # camera_proof_verified = (data.c2pa_authentic_verified or data.real_camera_verified or ...)
        inp.real_camera_verified = True
        
        result = decide_verdict(inp)
        print(f"\nDEBUG test_weak_ai_with_camera_proof: verdict={result.verdict}, reason={result.reason}")
        self.assertEqual(result.verdict, "AUTHENTIC")
        self.assertIn("OVERRIDE", result.reason)

if __name__ == '__main__':
    unittest.main()
