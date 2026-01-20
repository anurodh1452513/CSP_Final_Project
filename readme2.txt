Appendix A: System Architecture Diagram
This appendix presents the high-level system architecture of the DCATS (Digital Content Authentication and Tracking System) platform. The system follows a secure, layered, and modular design tailored for digital forensics and OSINT (Open Source Intelligence).

The architecture consists of a React-based frontend, a Django REST Framework backend, a comprehensive Forensic/OSINT service layer, and a PostgreSQL database. All components are designed for high-integrity audit logging and secure forensic asset handling.

1. High-Level System Architecture
DCATS follows a multi-tier enterprise architecture:
•	Frontend Layer: React.js application with Tailwind CSS and Premium Intel Theme.
•	Application Layer: Django REST Framework (DRF) handling Auth, Scans, and Case Management.
•	Forensic Logic Layer: Specialized services for AI detection (ELA, Noise patterns), Metadata extraction (ExifTool), and OSINT (WHOIS, Shodan).
•	Persistence Layer: PostgreSQL for relational data; Encrypted Evidence Vault for forensic assets.
•	Blockchain-style Logging: System logs secured with hash chaining for forensic integrity.

1.1 High-Level Architecture Diagram
┌───────────────────────────┐
│     Investigator Browser   │
│   (React / Intel Theme)    │
└─────────────┬─────────────┘
              │ HTTPS / JWT
              ▼
┌───────────────────────────┐
│      API Gateway (DRF)     │
│ (Auth, Users, Permissions) │
└─────────────┬─────────────┘
              │ 
      ┌───────┴───────────────────────┐
      │                               │
      ▼                               ▼
┌───────────────────────┐     ┌───────────────────────┐
│     Case Management   │     │    Forensic Engine    │
│ (Investigations, Notes)│     │ (Scan Orchestrator)   │
└───────────┬───────────┘     └───────────┬───────────┘
            │                             │
            ▼                             ▼
┌───────────────────────┐     ┌───────────────────────┐
│   Persistence Layer   │     │   OSINT & AI Services │
│ (PostgreSQL, Redis)   │     │ (Exif, ELA, Shodan)   │
└───────────────────────┘     └───────────────────────┘

2. Component-Wise Explanation
2.1 Frontend (Client Layer)
Responsibilities:
•	Secure Login & 2FA Enforcement
•	Dashboard Intel View (Real-time charts)
•	Forensic Scan submission (File/URL)
•	Case linking & Evidence management

2.2 Backend Application Layer
Core Modules:
•	User Management (Role-Based Access Control)
•	Scan Controller (Forensic Pipeline orchestration)
•	Case Management System (Investigative workflows)
•	Report Generator (Automated forensic dossiers)

2.3 Forensic Integrity System
DCATS implements a hash-chaining mechanism for all system logs (SystemLog model), ensuring that logs cannot be tampered with without breaking the chain, satisfying chain-of-custody requirements.

2.4 AI & Neural Forensics
Each scan undergoes multi-factor analysis:
•	Error Level Analysis (ELA) for image manipulation.
•	Noise Pattern Analysis for generative AI detection.
•	Metadata Consistency Checks.

--------------------------------------------------------------------------------

Appendix B: Database Schema
The DCATS database uses a relational schema designed for security, integrity, and scalability.

1. Entity Relationship Overview
Users (id) 1 ── < n Scans (user_id)
Users (id) 1 ── < n Cases (investigator_id)
Scans (id) n ── m Cases (linked_scans)
Scans (id) 1 ── 1 Reports (scan_id)

2. Table Descriptions

2.1 users Table
Field Name	Data Type	Description
id	INT (PK)	Unique user identifier
username	VARCHAR(150)	Login username (email-based)
role	VARCHAR(20)	ADMIN, INVESTIGATOR, USER
two_factor_enabled	BOOLEAN	Global 2FA flag
two_factor_secret	VARCHAR(32)	TOTP secret key

2.2 scans Table
Field Name	Data Type	Description
id	INT (PK)	Scan identifier
user_id	INT (FK)	Reference to users.id
scan_title	VARCHAR(255)	Descriptive title
status	VARCHAR(20)	AUTHENTIC, SUSPICIOUS, FAKE, PENDING
ai_score	FLOAT	Confidence level of AI generation/tampering
scan_metadata	JSONB	extracted EXIF and system metadata
result	JSONB	Full diagnostic tool output

2.3 cases Table
Field Name	Data Type	Description
id	INT (PK)	Case ID
title	VARCHAR(200)	Case title
status	VARCHAR(20)	OPEN, IN_PROGRESS, CLOSED, ARCHIVED
priority	VARCHAR(10)	LOW, MEDIUM, HIGH, CRITICAL
investigator_id	INT (FK)	Assigned user

2.4 reports Table
Stores the finalized forensic outcome of a scan.
Field Name	Data Type	Description
id	INT (PK)	Report ID
scan_id	INT (FK)	Linked scan (One-to-One)
content	TEXT	Dossier summary / analysis text

2.5 system_logs Table
Field Name	Data Type	Description
id	INT (PK)	Log ID
action	VARCHAR(255)	System action (e.g., Scan Started)
current_hash	VARCHAR(64)	SHA-256 of current entry + previous_hash
previous_hash	VARCHAR(64)	Pointer to previous entry's hash

--------------------------------------------------------------------------------

Appendix C: Key Code Snippets

1. Forensic Pipeline (Scan Execution)
Snippet showing how DCATS orchestrates multiple scanners:

def run_forensics(self, instance, scan_type, scan_url=None):
    # Phase 1: Structural Metadata (ExifTool)
    results['tool_exif'] = ExifToolService.analyze(file_path)
    
    # Phase 2: Neural Generation Analysis (AI Engine)
    results['tool_ai_detection'] = AIDetectionService.analyze(file_path)
    
    # Phase 3: Platform Tracing & Provenance
    results['tool_platform_tracing'] = SocialFootprintService.trace(file_path)
    
    # Phase 4: Integrity Check
    phash_result = PerceptualHashService.analyze(file_path)
    
    # Verdict Decision Logic
    if ai_score >= 0.55:
        verdict = 'FAKE'
    elif ai_score >= 0.25:
        verdict = 'SUSPICIOUS'

2. Secure Audit Logging (Hash Chaining)
def save(self, *args, **kwargs):
    if not self.previous_hash:
        last_log = SystemLog.objects.order_by('-id').first()
        self.previous_hash = last_log.current_hash if last_log else "0" * 64
        
    log_content = f"{self.action}{self.details}{self.timestamp}{self.previous_hash}"
    self.current_hash = hashlib.sha256(log_content.encode()).hexdigest()
    super().save(*args, **kwargs)

3. 2FA Setup Flow (TOTP Generation)
@action(detail=False, methods=['post'], url_path='setup-2fa')
def setup_2fa(self, request):
    user = request.user
    user.two_factor_secret = pyotp.random_base32()
    user.save()
    totp = pyotp.TOTP(user.two_factor_secret)
    provisioning_url = totp.provisioning_uri(name=user.email, issuer_name="DCATS Intel")
    # ... handles QR code generation ...

--------------------------------------------------------------------------------

Appendix D: Sample Scan Outputs

1. Authentic Content Output
Result: AUTHENTIC
Metadata: Valid camera (iPhone 13), GPS included.
ELA Analysis: No pixel inconsistencies detected.
Source: Physical device attribution confirmed.

2. Deepfake / Generated Image
Result: FAKE
AI Score: 0.94 (94%)
Indicators: 
 - "Noise pattern matches generative model signatures."
 - "Anomalous facial edge artifacts identified."
 - "No valid EXIF camera metadata present."

3. Suspicious News URL
Result: SUSPICIOUS
Status: Domain identifies as neutral, but content analysis flags clickbait markers (score: 0.78).
VirusTotal: 0/94 engines flag as malicious.
Conclusion: Potential disinformation; requires investigator review.

--------------------------------------------------------------------------------

Appendix E: User Interface Screenshots

E.1 Secure Login Portal
Displays the dark-themed login interface with separate entry points for Users and Investigators. Shows the 2FA OTP prompt that appears post-credential verification.

E.2 Dashboard Overview (Investigation Hub)
Presents the high-level metrics: Total Scans, Active Cases, and Risk Distribution. Charts show monthly trends of "Authentic vs Fake" content identified.

E.3 Forensic Analysis View
Visual representation of error level analysis (ELA) filters and raw metadata tables. Shows the progress bar and real-time tool logs during active scans.

E.4 Case Management Workspace
The list of active investigations, showing priority tags (Critical/High), investigator assignments, and a list of linked evidence (scans).

--------------------------------------------------------------------------------

Appendix F: Ethical Use Declaration
The DCATS platform is developed strictly for lawful digital forensic investigations, OSINT research, and defensive cybersecurity operations. 

1. Guidelines:
•	Authorized Use Only: Investigators must have legal standing to analyze assets.
•	Privacy compliance: System avoids storage of PII unless forensic relevance is established.
•	Transparency: All findings are presented with confidence scores to prevent absolute bias.

--------------------------------------------------------------------------------

Appendix G: Project Management Artefacts

1. TBS (Task Breakdown Structure)
- Phase 1: Requirement Analysis & DB Schema Design (Completed)
- Phase 2: Core Backend (Auth/Scans/Logs) (Completed)
- Phase 3: Forensic Service Integration (ELA/Exif/AI) (Completed)
- Phase 4: UI Development (Premium React Layout) (Completed)
- Phase 5: Testing & Forensic Pipeline Validation (Completed)

2. Risk Management
- API Rate Limiting: Mitigated via caching and local fallback tools (ExifTool/FFprobe).
- Integrity Loss: Mitigated via SHA-256 hash chaining.
- False Positives: Mitigated via multi-factor weighting in AI scores.

--------------------------------------------------------------------------------
End of README2_DCATS.txt
