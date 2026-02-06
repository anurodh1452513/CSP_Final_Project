from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from rest_framework.decorators import action
from ai_scan.ppo_doctrine import get_doctrine_metadata, get_doctrine_proof, verify_doctrine_integrity
from ai_scan.verdict_signature import create_tamper_proof_report, verify_verdict_signature
from scans.models import Scan
from scans.serializers import ScanSerializer


class PPODoctrineView(APIView):
    """
    Public endpoint exposing PPO-2.0 doctrine metadata and integrity proof.
    
    This allows external auditors to verify that the forensic doctrine
    has not been modified since deployment.
    """
    permission_classes = [permissions.AllowAny]  # Public endpoint
    
    def get(self, request):
        """Returns PPO-2.0 doctrine metadata and cryptographic proof."""
        metadata = get_doctrine_metadata()
        return Response(metadata, status=status.HTTP_200_OK)


class PPODoctrineVerifyView(APIView):
    """
    Endpoint for verifying doctrine integrity using a provided hash.
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        """
        Verifies that a provided hash matches the canonical PPO-2.0 doctrine.
        
        POST body:
        {
            "doctrine_hash": "sha256_hash_to_verify"
        }
        """
        provided_hash = request.data.get("doctrine_hash")
        
        if not provided_hash:
            return Response(
                {"error": "Missing required field: doctrine_hash"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        is_valid = verify_doctrine_integrity(provided_hash)
        
        return Response({
            "valid": is_valid,
            "canonical_hash": get_doctrine_metadata()["doctrine_hash"],
            "verification_timestamp": get_doctrine_proof()["verified_at"]
        }, status=status.HTTP_200_OK)


class TamperProofReportView(APIView):
    """
    Generates a cryptographically signed, tamper-proof forensic report.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, scan_id):
        """
        Generates a tamper-proof report for a specific scan.
        
        URL: /api/v1/scans/{scan_id}/tamper-proof-report/
        """
        try:
            scan = Scan.objects.get(id=scan_id, user=request.user)
        except Scan.DoesNotExist:
            return Response(
                {"error": "Scan not found or access denied"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Serialize scan data
        serializer = ScanSerializer(scan)
        scan_data = serializer.data
        
        # Generate tamper-proof report
        report = create_tamper_proof_report(scan_data)
        
        return Response(report, status=status.HTTP_200_OK)


class VerdictVerifyView(APIView):
    """
    Verifies the cryptographic signature of a verdict.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Verifies a verdict signature.
        
        POST body:
        {
            "scan_id": 123,
            "verdict": "AI_GENERATED" or "AUTHENTIC",
            "confidence": 0.0,
            "evidence_basis": {...},
            "signature_data": {...}
        }
        """
        required_fields = ["scan_id", "verdict", "confidence", "evidence_basis", "signature_data"]
        
        for field in required_fields:
            if field not in request.data:
                return Response(
                    {"error": f"Missing required field: {field}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        is_valid = verify_verdict_signature(
            verdict=request.data["verdict"],
            confidence=request.data["confidence"],
            evidence_basis=request.data["evidence_basis"],
            scan_id=request.data["scan_id"],
            signature_data=request.data["signature_data"]
        )
        
        return Response({
            "valid": is_valid,
            "verification_timestamp": get_doctrine_proof()["verified_at"]
        }, status=status.HTTP_200_OK)



