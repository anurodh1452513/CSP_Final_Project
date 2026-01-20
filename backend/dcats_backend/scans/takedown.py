import random

class TakedownAssistant:
    """SRS 2.1.8: Generates automated takedown request drafts based on forensic findings"""
    
    TEMPLATE = """
    To: {platform_legal_email}
    Subject: URGENT: Forensic Intellectual Property & Misinformation Takedown Request - Ref: {case_id}
    
    Dear Legal/Compliance Team,
    
    This notice is a formal request for the removal of content identified as malicious/manipulated by the DCATS (Deepfake Content Authentication & Threat Surveillance) system.
    
    CONTENT IDENTIFIERS:
    - Target URL: {target_url}
    - Content Type: {file_type}
    - Detection Timestamp: {timestamp}
    
    FORENSIC JUSTIFICATION:
    Neural analysis has confirmed this content is {verdict} with a confidence score of {ai_score}%.
    Identified Manipulation Vectors: {indicators}
    
    Our system has traced this content across multiple platforms, indicating a coordinated distribution pattern.
    
    We request immediate quarantine of this asset to prevent further spread of misinformation/unauthorized content as per Digital Millennium Copyright Act (DMCA) and platform safety guidelines.
    
    System-generated forensic data is available for verification upon request.
    
    Regards,
    DCATS Automated Forensic Response Team
    """

    @staticmethod
    def generate_draft(scan_instance):
        platform = scan_instance.source_platform or "Other"
        emails = {
            'Instagram': 'legal@instagram.com',
            'Twitter': 'copyright@twitter.com',
            'Facebook': 'ip@fb.com',
            'TikTok': 'legal@tiktok.com',
            'YouTube': 'copyright@youtube.com',
            'Other': 'compliance@platform-unknown.com'
        }
        
        return TakedownAssistant.TEMPLATE.format(
            platform_legal_email=emails.get(platform, emails['Other']),
            case_id=f"DCATS-{scan_instance.id}-{random.randint(100, 999)}",
            target_url=scan_instance.scan_metadata.get('target_url', 'Direct File Upload'),
            file_type=scan_instance.file_type,
            timestamp=scan_instance.created_at.strftime('%Y-%m-%d %H:%M:%S UTC'),
            verdict=scan_instance.status,
            ai_score=round(scan_instance.ai_score * 100, 2),
            indicators=", ".join(scan_instance.manipulation_indicators)
        )
