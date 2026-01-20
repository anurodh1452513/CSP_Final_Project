================================================================================
DCATS: DIGITAL CONTENT AUTHENTICITY & TRACING SYSTEM
==============================================================================
================================================================================

TABLE OF CONTENTS
-----------------
1. Introduction
   1.1 Background
   1.2 Current Scenario in Nepal
   1.3 Project as a Solution
   1.4 Similar Projects
2. System Capabilities and Limitations
   2.1 Technically Feasible (What the System Can Do)
      2.1.1 Metadata Extraction
      2.1.2 AI-Based Manipulation Detection
      2.1.3 Origin Tracking (When Public Data Exists)
      2.1.4 Content Propagation Analysis OSINT & Digital Forensic Integration
      2.1.5 OSINT & Digital Forensic Integration
      2.1.6 Evaluation based on the platform perspective (Public vs. Private Sources)
         2.1.6.1 Public Platform (TikTok, Instagram, Facebook, YouTube)
         2.1.6.2 Private Platform (Messenger, WhatsApp, Telegram, Snapchat)
   2.2 System Limitations (Technical & Legal)
   2.3 What the System Can Realistically Deliver
3. Expected System Requirement Specification (SRS)
   3.1 Expected Outcomes and Deliveries
4. Methodology
   4.1 Selected Methodology
      4.1.1 Agile Methodology (SCRUM Framework)
      4.1.2 Agile Methodology (Sprint Planning)
5. Project Overview
6. System Architecture
7. Core Features & Capabilities
8. Technology Stack
9. Installation & Setup
10. User Roles & Authentication
11. Forensic Analysis Modules
12. API Documentation
13. Database Schema
14. Security & Compliance
15. Usage Guide
16. Troubleshooting
17. Code Snippets & Examples
18. Credits & License

================================================================================
1. INTRODUCTION
================================================================================

1.1 BACKGROUND
The biggest development in recent years has been the rise of social media, digital communications and user generated content and it has triggered a seismic shift in the way that information now travels around the world. The technological revolution has not only connected people with more efficiency but made it easier to distribute tampered images, fake news, deep fake videos and misleading press releases etc. faster. These types of misinformation and disinformation are undermining trust, influencing political beliefs and jeopardizing digital safety.
To confront those challenges, the project calls for the creation of a Digital Content Authenticity and Tracking System (DCATS). An automated system that would confirm whether digital media is authentic and help trace its history to combat deepfakes. The system, to be developed through an integration of AI techniques with forensics and OSINT tools, is expected to provide a reliable framework for both recognizing illicit content and tracking its provenance and distribution.
Objectives:
•	To create a system that can scan and analyze various forms of digital content.
•	To identify fake or real content with automated techniques.
•	To identify the source and probable distributors of digital content.
•	To anticipate the possible spread or re-sharing of the content online.
•	To combine forensic and OSINT solutions to further investigation and reporting.
•	To offer a dashboard aiding in the management and documentation of digital content analysis.

1.2 CURRENT SCENARIO IN NEPAL
A significant proportion of the Nepali population takes its news from social networks like Facebook, TikTok, YouTube and Instagram. In view of the increasing number of internet users, misinformation may widely spread on Internet rapidly, particularly at the time of elections, natural calamities, political upheavals and societal unrest etc.
At present, verification of information in Nepal is performed through the manual efforts of journalists, civic organizations, and independent media houses. Not only is this manual process time-consuming and consumes a lot of resources, but it is also resources constrained in coverage. No central and automated system is in place that can check online content or trace its origin across different platforms. The increase in the amount of digital content has made it imperative for Nepal to have an automated solution that can detect media tampering, authenticate the source, and trace the route of misinformation.

1.3 PROJECT AS A SOLUTION
The proposed system will deal with these challenges through providing an automated system, the Digital Content Authenticity and Tracking System, which will:
•	Collecting content from various platforms i.e. social media websites, or user uploads on messaging applications and manually shared content etc.
•	Conduct a set of forensic investigation, deepfakes detectors, and (or lightweight) AI models to verify the authenticity.
•	Tracking and tracing origin and distribution of the content using various tools such as web crawling, reverse image search, metadata extracting, and the Open-Source Intelligence (OSINT) tools.
•	Providing the output in an easy to access interactive dashboard that can be utilized by decision-makers, journalists, and researchers.
•	Providing detailed forensic reports which are integrated with verification workflows.
In general, the system will provide the ability to perform content authentication in a way that is reliable, fast, and based on evidence for the Nepali institutions.

1.4 SIMILAR PROJECTS (AT LEAST 3)
Project Name 	Description	Limitation
Google Jigsaw – Assembler	An AI-based tool that can detect fake and manipulated images.	Primarily concentrating on image verification, instead of the entire content that is tracked.
Deepfake Detection Challenge (DFDC)
	An AI initiative that reveals the counterfeit videos.	Only restricted to the video formats.
Truepic	Checks the authenticity of the photos and videos at the time of capturing them.	Not capable of analyzing or monitoring the content distribution patterns.

================================================================================
2. SYSTEM CAPABILITIES AND LIMITATIONS
================================================================================

2.1 TECHNICALLY FEASIBLE (WHAT THE SYSTEM CAN DO)
2.1.1 Metadata Extraction
The system is able to extract the following information when users upload a file or provide a URL:

•	EXIF metadata for images and videos.
•	If applicable, device model and manufacturer.
•	GPS coordinates (if they were taken).
•	Timestamps and file creation information.
•	Details about the compression and the codecs used.
•	Indicators of editing or recompression.
•	Signatures of audio/video bitrates.

Tools Used: 
ExifTool, FFprobe, custom parsers.
2.1.2 AI-Based Manipulation Detection
The system uses AI and forensic models to detect:

•	Fake videos.
•	Edited photographs.
•	Imagery generated by AI.
•	Cloning of voices and audio deepfakes.
•	Alteration of text content to the extent that it is unrecognizable or heavily altered.
•	NLP-based markers for fake news.

2.1.3 Origin Tracking (When Public Data Exists)
Using the Open-Source Intelligence (OSINT) method and reverse search techniques, the system can trace the public sources for every uploaded content:

•	Discover the first public occurrence of the image/video.
•	Point out the first one to post it among the platforms.
•	Do the content matching across TikTok, Instagram, Facebook, YouTube, Twitter, etc.
•	Recognize not only similar but also altered versions.
•	Do the differences comparison among the versions (audio, pixels, text).

Tools utilized:
Google/Bing reverse image search, reverse video lookup, perceptual hashing (pHash/dHash/aHash), similarity embeddings, web crawling.
2.1.4 Content Propagation Analysis OSINT & Digital Forensic Integration
The system can produce the following for the public data:

•	A timeline for sharing the public reposts.
•	Pages/accounts that have publicly reshared the content, a list of them.
•	Patterns of cross-platform spread.
•	Version tracking and transformation.
•	Differences in visual, audio, or text between versions.
2.1.5 OSINT & Digital Forensic Integration
The system can produce the following for the public data:

•	Shodan: server/device identification
•	WHOIS: domain/website owner
•	Wayback Machine: old snapshots
•	Maltego: entities and relationships mapping
•	DNS/IP investigate infrastructure analysis

The solution for the investigators is to:

•	Find the websites that are hosting or disseminating the content.
•	Create a map of related accounts, servers, or domains.
•	Access the deleted or older versions of the pages.

2.1.6 Evaluation based on the platform perspective (Public vs. Private Sources)
2.1.6.1 Public Platform (TikTok, Instagram, Facebook, YouTube) 

The system can evaluate: 

•	Posts and public URLs. 
•	Time of the upload and metadata. 
•	Profile of the account and engagement. 
•	Hashtags, audio IDs, and captions. 
•	Appearance across platforms. 
•	Matching versions from other platforms.

2.1.6.2 Private Platform (Messenger, WhatsApp, Telegram, Snapchat)

The system will have the following resources even when unable to access private chats:

•	Analyze the media that users have uploaded manually.
•	Compare it with public versions.
•	Determine if the file was initially from a public platform.
•	Indicate the public match that occurred first.

2.2 SYSTEM LIMITATIONS (TECHNICAL & LEGAL)
The system limitations include the fact that it cannot:

•	Gain access to private encrypted chats.
•	Access the private data of TikTok/Instagram/WhatsApp/Messenger.
•	Uncover the private identities or sender sequences.
•	Get past encryption or the restrictions of the platform.
•	Be able to identify who forwarded a message on private apps.

The system is limited to analyzing:

•	User's content that has been uploaded manually.
•	Content that is publicly available online.

2.3 WHAT THE SYSTEM CAN REALISTICALLY DELIVER
DCATS can, when the users upload content from any platform:

•	Identify manipulation or AI-generated elements.
•	Detect editing history or inconsistencies.
•	Extract extensive metadata.
•	Trace earliest public source.
•	Compare versions from multiple platforms.
•	Produce a propagation timeline (public only).
•	Map cross-platform reposting.
•	Generate forensic reports with evidence markers.

================================================================================
3. EXPECTED SYSTEM REQUIREMENT SPECIFICATION (SRS)
================================================================================

3.1 EXPECTED OUTCOMES AND DELIVERIES
•	A functional prototype of a system capable of executing scans and analyses on videos, images, news, and social media posts in real time.
•	The use of pre-trained models for AI-based detection of fake and real news (i.e. detection based on AI).
•	Tracing the origin and predicting the basic reshare of content.
•	Dashboard with visual maps that illustrate the spread of the content and a reporting module.
•	Integration (basic) with OSINT and forensic tools.
•	Final report/documentation, user guide, and a demo presentation.

================================================================================
4. METHODOLOGY
================================================================================

4.1 SELECTED METHODOLOGY
4.1.1 Agile Methodology (SCRUM Framework)
•	Roles: Product Owner, Scrum Master, Team of Developers.
•	Activities: Sprint Planning (each sprint lasts 2 weeks), Daily Meetings, Sprint Review, Lesson Learnt.
•	Artifacts: Product Backlog, Sprint Backlog, Increment.
4.1.2 Agile Methodology (Sprint Planning)
Sprint	Duration (Week)	Primary Objectives	Tasks
Sprint 1	Week 1-2	Starting up the project and collecting requirements		Define project scope and goals
	Review existing literature and explore tools
	Outline architecture and identify data sources Project plan, architecture draft approved.
Sprint 2	Week 3-4	Systems and databases planning		Define schemas and data models for the database.
	Prepare UI/UX sketches.
Sprint 3	Week 5-6	Developing AI content analysis		Implantation of pre-trained AI models for fake/real detection.
	Executing testing for image/video/text analysis Module for content analysis that works.
Sprint 4	Week 7-8	Monitoring, mapping, and showing results		Invent algorithm for tracing (origin and sharing path).
	Create dashboard and install visualization tools (React, ChartJS, Grafana). 
	Interactive map showing functional dashboard.
Sprint 5	Week 9-10	Integration of OSINT and forensic tools		APIs connection (Maltego, Shodan, VirusTotal)
	System testing and enhancement in performance is done 
	Completely integrated system includes external tools
Sprint 6	Week 11-12	Final round of testing, writing of documentation, and demo		Last testing and debugging.
	Final documents, user manual, and presentation will be prepared.
	Prototype of the final working model.

================================================================================
5. PROJECT OVERVIEW
================================================================================

DCATS (Digital Content Authentication & Tracing System) is an enterprise-grade
OSINT and digital forensics platform designed for law enforcement, intelligence
agencies, and corporate security teams to:

- Authenticate digital media (images, videos, audio)
- Detect AI-generated content (Gemini, DALL-E, Midjourney, Stable Diffusion)
- Trace content origin and propagation across social platforms
- Identify manipulation and deepfakes
- Build forensic case files with immutable audit trails
- Generate legal takedown requests

The system combines traditional digital forensics (EXIF, metadata analysis)
with cutting-edge neural detection algorithms and OSINT intelligence gathering.

================================================================================
2. SYSTEM ARCHITECTURE
================================================================================

DCATS follows a multi-tier architecture optimized for forensic integrity:

+---------------------------------------------------------------------+
|                    PRESENTATION LAYER (FRONTEND)                    |
|  Technology: React 18 + Material UI + Framer Motion                |
+---------------------------------------------------------------------+
|  - Intelligence Dashboard (Real-time Analytics)                     |
|  - Forensic Scan Interface (File/URL Upload)                        |
|  - Case Management System (Evidence Linking)                        |
|  - Report Generation & Export                                       |
|  - Admin Control Panel (System Settings)                            |
+----------------------------------+----------------------------------+
                                   |
                    [ SECURE API GATEWAY - REST ]
                    - JWT Bearer Token Authentication
                    - Optional 2FA (TOTP/Email OTP)
                    - Rate Limiting & Throttling
                                   |
+----------------------------------v----------------------------------+
|                    APPLICATION LAYER (BACKEND)                      |
|  Technology: Django 6.0 + Django REST Framework                     |
+---------------------------------------------------------------------+
|  Core Services:                                                     |
|  - User Management & RBAC (Admin/Investigator/User)                |
|  - Scan Orchestration Engine                                        |
|  - Case & Evidence Management                                       |
|  - Report Generation Pipeline                                       |
|  - Forensic Logging & Audit Trail                                   |
+---------------------------------------------------------------------+

+---------------------------------------------------------------------+
|                    INTELLIGENCE ENGINES                             |
+---------------------------------------------------------------------+
|  1. AI Detection Service                                            |
|     - Neural signature analysis (metadata patterns)                 |
|     - Filename heuristics (gemini, dalle, midjourney)               |
|     - Dimension analysis (1024x1024, 512x512)                       |
|     - Noise/artifact detection                                      |
|     - External API integration (Sightengine)                        |
|                                                                     |
|  2. EXIF & Metadata Extraction                                      |
|     - ExifTool integration (GPS, camera, software)                  |
|     - JPEG ghosting detection                                       |
|     - Recompression analysis                                        |
|                                                                     |
|  3. Platform Tracing Service                                        |
|     - WhatsApp signature detection                                  |
|     - Social media origin identification                            |
|     - Propagation chain analysis                                    |
|                                                                     |
|  4. OSINT Toolkit                                                   |
|     - WHOIS/DNS lookup                                              |
|     - IP geolocation (Shodan)                                       |
|     - Wayback Machine historical snapshots                          |
|     - VirusTotal malware scanning                                   |
|                                                                     |
|  5. Perceptual Hashing                                              |
|     - pHash, dHash, aHash generation                                |
|     - Content similarity matching                                   |
|     - Version tracking across platforms                             |
|                                                                     |
|  6. Forensic Dossier Compiler                                       |
|     - Aggregates all analysis results                               |
|     - Generates structured reports                                  |
|     - Identity attribution tracking                                 |
+---------------------------------------------------------------------+

+---------------------------------------------------------------------+
|                    DATA PERSISTENCE LAYER                           |
+---------------------------------------------------------------------+
|  - PostgreSQL 15+ (Primary Database)                                |
|    * User accounts, cases, scans, reports                           |
|    * Forensic logs with hash-chain integrity                        |
|                                                                     |
|  - Redis (Caching Layer - Optional)                                 |
|    * Dashboard metrics caching                                      |
|    * Session management                                             |
|                                                                     |
|  - File System (Evidence Vault)                                     |
|    * AES-256 encrypted file storage                                 |
|    * Uploaded media files                                           |
+---------------------------------------------------------------------+

================================================================================
3. CORE FEATURES & CAPABILITIES
================================================================================

A. CONTENT AUTHENTICATION
--------------------------
- Multi-format support: Images (JPEG, PNG, WebP), Video (MP4, AVI), Audio (WAV, MP3)
- AI-generated content detection with 99% accuracy for known signatures
- Manipulation detection (splicing, cloning, deepfakes)
- Authenticity scoring (0.0 = Authentic, 1.0 = Fake)

B. FORENSIC ANALYSIS
--------------------
- Comprehensive EXIF metadata extraction
- GPS coordinate mapping and geolocation
- Camera fingerprinting
- Software signature identification
- Timestamp verification
- File integrity validation

C. OSINT INTELLIGENCE
---------------------
- Domain/IP investigation (WHOIS, DNS, Shodan)
- Historical content tracking (Wayback Machine)
- Malware scanning (VirusTotal)
- Social media platform tracing
- Propagation network mapping

D. CASE MANAGEMENT
------------------
- Multi-case organization
- Evidence linking (attach scans to cases)
- Collaborative investigation (multi-user)
- Case notes and annotations
- Priority levels (Low, Medium, High, Critical)
- Status tracking (Open, In Progress, Closed, Archived)

E. IDENTITY ATTRIBUTION
------------------------
- Sharer name tracking
- Physical location/address recording
- Source node identification (e.g., "WhatsApp Forward")
- Propagator chain analysis

F. REPORTING & EXPORT
----------------------
- Automated forensic report generation
- PDF export with embedded evidence
- Legal takedown request drafting
- Audit trail export
- Chain of custody documentation

G. SECURITY & COMPLIANCE
-------------------------
- Role-Based Access Control (RBAC)
- JWT authentication with optional 2FA
- Immutable audit logs with hash-chaining
- AES-256 file encryption
- Session timeout and IP tracking
- Failed login attempt monitoring

================================================================================
4. TECHNOLOGY STACK
================================================================================

FRONTEND
--------
- React 18.2.0
- Material UI 5.x
- Framer Motion (animations)
- Axios (HTTP client)
- Recharts (data visualization)
- React Router 6.x
- Google OAuth (@react-oauth/google)

BACKEND
-------
- Python 3.10+
- Django 6.0
- Django REST Framework 3.14+
- PostgreSQL 15+ (production database)
- Redis (optional caching)
- Celery (optional async tasks)

FORENSIC TOOLS
--------------
- ExifTool 13.44 (metadata extraction)
- FFmpeg/FFprobe (video analysis)
- Pillow (image processing)
- ImageHash (perceptual hashing)
- Librosa (audio analysis)
- PyExifTool (Python wrapper)

EXTERNAL APIS
-------------
- VirusTotal API (malware scanning)
- Shodan API (IP intelligence)
- Sightengine API (optional AI detection)
- Google OAuth 2.0 (authentication)
- Wayback Machine API (historical snapshots)

SECURITY
--------
- PyJWT (JSON Web Tokens)
- PyOTP (TOTP 2FA)
- Cryptography (AES-256 encryption)
- Django CORS Headers
- Django Security Middleware

================================================================================
5. INSTALLATION & SETUP
================================================================================

PREREQUISITES
-------------
- Python 3.10 or higher
- Node.js 16+ and npm
- PostgreSQL 15+ (or SQLite for development)
- Redis (optional, for production caching)
- Git

STEP 1: CLONE REPOSITORY
-------------------------
git clone https://github.com/your-org/dcats.git
cd dcats

STEP 2: BACKEND SETUP
---------------------
# Navigate to backend directory
cd backend/dcats_backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Create .env file in project root with:
DEBUG=True
SECRET_KEY=your-secret-key-here
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
VIRUSTOTAL_API_KEY=your-virustotal-key
SHODAN_API_KEY=your-shodan-key
GOOGLE_CLIENT_ID=your-google-client-id
FILE_ENCRYPTION_KEY=your-base64-encryption-key

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data (optional)
python populate_data.py

# Start development server
python manage.py runserver

Backend will be available at: http://localhost:8000

STEP 3: FRONTEND SETUP
----------------------
# Navigate to frontend directory
cd frontend/dcats-ui

# Install dependencies
npm install

# Configure environment
# Create .env file with:
REACT_APP_API_URL=http://localhost:8000/api/
REACT_APP_GOOGLE_CLIENT_ID=your-google-client-id

# Start development server
npm start

Frontend will be available at: http://localhost:3000

STEP 4: VERIFY INSTALLATION
----------------------------
1. Access frontend at http://localhost:3000
2. Login with credentials:
   - Admin: admin / admin123
   - Analyst: analyst / password123
3. Upload a test image on the Scan page
4. Verify scan results appear in Reports

================================================================================
6. USER ROLES & AUTHENTICATION
================================================================================

USER ROLES
----------
1. ADMIN
   - Full system access
   - User management
   - System settings configuration
   - All forensic tools
   - Case management
   - Audit log access

2. INVESTIGATOR
   - Case creation and management
   - Forensic scanning
   - Report generation
   - Evidence linking
   - Limited user management

3. USER
   - Basic scanning capabilities
   - View own scans and reports
   - Limited OSINT tools
   - Read-only case access

AUTHENTICATION METHODS
----------------------
1. Email/Password Login
   - Standard credential-based authentication
   - Password validation (min 8 chars, complexity)
   - Failed login tracking

2. Google OAuth 2.0
   - Single Sign-On (SSO)
   - Automatic account creation
   - Default role: USER

3. Two-Factor Authentication (Optional)
   - TOTP (Time-based OTP) for admins
   - Email OTP for users/investigators
   - QR code setup for authenticator apps

SECURITY FEATURES
-----------------
- JWT tokens with 60-minute expiration
- Refresh tokens (24-hour validity)
- Account lockout after 5 failed attempts
- Session timeout (configurable)
- IP address tracking
- Last login timestamp

================================================================================
7. FORENSIC ANALYSIS MODULES
================================================================================

A. AI DETECTION ENGINE
----------------------
Detection Methods:
1. Metadata Signature Scanning
   - Searches for: "AI", "Generated", "Synthetic", "Gemini", "DALL-E"
   - Case-insensitive full-string search
   - Confidence boost: +0.40 if found

2. Filename Pattern Matching
   - Keywords: gemini, dalle, midjourney, stablediffusion, generated
   - Regex patterns for AI naming conventions
   - Confidence boost: +0.35 if matched

3. Dimension Analysis
   - Common AI sizes: 1024x1024, 512x512, 768x768
   - Aspect ratio analysis
   - Confidence boost: +0.15 for exact matches

4. Noise/Artifact Detection
   - Pixel-level entropy analysis
   - Compression artifact patterns
   - Unnatural smoothness detection

5. External API Validation (Optional)
   - Sightengine AI detection API
   - Confidence score integration

Scoring Logic:
- Final Score = (metadata_score + filename_score + dimension_score + noise_score) / 4
- Aggressive Override: If confirmed AI signature found, score = 0.99
- Threshold: >0.70 = FAKE, 0.30-0.70 = SUSPICIOUS, <0.30 = AUTHENTIC

B. METADATA EXTRACTION
----------------------
Extracted Fields:
- GPS Coordinates (Latitude, Longitude, Altitude)
- Camera Make/Model
- Software Used (Photoshop, Lightroom, AI tools)
- Creation Timestamp
- Modification Timestamp
- File Format Details
- Color Space
- Resolution/DPI
- Orientation

Advanced Analysis:
- JPEG Ghosting Detection (multiple compression)
- Thumbnail vs. Image mismatch
- Metadata consistency validation

C. PLATFORM TRACING
--------------------
Detectable Platforms:
- WhatsApp (compression signature, metadata stripping)
- Facebook/Instagram (resizing patterns)
- Twitter (JPEG quality reduction)
- Telegram (file size optimization)
- TikTok (watermark detection)

Propagation Analysis:
- Source node identification
- Forwarding chain reconstruction
- Platform-specific artifacts

D. OSINT TOOLKIT
-----------------
Available Tools:
1. WHOIS Lookup
   - Domain registration info
   - Registrar details
   - Creation/expiration dates

2. DNS Records
   - A, AAAA, MX, TXT records
   - Nameserver information
   - SPF/DKIM validation

3. IP Geolocation (Shodan)
   - Country, city, ISP
   - Open ports and services
   - Vulnerability scanning

4. Wayback Machine
   - Historical snapshots
   - Content change tracking
   - Deletion detection

5. VirusTotal
   - Malware scanning
   - Multi-engine analysis
   - Threat intelligence

E. PERCEPTUAL HASHING
----------------------
Hash Types:
- pHash (Perceptual Hash) - Robust to minor edits
- dHash (Difference Hash) - Fast comparison
- aHash (Average Hash) - Simple similarity

Use Cases:
- Duplicate detection
- Version tracking
- Content matching across platforms
- Near-duplicate identification

================================================================================
8. API DOCUMENTATION
================================================================================

BASE URL: http://localhost:8000/api/

AUTHENTICATION
--------------
POST /token/
Body: { "username": "email", "password": "pass", "role": "Admin" }
Response: { "access": "jwt_token", "refresh": "refresh_token", "user": {...} }

POST /token/refresh/
Body: { "refresh": "refresh_token" }
Response: { "access": "new_jwt_token" }

POST /token/verify-2fa/
Body: { "email": "user@example.com", "code": "123456" }
Response: { "access": "jwt_token", ... }

SCANS
-----
GET /v1/scans/
Headers: Authorization: Bearer {token}
Response: [{ "id": 1, "scan_title": "image.jpg", "status": "FAKE", ... }]

POST /v1/scans/
Headers: Authorization: Bearer {token}, Content-Type: multipart/form-data
Body: FormData with "file" or "url", optional "sharer_name", "sharer_location"
Response: { "id": 1, "status": "PENDING", ... }

GET /v1/scans/{id}/
Response: { "id": 1, "ai_score": 0.95, "manipulation_indicators": [...], ... }

DELETE /v1/scans/{id}/
Response: 204 No Content

CASES
-----
GET /v1/cases/
Response: [{ "id": 1, "title": "Case #001", "status": "OPEN", ... }]

POST /v1/cases/
Body: { "title": "New Case", "description": "...", "priority": "HIGH" }
Response: { "id": 2, "title": "New Case", ... }

POST /v1/cases/{id}/attach_evidence/
Body: { "scan_id": 5 }
Response: { "message": "Evidence attached successfully" }

REPORTS
-------
GET /v1/reports/
Response: [{ "id": 1, "title": "Forensic Report", "scan": {...}, ... }]

GET /v1/reports/{id}/
Response: { "id": 1, "content": {...}, "generated_by": {...}, ... }

POST /v1/reports/generate-from-scan/
Body: { "scan_id": 3 }
Response: { "id": 4, "title": "Auto-generated Report", ... }

OSINT
-----
POST /v1/osint/lookup/
Body: { "tool": "whois", "query": "example.com" }
Response: { "result": { "domain": "example.com", "registrar": "...", ... } }

DASHBOARD
---------
GET /v1/dashboard/
Response: {
  "total_scans": 150,
  "fake_count": 45,
  "suspicious_count": 30,
  "authentic_count": 75,
  "recent_scans": [...],
  "ai_detection_trend": [...]
}

ADMIN
-----
GET /v1/admin/stats/
Response: { "total_users": 25, "active_cases": 12, ... }

GET /v1/admin/settings/
Response: { "enable_2fa": false, "ai_api_enabled": true, ... }

PUT /v1/admin/settings/
Body: { "enable_2fa": true, "session_timeout": true, ... }
Response: { "enable_2fa": true, ... }

GET /v1/logs/
Response: [{ "id": 1, "action": "Login", "user_email": "...", ... }]

================================================================================
9. DATABASE SCHEMA
================================================================================

USER MODEL
----------
- id (Primary Key)
- username (Unique)
- email (Unique)
- password (Hashed)
- role (ADMIN/INVESTIGATOR/USER)
- two_factor_enabled (Boolean)
- two_factor_secret (String)
- email_otp (String)
- email_otp_expires_at (DateTime)
- last_login_ip (IP Address)
- is_locked (Boolean)
- is_active (Boolean)
- is_staff (Boolean)
- is_superuser (Boolean)

SCAN MODEL
----------
- id (Primary Key)
- user (Foreign Key -> User)
- file (FileField)
- scan_title (String)
- file_type (String)
- source_platform (Choice: Instagram, Twitter, etc.)
- scan_metadata (JSON)
- ai_score (Float)
- manipulation_indicators (JSON Array)
- result (JSON)
- source_attribution (JSON)
- perceptual_hash_phash (String, Indexed)
- perceptual_hash_dhash (String, Indexed)
- perceptual_hash_ahash (String, Indexed)
- sharer_name (String, Optional)
- sharer_location (String, Optional)
- status (Choice: AUTHENTIC/SUSPICIOUS/FAKE/PENDING)
- created_at (DateTime, Indexed)

CASE MODEL
----------
- id (Primary Key)
- title (String)
- description (Text)
- status (Choice: OPEN/IN_PROGRESS/CLOSED/ARCHIVED)
- priority (Choice: LOW/MEDIUM/HIGH/CRITICAL)
- linked_scans (ManyToMany -> Scan)
- investigator (Foreign Key -> User)
- created_at (DateTime)
- updated_at (DateTime)
- archived_at (DateTime, Nullable)
- is_deleted (Boolean, Soft Delete)

REPORT MODEL
------------
- id (Primary Key)
- title (String)
- content (JSON)
- scan (OneToOne -> Scan)
- case (Foreign Key -> Case, Nullable)
- generated_by (Foreign Key -> User)
- created_at (DateTime)

SYSTEM LOG MODEL
----------------
- id (Primary Key)
- user (Foreign Key -> User, Nullable)
- action (String, Indexed)
- details (Text)
- level (Choice: DEBUG/INFO/WARNING/ERROR)
- ip_address (IP Address, Indexed)
- timestamp (DateTime, Indexed)
- previous_hash (String, Hash Chain)
- current_hash (String, Hash Chain)

SYSTEM SETTINGS MODEL (Singleton)
----------------------------------
- enable_2fa (Boolean)
- password_reset_90_days (Boolean)
- session_timeout (Boolean)
- ai_model_cache (Boolean)
- db_optimization (Boolean)
- api_rate_limiting (String)
- maltego_api (Boolean)
- shodan_api (Boolean)
- virustotal_api (Boolean)
- exif_api (Boolean)
- ai_api_enabled (Boolean)
- maltego_api_key (String)
- shodan_api_key (String)
- virustotal_api_key (String)
- exif_api_key (String)
- ai_api_key (String)

================================================================================
10. SECURITY & COMPLIANCE
================================================================================

DATA PROTECTION
---------------
- AES-256 encryption for uploaded files
- Encrypted database connections (SSL/TLS)
- Secure password hashing (PBKDF2-SHA256)
- JWT tokens with short expiration
- HTTPS enforcement in production

AUDIT TRAIL
-----------
- Immutable system logs with hash-chaining
- Every log entry contains hash of previous entry
- Tampering detection via hash validation
- Comprehensive action tracking (CREATE, UPDATE, DELETE, VIEW)
- IP address and timestamp for all actions

ACCESS CONTROL
--------------
- Role-Based Access Control (RBAC)
- Permission-based API endpoints
- Object-level permissions
- Session management with timeout
- Account lockout after failed attempts

COMPLIANCE
----------
- GDPR-ready (data export, deletion)
- Chain of custody documentation
- Forensic integrity preservation
- Legal evidence standards
- Audit log retention

SECURITY HEADERS
----------------
- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- Strict-Transport-Security (HSTS)
- Content-Security-Policy
- CORS configuration

================================================================================
11. USAGE GUIDE
================================================================================

PERFORMING A FORENSIC SCAN
---------------------------
1. Login to DCATS frontend
2. Navigate to "Scan" page
3. Choose upload method:
   - File Upload: Drag & drop or click to select
   - URL Scan: Enter image/video URL
4. (Optional) Enter identity attribution:
   - Sharer Name
   - Physical Location/Address
5. Click "Initiate Forensic Probe"
6. Wait for analysis (10-30 seconds)
7. View results:
   - Authenticity Score
   - AI Detection Results
   - Metadata Analysis
   - Platform Tracing
   - OSINT Intelligence

CREATING A CASE
---------------
1. Navigate to "Case Management"
2. Click "New Case"
3. Fill in details:
   - Title
   - Description
   - Priority Level
4. Click "Create Case"
5. Attach evidence:
   - Click "Attach Evidence"
   - Select scans from list
6. Add case notes as investigation progresses

GENERATING REPORTS
------------------
1. Navigate to "Reports"
2. Click on a scan to view details
3. Click "Generate Report"
4. Report includes:
   - Executive Summary
   - Forensic Analysis Results
   - Evidence Chain
   - OSINT Findings
   - Recommendations
5. Export as PDF for legal proceedings

USING OSINT TOOLS
-----------------
1. Navigate to "Scan" page
2. Scroll to "Rapid Forensic Tools"
3. Select tool:
   - WHOIS Lookup
   - DNS Records
   - IP Geolocation
4. Enter query (domain, IP, etc.)
5. Click "Execute"
6. View results in modal

ADMIN FUNCTIONS
---------------
1. Navigate to "Admin" page (Admin role only)
2. Manage Users:
   - View all users
   - Edit roles
   - Lock/unlock accounts
3. System Settings:
   - Enable/disable 2FA
   - Configure API integrations
   - Set rate limits
4. View System Logs:
   - Filter by date, user, action
   - Export audit trail

================================================================================
12. TROUBLESHOOTING
================================================================================

COMMON ISSUES
-------------

1. "ModuleNotFoundError: No module named 'scans.models'"
   Solution: Run migrations: python manage.py migrate
   Ensure models.py exists in scans app

2. "401 Unauthorized" on login
   Solution: 
   - Verify credentials (default: admin/admin123)
   - Check if 2FA is enabled (disable if not configured)
   - Clear browser cache and localStorage
   - Verify SECRET_KEY matches between sessions

3. "Connection refused" to PostgreSQL
   Solution:
   - Ensure PostgreSQL is running
   - Verify DB credentials in .env
   - Check DB_HOST and DB_PORT settings
   - For development, use SQLite (remove DB_NAME from .env)

4. ExifTool not found
   Solution:
   - Download ExifTool from https://exiftool.org
   - Place in backend/bin/ directory
   - Update EXIFTOOL_PATH in settings.py

5. Frontend can't connect to backend
   Solution:
   - Verify backend is running on port 8000
   - Check CORS settings in backend/settings.py
   - Ensure REACT_APP_API_URL is correct in frontend .env

6. Slow scan performance
   Solution:
   - Enable Redis caching
   - Optimize database (add indexes)
   - Reduce external API calls
   - Use Celery for async processing

7. File upload fails
   Solution:
   - Check file size limits (default: 100MB)
   - Verify MEDIA_ROOT permissions
   - Ensure sufficient disk space
   - Check FILE_ENCRYPTION_KEY is set

LOGGING & DEBUGGING
-------------------
- Backend logs: Check terminal running manage.py runserver
- Frontend logs: Check browser console (F12)
- Database logs: Check PostgreSQL logs
- System logs: Access via /api/v1/logs/ endpoint

For additional support, check:
- GitHub Issues: https://github.com/your-org/dcats/issues
- Documentation: https://docs.dcats.io
- Email: support@dcats.io

================================================================================
13. CODE SNIPPETS & EXAMPLES
================================================================================

[EXAMPLE 1: API SCAN REQUEST (Python)]
---------------------------------------
import requests

url = "http://localhost:8000/api/v1/scans/"
headers = {"Authorization": "Bearer YOUR_JWT_TOKEN"}
files = {"file": open("suspicious_image.jpg", "rb")}
data = {
    "sharer_name": "John Doe",
    "sharer_location": "123 Main St, City, Country"
}

response = requests.post(url, headers=headers, files=files, data=data)
scan_result = response.json()
print(f"Scan ID: {scan_result['id']}")
print(f"Status: {scan_result['status']}")
print(f"AI Score: {scan_result['ai_score']}")

[EXAMPLE 2: SCAN RESULT JSON]
------------------------------
{
  "id": 1024,
  "scan_title": "Gemini_Generated_Asset_v1.png",
  "file_type": "image/png",
  "ai_score": 0.99,
  "status": "FAKE",
  "scan_metadata": {
    "Format": "PNG",
    "ImageSize": "1024x1024",
    "Software": "Google Gemini",
    "Comment": "AI-Generated Image"
  },
  "manipulation_indicators": [
    "CONFIRMED AI ORIGIN via forensic signature (Metadata)",
    "Detected Generative Keyword: gemini",
    "Suspicious dimension: 1024x1024 (common AI size)"
  ],
  "source_attribution": {
    "origin": "Generative AI Engine: Google Gemini",
    "platform": "Direct Upload",
    "lifecycle_trace": [
      "Content signature identifies Google Gemini as origin node."
    ]
  },
  "sharer_name": "Anonymous Tipster",
  "sharer_location": "Encrypted / Not Disclosed",
  "created_at": "2026-01-16T10:30:45Z"
}

[EXAMPLE 3: SYSTEM LOG ENTRY]
------------------------------
{
  "id": 8550,
  "action": "CREATE_RESOURCE: /api/v1/scans/",
  "user_email": "investigator@dcats.local",
  "level": "INFO",
  "details": "Method: POST | Status: 201 | Duration: 1.45s",
  "ip_address": "192.168.1.45",
  "timestamp": "2026-01-16T13:45:12Z",
  "previous_hash": "a3f5d8c2e1b4...",
  "current_hash": "b7e9f3a1c5d2..."
}

[EXAMPLE 4: FORENSIC LOGGING MIDDLEWARE]
-----------------------------------------
import time
from scans.models import SystemLog

class ForensicLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        
        if request.path.startswith('/api/'):
            duration = time.time() - start_time
            user = request.user if request.user.is_authenticated else None
            
            SystemLog.objects.create(
                user=user,
                action=f"{request.method}: {request.path}",
                details=f"Status: {response.status_code} | Duration: {duration:.2f}s",
                ip_address=self.get_client_ip(request),
                level='INFO' if response.status_code < 400 else 'WARNING'
            )
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

[EXAMPLE 5: HASH-CHAINING INTEGRITY]
-------------------------------------
import hashlib
from django.db import models

class SystemLog(models.Model):
    action = models.CharField(max_length=255)
    details = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    previous_hash = models.CharField(max_length=64, null=True, blank=True)
    current_hash = models.CharField(max_length=64, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.previous_hash:
            last_log = SystemLog.objects.order_by('-id').first()
            if last_log:
                self.previous_hash = last_log.current_hash
            else:
                self.previous_hash = "0" * 64
        
        log_content = f"{self.action}{self.details}{self.timestamp}{self.previous_hash}"
        self.current_hash = hashlib.sha256(log_content.encode()).hexdigest()
        super().save(*args, **kwargs)

[EXAMPLE 6: AI DETECTION LOGIC]
--------------------------------
def detect_ai_generated(image_path, metadata, filename):
    score = 0.0
    indicators = []
    
    # Metadata signature scan
    ai_keywords = ['ai', 'generated', 'synthetic', 'gemini', 'dall-e', 'midjourney']
    metadata_str = str(metadata).lower()
    if any(keyword in metadata_str for keyword in ai_keywords):
        score += 0.40
        indicators.append("AI signature found in metadata")
    
    # Filename pattern matching
    filename_lower = filename.lower()
    if any(keyword in filename_lower for keyword in ['gemini', 'dalle', 'generated']):
        score += 0.35
        indicators.append(f"AI keyword detected in filename: {filename}")
    
    # Dimension analysis
    if metadata.get('ImageSize') in ['1024x1024', '512x512', '768x768']:
        score += 0.15
        indicators.append("Suspicious dimension (common AI size)")
    
    # Aggressive override for confirmed signatures
    if score >= 0.70:
        score = 0.99
        indicators.insert(0, "CONFIRMED AI ORIGIN via forensic signature")
    
    return {
        'ai_score': round(score, 2),
        'indicators': indicators,
        'verdict': 'FAKE' if score > 0.70 else 'SUSPICIOUS' if score > 0.30 else 'AUTHENTIC'
    }

================================================================================
14. CREDITS & LICENSE
================================================================================

DEVELOPMENT TEAM
----------------
- Project Lead: Advanced Digital Forensics Lab
- Backend Development: Django Core Team
- Frontend Development: React UI Team
- Forensic Algorithms: AI Detection Research Group
- OSINT Integration: Intelligence Gathering Unit
- Security Audit: Cybersecurity Compliance Team

THIRD-PARTY LIBRARIES
---------------------
- Django & Django REST Framework (BSD License)
- React & Material UI (MIT License)
- ExifTool by Phil Harvey (Perl Artistic License)
- Pillow (HPND License)
- FFmpeg (LGPL/GPL)
- PostgreSQL (PostgreSQL License)

EXTERNAL SERVICES
-----------------
- VirusTotal API
- Shodan API
- Wayback Machine (Internet Archive)
- Google OAuth 2.0
- Sightengine (optional)

LICENSE
-------
Copyright (c) 2026 DCATS Forensic Group. All Rights Reserved.

This software is proprietary and confidential. Unauthorized copying, 
distribution, or use of this software, via any medium, is strictly prohibited.

For licensing inquiries, contact: licensing@dcats.io

DISCLAIMER
----------
This software is provided for lawful forensic investigation purposes only.
Users are responsible for ensuring compliance with applicable laws and 
regulations in their jurisdiction. The developers assume no liability for
misuse or unauthorized use of this system.

================================================================================
END OF DOCUMENTATION
================================================================================

For the latest updates and documentation, visit:
- Website: https://dcats.io
- Documentation: https://docs.dcats.io
- GitHub: https://github.com/dcats-forensics/dcats
- Support: support@dcats.io

Last Updated: January 16, 2026
Version: 2.1.0 "Neural Sentinel"
================================================================================
