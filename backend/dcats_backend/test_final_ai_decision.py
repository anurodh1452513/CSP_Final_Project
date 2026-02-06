"""
Test for final_ai_decision function
Validates simplified AI decision logic
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_scan.verdict_engine import final_ai_decision

def test_ai_signal_without_camera():
    """AI signal present + no camera proof = AI_GENERATED"""
    forensic = {
        "signals": {
            "neural_confidence": 0.85,
            "deepfake_score": 0.0,
            "manipulation_score": 0.0
        },
        "has_provenance": False,
        "camera": None
    }
    
    result = final_ai_decision(forensic)
    assert result["verdict"] == "AI_GENERATED", f"Expected AI_GENERATED, got {result['verdict']}"
    assert result["confidence"] == 99.0, f"Expected 99.0, got {result['confidence']}"
    print("✅ TEST 1 PASSED: AI signal without camera proof → AI_GENERATED (99.0%)")

def test_camera_proof_present():
    """Real camera proof present = AUTHENTIC"""
    forensic = {
        "signals": {
            "neural_confidence": 0.0,
            "deepfake_score": 0.0,
            "manipulation_score": 0.0
        },
        "has_provenance": True,
        "camera": "Canon EOS R5"
    }
    
    result = final_ai_decision(forensic)
    assert result["verdict"] == "AUTHENTIC", f"Expected AUTHENTIC, got {result['verdict']}"
    assert result["confidence"] == 95.0, f"Expected 95.0, got {result['confidence']}"
    print("✅ TEST 2 PASSED: Camera proof present → AUTHENTIC (95.0%)")

def test_no_signals_no_camera():
    """No AI signal + no camera proof = AUTHENTIC (Option B: trust absence)"""
    forensic = {
        "signals": {
            "neural_confidence": 0.0,
            "deepfake_score": 0.0,
            "manipulation_score": 0.0
        },
        "has_provenance": False,
        "camera": None
    }
    
    result = final_ai_decision(forensic)
    assert result["verdict"] == "AUTHENTIC", f"Expected AUTHENTIC, got {result['verdict']}"
    assert result["confidence"] == 75.0, f"Expected 75.0, got {result['confidence']}"
    print("✅ TEST 3 PASSED: No signals + no camera → AUTHENTIC (75.0% - Option B: trust absence)")

def test_unknown_camera():
    """Unknown camera model + weak AI signals = AI_GENERATED (conservative)"""
    forensic = {
        "signals": {
            "neural_confidence": 0.5,
            "deepfake_score": 0.0,
            "manipulation_score": 0.0
        },
        "has_provenance": True,
        "camera": "Unknown"  # Not a valid camera model
    }
    
    result = final_ai_decision(forensic)
    assert result["verdict"] == "AI_GENERATED", f"Expected AI_GENERATED, got {result['verdict']}"
    assert result["confidence"] == 65.0, f"Expected 65.0, got {result['confidence']}"
    print("✅ TEST 4 PASSED: Unknown camera model + weak AI signals → AI_GENERATED (conservative)")

def test_multiple_ai_signals():
    """Multiple AI signals present (strong signals >= 85%)"""
    forensic = {
        "signals": {
            "neural_confidence": 0.9,  # Strong signal
            "deepfake_score": 0.7,
            "manipulation_score": 0.6
        },
        "has_provenance": False,
        "camera": ""  # Empty string = no camera
    }
    
    result = final_ai_decision(forensic)
    assert result["verdict"] == "AI_GENERATED", f"Expected AI_GENERATED, got {result['verdict']}"
    assert result["confidence"] == 99.0, f"Expected 99.0, got {result['confidence']}"
    print("✅ TEST 5 PASSED: Multiple AI signals (strong >= 85%) → AI_GENERATED (99.0%)")

def test_camera_overrides_ai_signal():
    """Camera proof present: weak AI signals overridden"""
    forensic = {
        "signals": {
            "neural_confidence": 0.7,  # Weak AI signal (50-85%)
            "deepfake_score": 0.8,
            "manipulation_score": 0.0
        },
        "has_provenance": True,
        "camera": "iPhone 15 Pro"  # Real camera
    }
    
    result = final_ai_decision(forensic)
    # Note: Max signal is 0.8 which is < 0.85, so it's WEAK signal
    # Weak signal + camera proof = AUTHENTIC (deterministic override)
    assert result["verdict"] == "AUTHENTIC", f"Expected AUTHENTIC, got {result['verdict']}"
    assert result["confidence"] == 95.0, f"Expected 95.0, got {result['confidence']}"
    print("✅ TEST 6 PASSED: Camera proof overrides weak AI signals → AUTHENTIC (95.0%)")

def main():
    print("\n" + "="*80)
    print("FINAL_AI_DECISION FUNCTION TEST SUITE")
    print("Testing simplified forensic decision logic")
    print("="*80 + "\n")
    
    try:
        test_ai_signal_without_camera()
        test_camera_proof_present()
        test_no_signals_no_camera()
        test_unknown_camera()
        test_multiple_ai_signals()
        test_camera_overrides_ai_signal()
        
        print("\n" + "="*80)
        print("✅ ALL 6 TESTS PASSED")
        print("="*80)
        print("\nSummary (Option B - Balanced):")
        print("  • Strong AI signal (>=85%) + no camera → AI_GENERATED (99%)")
        print("  • Camera proof exists → AUTHENTIC (95%)")
        print("  • No signals + no camera → AUTHENTIC (75% - trust absence)")
        print("  • Weak signal + unknown camera → AI_GENERATED (conservative)")
        print("  • Camera proof overrides weak AI signals")
        print("\n✅ final_ai_decision function is working correctly (Option B)\n")
        return 0
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
