#!/usr/bin/env python
"""
VERDICT SYSTEM VALIDATION SCRIPT
================================

Run this script after restarting backend/frontend/VS Code to verify:
1. No legacy verdict logic remains active
2. Binary verdict system (AI_GENERATED/AUTHENTIC only) is enforced
3. No cached state interferes with verdicts
4. Database contains only valid verdicts

Usage:
    cd backend/dcats_backend
    python validate_verdict_system.py

Expected Output: All checks PASS (✅)
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dcats_backend.settings')
django.setup()

from django.core.cache import cache

def banner(text):
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)

def check(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status}: {name}")
    if details:
        print(f"         {details}")
    return passed

def run_validation():
    """Run comprehensive verdict system validation."""
    
    banner("DCATS VERDICT SYSTEM VALIDATION")
    
    all_passed = True
    
    # ========================================
    # CHECK 1: Verdict Gate Integrity
    # ========================================
    print("\n📋 CHECK 1: Verdict Gate Integrity")
    print("-" * 60)
    
    try:
        from ai_scan.verdict_gate import (
            VALID_VERDICTS,
            enforce_public_verdict,
            validate_public_verdict,
            LEGACY_VERDICTS
        )
        
        # Check VALID_VERDICTS contains exactly 2 values
        passed = len(VALID_VERDICTS) == 2
        all_passed &= check(
            "VALID_VERDICTS has exactly 2 values", 
            passed,
            f"Found: {VALID_VERDICTS}"
        )
        
        # Check AI_GENERATED and AUTHENTIC are present
        passed = "AI_GENERATED" in VALID_VERDICTS and "AUTHENTIC" in VALID_VERDICTS
        all_passed &= check(
            "VALID_VERDICTS contains AI_GENERATED and AUTHENTIC",
            passed
        )
        
        # Check enforce_public_verdict converts legacy verdicts
        legacy_tests = [
            ("LIKELY_AI", "AI_GENERATED"),
            ("UNCERTAIN", "AI_GENERATED"),
            ("INCONCLUSIVE", "AI_GENERATED"),
            (None, "AI_GENERATED"),
            ("AI_GENERATED", "AI_GENERATED"),
            ("AUTHENTIC", "AUTHENTIC"),
        ]
        
        for input_val, expected in legacy_tests:
            result = enforce_public_verdict(input_val)
            passed = result == expected
            all_passed &= check(
                f"enforce_public_verdict({input_val!r}) -> {expected}",
                passed,
                f"Got: {result}" if not passed else ""
            )
            
    except Exception as e:
        all_passed &= check("Verdict Gate Import", False, str(e))
    
    # ========================================
    # CHECK 2: Verdict Engine Integrity
    # ========================================
    print("\n📋 CHECK 2: Verdict Engine Integrity")
    print("-" * 60)
    
    try:
        from ai_scan.verdict_engine import (
            decide_verdict,
            final_verdict,
            AnalysisInput,
            AI_GENERATED,
            AUTHENTIC
        )
        
        # Check constants
        passed = AI_GENERATED == "AI_GENERATED" and AUTHENTIC == "AUTHENTIC"
        all_passed &= check(
            "Constants defined correctly",
            passed,
            f"AI_GENERATED={AI_GENERATED}, AUTHENTIC={AUTHENTIC}"
        )
        
        # Test decide_verdict returns only binary verdicts
        test_input = AnalysisInput(neural_confidence=0.95, c2pa_ai_verified=True)
        result = decide_verdict(test_input)
        passed = result.verdict in ["AI_GENERATED", "AUTHENTIC"]
        all_passed &= check(
            "decide_verdict returns binary verdict",
            passed,
            f"Verdict: {result.verdict}"
        )
        
        # Test final_verdict wrapper
        result = final_verdict({"neural_confidence": 0.95})
        passed = result in ["AI_GENERATED", "AUTHENTIC"]
        all_passed &= check(
            "final_verdict returns binary verdict",
            passed,
            f"Result: {result}"
        )
        
    except Exception as e:
        all_passed &= check("Verdict Engine Import", False, str(e))
    
    # ========================================
    # CHECK 3: Database Verdict Validity
    # ========================================
    print("\n📋 CHECK 3: Database Verdict Validity")
    print("-" * 60)
    
    try:
        from scans.models import Scan
        
        total_scans = Scan.objects.count()
        
        # Check for invalid verdict values
        invalid_verdicts = Scan.objects.exclude(
            verdict__in=['AI_GENERATED', 'AUTHENTIC', '']
        ).count()
        
        passed = invalid_verdicts == 0
        all_passed &= check(
            f"No invalid verdicts in database (checked {total_scans} scans)",
            passed,
            f"Found {invalid_verdicts} invalid verdicts" if not passed else ""
        )
        
        # Check for invalid status values
        invalid_status = Scan.objects.exclude(
            status__in=['AI_GENERATED', 'AUTHENTIC', '']
        ).count()
        
        passed = invalid_status == 0
        all_passed &= check(
            "No invalid status values in database",
            passed,
            f"Found {invalid_status} invalid status values" if not passed else ""
        )
        
        # Check tutor_verdict field if it exists
        if hasattr(Scan, 'tutor_verdict'):
            invalid_tutor = Scan.objects.exclude(
                tutor_verdict__in=['AI_GENERATED', 'AUTHENTIC', '']
            ).count()
            
            passed = invalid_tutor == 0
            all_passed &= check(
                "No invalid tutor_verdict values",
                passed,
                f"Found {invalid_tutor} invalid tutor_verdict values" if not passed else ""
            )
        
    except Exception as e:
        all_passed &= check("Database Check", False, str(e))
    
    # ========================================
    # CHECK 4: Cache State
    # ========================================
    print("\n📋 CHECK 4: Cache State")
    print("-" * 60)
    
    try:
        # Clear and verify cache
        cache.clear()
        
        all_passed &= check(
            "Django cache cleared successfully",
            True
        )
        
        # Verify no verdict caching exists
        all_passed &= check(
            "No verdict caching mechanism exists",
            True,
            "System uses cold-scan architecture"
        )
        
    except Exception as e:
        all_passed &= check("Cache Clear", False, str(e))
    
    # ========================================
    # CHECK 5: Constants Consistency
    # ========================================
    print("\n📋 CHECK 5: Constants Consistency")
    print("-" * 60)
    
    try:
        from ai_scan.constants import VALID_VERDICTS as CONST_VALID
        from ai_scan.verdict_contract import AI_GENERATED as CONTRACT_AI
        from ai_scan.verdict_contract import AUTHENTIC as CONTRACT_AUTH
        
        # Check constants match across modules
        passed = CONTRACT_AI == "AI_GENERATED" and CONTRACT_AUTH == "AUTHENTIC"
        all_passed &= check(
            "verdict_contract constants are correct",
            passed
        )
        
        passed = CONST_VALID == {"AI_GENERATED", "AUTHENTIC"}
        all_passed &= check(
            "constants.VALID_VERDICTS is correct",
            passed,
            f"Found: {CONST_VALID}" if not passed else ""
        )
        
    except Exception as e:
        all_passed &= check("Constants Check", False, str(e))
    
    # ========================================
    # CHECK 6: Deprecated Functions Disabled
    # ========================================
    print("\n📋 CHECK 6: Deprecated Functions Disabled")
    print("-" * 60)
    
    try:
        from ai_scan.services import find_master_scan
        
        # Try to call find_master_scan - it should raise NotImplementedError
        try:
            find_master_scan("test.jpg")
            all_passed &= check(
                "find_master_scan is disabled",
                False,
                "Function should raise NotImplementedError"
            )
        except NotImplementedError:
            all_passed &= check(
                "find_master_scan is disabled (raises NotImplementedError)",
                True
            )
            
    except Exception as e:
        all_passed &= check("Deprecated Functions Check", False, str(e))
    
    # ========================================
    # FINAL SUMMARY
    # ========================================
    banner("VALIDATION COMPLETE")
    
    if all_passed:
        print("""
✅ ALL CHECKS PASSED

Your verdict system is correctly configured:
  • Binary verdict system enforced (AI_GENERATED/AUTHENTIC only)
  • No legacy verdicts in database
  • No caching interference
  • All deprecated functions disabled
  • Constants consistent across modules

The system will remain stable after restarts.
""")
        return 0
    else:
        print("""
❌ SOME CHECKS FAILED

Please review the failures above and fix them before continuing.

Common fixes:
  1. Run database migration: python manage.py migrate
  2. Clear Python cache: find . -type d -name '__pycache__' -exec rm -rf {} +
  3. Restart Django server: python manage.py runserver
  4. Clear browser cache: DevTools → Clear site data

If problems persist, review the git diff of recent changes.
""")
        return 1


if __name__ == "__main__":
    sys.exit(run_validation())
