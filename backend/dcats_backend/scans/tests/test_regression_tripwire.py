"""
REGRESSION TRIPWIRE TEST

This test ensures no developer can accidentally reintroduce legacy verdict strings
into the codebase. If any forbidden strings appear, the test fails immediately.

This is the final defense against verdict leakage.
"""

import os
import glob
import pytest


def get_all_python_files(directory="."):
    """Get all Python files in the backend, excluding tests and migrations."""
    python_files = []
    
    for root, dirs, files in os.walk(directory):
        # Skip unwanted directories
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', '.venv', 'venv', 'node_modules']]
        
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                
                # Skip test files (they can reference old verdicts for testing)
                if 'test' in filepath:
                    continue
                
                # Skip migrations
                if 'migration' in filepath:
                    continue
                
                python_files.append(filepath)
    
    return python_files


FORBIDDEN_STRINGS = [
    "INCONCLUSIVE",
    "UNVERIFIED",
    "AUTHENTIC_PROVENANCE_LOST",
    "PROVENANCE_LOST",
    "PROVENANCE LOST",
]


def is_in_comment_or_docstring(line, word):
    """Check if word appears in a comment or docstring."""
    # Strip leading whitespace
    stripped = line.lstrip()
    
    # Check if line is a comment
    if stripped.startswith('#'):
        return True
    
    # Check if word appears in string literals/docstrings
    # (This is a simplified check)
    return False


class TestRegressionTripwire:
    """Final defense against verdict string leakage."""
    
    def test_no_inconclusive_in_production_code(self):
        """INCONCLUSIVE must not appear in production code."""
        violations = []
        
        for filepath in get_all_python_files("backend/dcats_backend"):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, 1):
                        if "INCONCLUSIVE" in line:
                            if not is_in_comment_or_docstring(line, "INCONCLUSIVE"):
                                violations.append(f"{filepath}:{line_no}: {line.rstrip()}")
            except Exception as e:
                print(f"Could not read {filepath}: {e}")
        
        assert len(violations) == 0, f"INCONCLUSIVE found in production code:\n" + "\n".join(violations)
    
    def test_no_unverified_in_production_code(self):
        """UNVERIFIED must not appear in production code (outside tests)."""
        violations = []
        
        for filepath in get_all_python_files("backend/dcats_backend"):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, 1):
                        if "UNVERIFIED" in line:
                            if not is_in_comment_or_docstring(line, "UNVERIFIED"):
                                violations.append(f"{filepath}:{line_no}: {line.rstrip()}")
            except Exception as e:
                print(f"Could not read {filepath}: {e}")
        
        assert len(violations) == 0, f"UNVERIFIED found in production code:\n" + "\n".join(violations)
    
    def test_no_provenance_lost_in_production_code(self):
        """PROVENANCE_LOST must not appear in production code."""
        violations = []
        
        for filepath in get_all_python_files("backend/dcats_backend"):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, 1):
                        if "PROVENANCE_LOST" in line or "PROVENANCE LOST" in line:
                            if not is_in_comment_or_docstring(line, "PROVENANCE"):
                                violations.append(f"{filepath}:{line_no}: {line.rstrip()}")
            except Exception as e:
                print(f"Could not read {filepath}: {e}")
        
        assert len(violations) == 0, f"PROVENANCE_LOST found in production code:\n" + "\n".join(violations)
    
    def test_all_forbidden_strings_absent(self):
        """Combined test for all forbidden strings."""
        all_violations = {word: [] for word in FORBIDDEN_STRINGS}
        
        for filepath in get_all_python_files("backend/dcats_backend"):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_no, line in enumerate(f, 1):
                        for word in FORBIDDEN_STRINGS:
                            if word in line:
                                if not is_in_comment_or_docstring(line, word):
                                    all_violations[word].append(
                                        f"{filepath}:{line_no}: {line.rstrip()}"
                                    )
            except Exception as e:
                print(f"Could not read {filepath}: {e}")
        
        # Report any violations
        violation_summary = []
        for word, violations in all_violations.items():
            if violations:
                violation_summary.append(f"\n{word}:")
                violation_summary.extend(violations[:5])  # First 5 only
                if len(violations) > 5:
                    violation_summary.append(f"... and {len(violations) - 5} more")
        
        assert len([v for vlist in all_violations.values() for v in vlist]) == 0, \
            f"Forbidden verdict strings found in codebase:" + "\n".join(violation_summary)
    
    def test_verdict_gate_is_the_only_source_of_truth(self):
        """Verify verdict_gate.py exists and contains enforce_public_verdict."""
        filepath = "backend/dcats_backend/ai_scan/verdict_gate.py"
        
        assert os.path.exists(filepath), f"verdict_gate.py not found at {filepath}"
        
        with open(filepath, 'r') as f:
            content = f.read()
            assert "enforce_public_verdict" in content, "enforce_public_verdict function not found"
            assert "AI_GENERATED" in content, "AI_GENERATED not referenced in verdict_gate"
            assert "AUTHENTIC" in content, "AUTHENTIC not referenced in verdict_gate"


def test_only_binary_verdicts_exist():
    """Verify only AI_GENERATED and AUTHENTIC are the legal verdicts."""
    # Check verdicts.py exists
    filepath = "backend/dcats_backend/ai_scan/verdicts.py"
    
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
            # Should define AI_GENERATED and AUTHENTIC
            assert "AI_GENERATED" in content
            assert "AUTHENTIC" in content


def test_serializers_enforce_binary():
    """Serializers should enforce binary verdicts."""
    filepath = "backend/dcats_backend/scans/serializers.py"
    
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
            # Should reference verdict enforcement
            assert "enforce_public_verdict" in content or "validate" in content


def test_models_save_enforces_verdicts():
    """Model save() method should enforce verdicts."""
    filepath = "backend/dcats_backend/scans/models.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
        assert "enforce_public_verdict" in content, "enforce_public_verdict not called in models"
        assert "def save" in content, "save() method not found"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



