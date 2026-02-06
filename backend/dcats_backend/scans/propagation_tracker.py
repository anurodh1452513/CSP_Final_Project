"""
Cross-Platform Propagation Tracking Module

Tracks content spread across social media platforms:
- Timeline generation
- Public reshare detection
- Version transformation tracking
- Platform-specific analysis
"""

import json
from datetime import datetime
from collections import defaultdict


class PropagationTracker:
    """Track content propagation across platforms"""
    
    def __init__(self):
        self.timeline = []
        self.platforms = set()
        self.versions = []
    
    def add_instance(self, platform, timestamp, account=None, url=None, hash_data=None):
        """
        Add a content instance to the propagation timeline
        
        Args:
            platform: Platform name (Twitter, Instagram, etc.)
            timestamp: When content appeared
            account: Account that shared it
            url: URL to the content
            hash_data: Perceptual hash for version tracking
        """
        instance = {
            'platform': platform,
            'timestamp': timestamp,
            'account': account or 'Unknown',
            'url': url,
            'hash': hash_data,
            'id': len(self.timeline)
        }
        
        self.timeline.append(instance)
        self.platforms.add(platform)
        
        # Track as new version if hash differs significantly
        if hash_data:
            is_new_version = True
            for version in self.versions:
                if self._hashes_similar(version['hash'], hash_data):
                    version['instances'].append(instance['id'])
                    is_new_version = False
                    break
            
            if is_new_version:
                self.versions.append({
                    'hash': hash_data,
                    'instances': [instance['id']],
                    'first_seen': timestamp
                })
    
    def _hashes_similar(self, hash1, hash2, threshold=90):
        """Check if two hashes are similar"""
        if not hash1 or not hash2:
            return False
        
        try:
            from scans.perceptual_hash import PerceptualHasher
            similarity = PerceptualHasher.similarity_score(
                hash1.get('phash', ''),
                hash2.get('phash', '')
            )
            return similarity >= threshold
        except:
            return False
    
    def get_timeline(self):
        """Get chronological timeline of content spread"""
        sorted_timeline = sorted(self.timeline, key=lambda x: x['timestamp'])
        return sorted_timeline
    
    def get_platform_distribution(self):
        """Get distribution across platforms"""
        distribution = defaultdict(int)
        for instance in self.timeline:
            distribution[instance['platform']] += 1
        return dict(distribution)
    
    def get_version_analysis(self):
        """Analyze different versions of content"""
        return {
            'total_versions': len(self.versions),
            'versions': self.versions
        }
    
    def detect_coordinated_amplification(self):
        """
        Detect potential Coordinated Inauthentic Behavior (CIB)
        based on timing and platform patterns.
        """
        if len(self.timeline) < 3:
            return {'status': 'insufficient_data', 'cib_index': 0}
            
        cib_markers = []
        score = 0.0
        
        # 1. Burst detection (Many shares in a very short time)
        sorted_events = self.get_timeline()
        first_time = datetime.fromisoformat(sorted_events[0]['timestamp'])
        last_time = datetime.fromisoformat(sorted_events[-1]['timestamp'])
        duration = (last_time - first_time).total_seconds()
        
        if duration > 0:
            shares_per_hour = len(self.timeline) / (duration / 3600)
            if shares_per_hour > 10:
                cib_markers.append(f"High-velocity burst: {shares_per_hour:.1f} shares/hr")
                score += 0.4
        
        # 2. Platform repetition
        platform_dist = self.get_platform_distribution()
        for platform, count in platform_dist.items():
            if count > 5 and len(self.timeline) / count < 2:
                cib_markers.append(f"Dominant platform saturation: {platform}")
                score += 0.3
                
        return {
            'status': 'analyzed',
            'cib_score': round(min(score, 1.0), 2),
            'markers': cib_markers,
            'verdict': 'Suspicious' if score > 0.5 else 'Natural'
        }

    def identify_influential_amplifiers(self):
        """Identify key accounts that triggered major spread"""
        if not self.timeline:
            return []
            
        # Simplified: Earliest sharers on each platform are often "Seeders"
        influencers = []
        seen_platforms = set()
        
        for event in self.get_timeline():
            if event['platform'] not in seen_platforms:
                influencers.append({
                    'account': event['account'],
                    'platform': event['platform'],
                    'role': 'Initial Seeder' if len(seen_platforms) == 0 else 'Platform Bridger',
                    'timestamp': event['timestamp']
                })
                seen_platforms.add(event['platform'])
                
        return influencers
    
    def to_dict(self):
        """Export tracking data"""
        return {
            'timeline': self.get_timeline(),
            'platforms': list(self.platforms),
            'platform_distribution': self.get_platform_distribution(),
            'version_analysis': self.get_version_analysis(),
            'amplification_analysis': self.detect_coordinated_amplification(),
            'influential_amplifiers': self.identify_influential_amplifiers(),
            'total_instances': len(self.timeline),
            'earliest': self.timeline[0]['timestamp'] if self.timeline else None,
            'latest': self.timeline[-1]['timestamp'] if self.timeline else None
        }


class PlatformAnalyzer:
    """Analyze platform-specific characteristics"""
    
    PLATFORM_SIGNATURES = {
        'Instagram': {
            'compression': 'high',
            'max_resolution': (1080, 1350),
            'strips_exif': True,
            'audio_bitrate': 128
        },
        'Twitter': {
            'compression': 'medium',
            'max_resolution': (4096, 4096),
            'strips_exif': True,
            'audio_bitrate': 128
        },
        'Facebook': {
            'compression': 'high',
            'max_resolution': (2048, 2048),
            'strips_exif': True,
            'audio_bitrate': 96
        },
        'TikTok': {
            'compression': 'medium',
            'max_resolution': (1080, 1920),
            'strips_exif': True,
            'audio_bitrate': 128,
            'watermark': True
        },
        'YouTube': {
            'compression': 'variable',
            'max_resolution': (3840, 2160),
            'strips_exif': False,
            'audio_bitrate': 256
        }
    }
    
    @staticmethod
    def detect_platform_modifications(original_hash, current_hash, platform):
        """
        Detect if content has been modified by platform processing
        
        Args:
            original_hash: Original content hash
            current_hash: Current content hash
            platform: Platform name
            
        Returns:
            dict: Analysis of modifications
        """
        from scans.perceptual_hash import PerceptualHasher
        
        similarity = PerceptualHasher.similarity_score(
            original_hash.get('phash', ''),
            current_hash.get('phash', '')
        )
        
        platform_info = PlatformAnalyzer.PLATFORM_SIGNATURES.get(platform, {})
        
        modifications = []
        
        # Check for expected platform modifications
        if similarity < 100 and similarity > 85:
            if platform_info.get('compression') == 'high':
                modifications.append(f"{platform} high compression applied")
            if platform_info.get('strips_exif'):
                modifications.append(f"{platform} EXIF data stripped")
        
        if similarity < 85:
            modifications.append("Significant modifications detected beyond platform processing")
        
        return {
            'similarity': similarity,
            'platform': platform,
            'expected_modifications': platform_info,
            'detected_modifications': modifications,
            'likely_platform_artifact': similarity > 85
        }
    
    @staticmethod
    def estimate_origin_platform(scan_data):
        """
        Estimate which platform content originated from
        
        Args:
            scan_data: Scan result data
            
        Returns:
            str: Most likely origin platform
        """
        metadata = scan_data.get('scan_metadata', {})
        
        # Check for platform-specific markers
        if 'TikTok' in str(metadata):
            return 'TikTok'
        
        # Check resolution
        # Check for watermarks
        # Check compression patterns
        
        # Default to source_platform if available
        return scan_data.get('source_platform', 'Unknown')


def track_content_propagation(scan_id, similar_scans):
    """
    Track propagation of content across multiple scans
    
    Args:
        scan_id: Primary scan ID
        similar_scans: List of similar scans (based on perceptual hash)
        
    Returns:
        dict: Propagation tracking data
    """
    tracker = PropagationTracker()
    
    for scan in similar_scans:
        tracker.add_instance(
            platform=scan.get('source_platform', 'Unknown'),
            timestamp=scan.get('created_at', datetime.now().isoformat()),
            account=scan.get('source_attribution', {}).get('shared_by'),
            url=scan.get('source_attribution', {}).get('share_link'),
            hash_data={
                'phash': scan.get('perceptual_hash_phash'),
                'dhash': scan.get('perceptual_hash_dhash'),
                'ahash': scan.get('perceptual_hash_ahash')
            }
        )
    
    return {
        'status': 'success',
        'propagation_data': tracker.to_dict(),
        'message': 'Propagation tracking complete'
    }


def generate_propagation_timeline(scan_results):
    """
    Generate a visual timeline of content spread
    
    Args:
        scan_results: List of scan results
        
    Returns:
        dict: Timeline data for frontend visualization
    """
    events = []
    
    for scan in scan_results:
        event = {
            'timestamp': scan.get('created_at'),
            'platform': scan.get('source_platform', 'Unknown'),
            'account': scan.get('source_attribution', {}).get('shared_by', 'Unknown'),
            'status': scan.get('status'),
            'ai_score': scan.get('ai_score', 0),
            'scan_id': scan.get('id')
        }
        events.append(event)
    
    # Sort by timestamp
    events.sort(key=lambda x: x['timestamp'])
    
    return {
        'events': events,
        'total_events': len(events),
        'platforms': list(set(e['platform'] for e in events)),
        'time_span': {
            'start': events[0]['timestamp'] if events else None,
            'end': events[-1]['timestamp'] if events else None
        }
    }


# ==========================================
# FORENSIC STUB FUNCTIONS (Academic Prototype)
# ==========================================

def track_propagation(content_hash):
    """
    Forensic Stub: Public-Only Propagation Tracking
    This function simulates content propagation tracking.
    Real implementation would query public APIs only (respects privacy).
    
    Args:
        content_hash: Hash of the content to track
        
    Returns:
        dict: Propagation tracking results
    """
    return {
        "content_hash": content_hash,
        "public_sources": [],
        "timeline": [],
        "status": "not_available",
        "note": "Private platform propagation cannot be accessed - only public data allowed"
    }



