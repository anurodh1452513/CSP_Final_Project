"""
Chain of Custody Management for Forensic Evidence
Implements SHA-256 hash-chaining for immutable audit trails
"""
import hashlib
import logging
import secrets
from datetime import datetime
from django.utils import timezone

logger = logging.getLogger(__name__)


class ChainOfCustodyManager:
    """
    Manages chain of custody for forensic evidence using cryptographic hash chaining.
    Each evidence item stores a hash of: previous_hash + evidence_hash + timestamp
    This creates an immutable audit trail that can detect any tampering.
    """
    
    @staticmethod
    def compute_evidence_hash(scan_instance):
        """
        Compute SHA-256 hash of the evidence file or scan data.
        
        Args:
            scan_instance: Scan model instance
            
        Returns:
            str: SHA-256 hash of the evidence
        """
        hasher = hashlib.sha256()
        
        # Hash file content if available
        if scan_instance.file and hasattr(scan_instance.file, 'path'):
            try:
                import os
                if os.path.exists(scan_instance.file.path):
                    with open(scan_instance.file.path, 'rb') as f:
                        # Read in chunks to handle large files
                        while chunk := f.read(8192):
                            hasher.update(chunk)
            except Exception as e:
                logger.error(f"File hash error: {e}")
                # Fallback to metadata hash
                hasher.update(str(scan_instance.id).encode())
                hasher.update(str(scan_instance.scan_title).encode())
        else:
            # For URL scans or missing files, hash the metadata
            hasher.update(str(scan_instance.id).encode())
            hasher.update(str(scan_instance.target_url or '').encode())
            hasher.update(str(scan_instance.scan_title or '').encode())
        
        return hasher.hexdigest()
    
    @staticmethod
    def create_custody_entry(scan_instance, previous_hash=None):
        """
        Create a new chain of custody entry for a scan.
        
        Args:
            scan_instance: Scan model instance
            previous_hash: Hash of the previous custody entry (None for first entry)
            
        Returns:
            str: The custody hash for this entry
        """
        # Compute evidence hash
        evidence_hash = ChainOfCustodyManager.compute_evidence_hash(scan_instance)
        
        # Get timestamp
        timestamp = timezone.now().isoformat()
        
        # Compute custody hash: SHA256(previous_hash + evidence_hash + timestamp + scan_id)
        hasher = hashlib.sha256()
        hasher.update((previous_hash or '0' * 64).encode())  # Genesis hash if first entry
        hasher.update(evidence_hash.encode())
        hasher.update(timestamp.encode())
        hasher.update(str(scan_instance.id).encode())
        hasher.update(str(scan_instance.user.id).encode())  # Include user for accountability
        
        custody_hash = hasher.hexdigest()
        
        # Update scan instance
        scan_instance.custody_hash = custody_hash
        scan_instance.previous_custody_hash = previous_hash or ('0' * 64)
        scan_instance.custody_timestamp = timezone.now()
        scan_instance.custody_verified = True
        scan_instance.save(update_fields=[
            'custody_hash', 
            'previous_custody_hash', 
            'custody_timestamp', 
            'custody_verified'
        ])
        
        return custody_hash
    
    @staticmethod
    def verify_chain_integrity(scan_instance):
        """
        Verify the integrity of the chain of custody for a scan.
        
        Args:
            scan_instance: Scan model instance
            
        Returns:
            dict: Verification result with status and details
        """
        if not scan_instance.custody_hash:
            return {
                'verified': False,
                'status': 'NO_CUSTODY_RECORD',
                'message': 'No chain of custody record exists for this evidence'
            }
        
        # Recompute the custody hash
        evidence_hash = ChainOfCustodyManager.compute_evidence_hash(scan_instance)
        
        hasher = hashlib.sha256()
        hasher.update(scan_instance.previous_custody_hash.encode())
        hasher.update(evidence_hash.encode())
        hasher.update(scan_instance.custody_timestamp.isoformat().encode())
        hasher.update(str(scan_instance.id).encode())
        hasher.update(str(scan_instance.user.id).encode())
        
        recomputed_hash = hasher.hexdigest()
        
        # Compare with stored hash
        if recomputed_hash == scan_instance.custody_hash:
            return {
                'verified': True,
                'status': 'INTEGRITY_CONFIRMED',
                'message': 'Chain of custody integrity verified',
                'custody_hash': scan_instance.custody_hash,
                'evidence_hash': evidence_hash,
                'timestamp': scan_instance.custody_timestamp.isoformat(),
                'previous_hash': scan_instance.previous_custody_hash
            }
        else:
            return {
                'verified': False,
                'status': 'INTEGRITY_BREACH',
                'message': 'Chain of custody integrity check FAILED - evidence may have been tampered with',
                'stored_hash': scan_instance.custody_hash,
                'computed_hash': recomputed_hash,
                'timestamp': scan_instance.custody_timestamp.isoformat()
            }
    
    @staticmethod
    def get_chain_history(scan_instance):
        """
        Get the full chain of custody history by traversing backwards.
        
        Args:
            scan_instance: Scan model instance
            
        Returns:
            list: Chain history with verification status for each link
        """
        from scans.models import Scan
        
        chain = []
        current_scan = scan_instance
        max_depth = 100  # Prevent infinite loops
        depth = 0
        
        while current_scan and depth < max_depth:
            verification = ChainOfCustodyManager.verify_chain_integrity(current_scan)
            
            chain.append({
                'scan_id': str(getattr(current_scan, 'id', '')),
                'scan_title': current_scan.scan_title,
                'custody_hash': current_scan.custody_hash,
                'timestamp': current_scan.custody_timestamp.isoformat() if current_scan.custody_timestamp else None,
                'user': current_scan.user.username,
                'verified': verification['verified'],
                'status': verification['status']
            })
            
            # Find previous entry in chain
            if current_scan.previous_custody_hash and current_scan.previous_custody_hash != ('0' * 64):
                try:
                    current_scan = Scan.objects.get(custody_hash=current_scan.previous_custody_hash)
                except Scan.DoesNotExist:
                    chain.append({
                        'scan_id': 'UNKNOWN',
                        'custody_hash': current_scan.previous_custody_hash,
                        'status': 'CHAIN_BREAK',
                        'message': 'Previous custody record not found'
                    })
                    break
            else:
                # Reached genesis
                break
            
            depth += 1
        
        return chain
    
    @staticmethod
    def generate_custody_report(scan_instance):
        """
        Generate a comprehensive chain of custody report.
        
        Args:
            scan_instance: Scan model instance
            
        Returns:
            dict: Detailed custody report
        """
        verification = ChainOfCustodyManager.verify_chain_integrity(scan_instance)
        chain_history = ChainOfCustodyManager.get_chain_history(scan_instance)
        
        return {
            'scan_id': str(scan_instance.id),
            'scan_title': scan_instance.scan_title,
            'current_verification': verification,
            'chain_length': len(chain_history),
            'chain_history': chain_history,
            'all_verified': all(link.get('verified', False) for link in chain_history if 'verified' in link),
            'generated_at': timezone.now().isoformat()
        }
    
    @staticmethod
    def log_deletion(scan_instance, user, deletion_reason="", ip_address="", user_agent=""):
        """
        Log a scan deletion with full chain of custody tracking.
        Creates immutable deletion record for content tracing.
        
        Args:
            scan_instance: Scan model instance being deleted
            user: User deleting the scan
            deletion_reason: Reason for deletion
            ip_address: IP address of user
            user_agent: User agent string
            
        Returns:
            dict: Deletion log details and recovery information
        """
        from scans.models import ScanDeletionLog, ContentTraceLog
        
        # Generate recovery token
        recovery_token = secrets.token_hex(32)
        
        # Compute content hash
        content_hash = ChainOfCustodyManager.compute_evidence_hash(scan_instance)
        
        # Create deletion log
        deletion_log = ScanDeletionLog.objects.create(
            scan_id=scan_instance.id,
            user=user,
            content_hash=content_hash,
            deletion_reason=deletion_reason,
            custody_hash_before=scan_instance.custody_hash or 'NONE',
            custody_hash_after=scan_instance.custody_hash or 'NONE',
            ip_address=ip_address,
            user_agent=user_agent,
            recoverable=True,
            recovery_token=recovery_token
        )
        
        # Log the deletion action in content trace
        ContentTraceLog.objects.create(
            original_scan_id=scan_instance.id,
            content_hash=content_hash,
            action='DELETED',
            actor=user,
            details={
                'deletion_log_id': getattr(deletion_log, 'id', None),
                'recovery_token': recovery_token,
                'reason': deletion_reason
            }
        )
        
        # Store deletion information on scan
        scan_instance.deleted_at = timezone.now()
        scan_instance.deleted_by = user
        scan_instance.deletion_reason = deletion_reason
        scan_instance.content_hash = content_hash
        scan_instance.deletion_custody_hash = scan_instance.custody_hash
        scan_instance.trace_tokens = [recovery_token]
        
        logger.warning(
            f"Scan {getattr(scan_instance, 'id', 'N/A')} marked for deletion by {user.email if user else 'Unknown'}. "
            f"Recovery token: {recovery_token}"
        )
        
        return {
            'deletion_log_id': getattr(deletion_log, 'id', None),
            'recovery_token': recovery_token,
            'content_hash': content_hash,
            'deleted_at': deletion_log.deletion_timestamp.isoformat(),
            'recoverable': True,
            'recovery_instructions': f"Use recovery_token: {recovery_token} to restore deleted scan"
        }
    
    @staticmethod
    def trace_content(content_hash):
        """
        Trace all scans and derivatives containing specific content.
        Useful for finding copies or related scans after deletion.
        
        Args:
            content_hash: SHA-256 hash of content to trace
            
        Returns:
            dict: Full trace of content across all scans
        """
        from scans.models import Scan, ScanDeletionLog, ContentTraceLog
        
        # Find all scans with this content
        scans = Scan.objects.filter(content_hash=content_hash).values('id', 'scan_title', 'created_at', 'is_deleted')
        
        # Find deletion logs
        deletions = ScanDeletionLog.objects.filter(content_hash=content_hash).values(
            'scan_id', 'deleted_at', 'user__email', 'deletion_reason', 'recovery_token'
        )
        
        # Find trace logs
        traces = ContentTraceLog.objects.filter(content_hash=content_hash).order_by('timestamp').values(
            'action', 'timestamp', 'actor__email', 'original_scan_id', 'derived_scan_id'
        )
        
        return {
            'content_hash': content_hash,
            'scan_count': len(scans),
            'scans': list(scans),
            'deletion_count': len(deletions),
            'deletions': list(deletions),
            'trace_log': list(traces),
            'recovery_available': len([d for d in deletions if d['recovery_token']])
        }
    
    @staticmethod
    def recover_deleted_scan(recovery_token):
        """
        Recover a previously deleted scan using recovery token.
        
        Args:
            recovery_token: Token provided at deletion time
            
        Returns:
            dict: Recovery status and scan information
        """
        from scans.models import ScanDeletionLog, Scan, ContentTraceLog
        
        try:
            deletion_log = ScanDeletionLog.objects.get(recovery_token=recovery_token)
            
            # Get original scan
            try:
                scan = Scan.objects.get(id=deletion_log.scan_id)
                
                # Restore the scan
                scan.is_deleted = False
                scan.deleted_at = None
                scan.save(update_fields=['is_deleted', 'deleted_at'])
                
                # Log recovery
                ContentTraceLog.objects.create(
                    original_scan_id=getattr(scan, 'id', None),
                    content_hash=deletion_log.content_hash,
                    action='RECOVERED',
                    details={'recovery_log_id': getattr(deletion_log, 'id', None)}
                )
                
                logger.info(f"Scan {getattr(scan, 'id', 'N/A')} successfully recovered using token {recovery_token}")
                
                return {
                    'status': 'SUCCESS',
                    'scan_id': getattr(scan, 'id', None),
                    'scan_title': scan.scan_title,
                    'restored_at': timezone.now().isoformat(),
                    'message': 'Scan successfully recovered from deletion'
                }
            except Scan.DoesNotExist:
                return {
                    'status': 'ERROR',
                    'message': f'Original scan {deletion_log.scan_id} not found',
                    'scan_id': deletion_log.scan_id
                }
        except ScanDeletionLog.DoesNotExist:
            return {
                'status': 'ERROR',
                'message': 'Invalid or expired recovery token'
            }


# ==========================================
# FORENSIC STUB FUNCTIONS (Academic Prototype)
# ==========================================

def create_custody_log(scan_id, action, actor="system"):
    """
    Forensic Stub: Chain of Custody Logger
    This function simulates forensic audit trail creation.
    
    Args:
        scan_id: ID of the scan being logged
        action: Action being performed
        actor: User or system performing the action
        
    Returns:
        dict: Custody log entry
    """
    from datetime import datetime
    
    return {
        "scan_id": scan_id,
        "action": action,
        "actor": actor,
        "timestamp": datetime.utcnow().isoformat(),
        "note": "Prototype custody log - production would use blockchain or immutable storage"
    }



