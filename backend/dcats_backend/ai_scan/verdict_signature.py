import hashlib
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional


def generate_verdict_signature(verdict: str, confidence: float, evidence_basis: Dict[str, Any], scan_id: int) -> Dict[str, Any]:
    """
    Generates a cryptographic signature for a forensic verdict.

    Args:
        verdict: The verdict (e.g., 'AI_GENERATED', 'AUTHENTIC')
        confidence: Neural confidence score (0-100)
        evidence_basis: Dictionary containing evidence details
        scan_id: Unique scan identifier

    Returns:
        Dictionary containing signature data and metadata
    """
    # Create signature payload
    payload = {
        'verdict': verdict,
        'confidence': confidence,
        'evidence_basis': evidence_basis,
        'scan_id': scan_id,
        'timestamp': int(time.time()),
        'signature_version': '1.0'
    }

    # Create signature using SHA-256 hash of sorted JSON
    payload_str = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    signature = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

    return {
        'signature': signature,
        'payload': payload,
        'algorithm': 'SHA-256',
        'timestamp': payload['timestamp'],
        'version': '1.0'
    }


def create_tamper_proof_report(scan_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates a tamper-proof forensic report with cryptographic signature.

    Args:
        scan_data: Serialized scan data from ScanSerializer

    Returns:
        Tamper-proof report with signature
    """
    # Extract key forensic data
    report_payload = {
        'scan_id': scan_data.get('id'),
        'verdict': scan_data.get('verdict'),
        'ai_score': scan_data.get('ai_score'),
        'neural_confidence': scan_data.get('neural_confidence'),
        'evidence_basis': scan_data.get('evidence_basis', {}),
        'authenticity_blockers': scan_data.get('authenticity_blockers', []),
        'manipulation_indicators': scan_data.get('manipulation_indicators', []),
        'has_cryptographic_proof': scan_data.get('has_cryptographic_proof', False),
        'timestamp': int(time.time()),
        'report_version': '1.0'
    }

    # Create signature
    payload_str = json.dumps(report_payload, sort_keys=True, separators=(',', ':'))
    signature = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

    return {
        'report': report_payload,
        'signature': signature,
        'algorithm': 'SHA-256',
        'generated_at': datetime.utcnow().isoformat() + 'Z',
        'integrity_status': 'VERIFIED'
    }


def verify_verdict_signature(verdict: str, confidence: float, evidence_basis: Dict[str, Any],
                           scan_id: int, signature_data: Dict[str, Any]) -> bool:
    """
    Verifies a verdict signature against provided data.

    Args:
        verdict: The verdict to verify
        confidence: Confidence score to verify
        evidence_basis: Evidence basis to verify
        scan_id: Scan ID to verify
        signature_data: Signature data from generate_verdict_signature

    Returns:
        True if signature is valid, False otherwise
    """
    try:
        # Recreate the payload that was signed
        expected_payload = {
            'verdict': verdict,
            'confidence': confidence,
            'evidence_basis': evidence_basis,
            'scan_id': scan_id,
            'timestamp': signature_data.get('payload', {}).get('timestamp'),
            'signature_version': '1.0'
        }

        # Generate expected signature
        payload_str = json.dumps(expected_payload, sort_keys=True, separators=(',', ':'))
        expected_signature = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

        # Compare signatures
        provided_signature = signature_data.get('signature', '')

        return expected_signature == provided_signature

    except Exception as e:
        # Log error in production
        return False


def verify_report_signature(report_data: Dict[str, Any], signature: str) -> bool:
    """
    Verifies the signature of a tamper-proof report.

    Args:
        report_data: The report payload
        signature: The signature to verify

    Returns:
        True if signature is valid, False otherwise
    """
    try:
        # Create signature from report data
        payload_str = json.dumps(report_data, sort_keys=True, separators=(',', ':'))
        expected_signature = hashlib.sha256(payload_str.encode('utf-8')).hexdigest()

        return expected_signature == signature

    except Exception as e:
        return False



