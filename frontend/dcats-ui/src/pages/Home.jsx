import React, { useContext } from 'react';
import { ThemeContext } from '../context/ThemeContext';
import { Link } from 'react-router-dom';
import '../styles/pages/home.css';
import { Shield, Search, Public, Memory, Fingerprint, ArrowForward, Upload, Dashboard, Storage, Api, SettingsSuggest, Verified, Warning, Code, Computer, Layers, Science, AutoGraph, GitHub, Description, AssignmentTurnedIn } from '@mui/icons-material';

const Home = () => {
    const { darkMode } = useContext(ThemeContext);
    return (
        <div className="home-container" style={{ background: 'var(--background-default)', minHeight: '100vh', color: 'var(--text-primary)' }}>
            {/* Hero Section */}
            <section className="hero-section" style={{
                position: 'relative',
                padding: '8rem 2rem 6rem',
                textAlign: 'center',
                overflow: 'hidden',
                background: darkMode
                    ? 'radial-gradient(circle at 0% 0%, rgba(6, 182, 212, 0.08) 0%, transparent 50%), radial-gradient(circle at 100% 100%, rgba(59, 130, 246, 0.08) 0%, transparent 50%), #020617'
                    : 'linear-gradient(135deg, #F0F9FF 0%, #E0F2FE 100%)',
                color: 'var(--text-primary)',
                borderBottom: darkMode ? '1px solid rgba(6, 182, 212, 0.1)' : 'none'
            }}>
                {/* CYBER GRID BACKGROUND */}
                <div style={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    opacity: darkMode ? 0.4 : 0.05,
                    backgroundImage: `linear-gradient(rgba(6, 182, 212, 0.1) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(6, 182, 212, 0.1) 1px, transparent 1px)`,
                    backgroundSize: '40px 40px',
                    pointerEvents: 'none'
                }} />

                <div className="hero-content" style={{ maxWidth: '900px', margin: '0 auto', position: 'relative', zIndex: 1, animation: 'fadeIn 0.8s ease-out' }}>
                    <div style={{
                        marginBottom: '2rem', display: 'inline-flex', padding: '16px',
                        background: darkMode ? 'rgba(6, 182, 212, 0.1)' : 'white',
                        borderRadius: '50%',
                        border: `1px solid ${darkMode ? 'rgba(6, 182, 212, 0.3)' : '#E2E8F0'}`,
                        boxShadow: `0 0 20px ${darkMode ? 'rgba(6, 182, 212, 0.2)' : 'rgba(0,0,0,0.05)'}`
                    }}>
                        <Shield sx={{ fontSize: 56, color: 'var(--primary-color)' }} />
                    </div>
                    <h1 className="hero-title" style={{
                        fontSize: 'clamp(3rem, 5vw, 5.5rem)',
                        fontWeight: 700,
                        marginBottom: '1.5rem',
                        lineHeight: 1.1,
                        color: 'var(--text-primary)'
                    }}>
                        Verify Authenticity, Trace Origins <br />
                        <span className="text-gradient">& Analyze Content.</span>
                    </h1>
                    <p className="hero-subtitle" style={{
                        fontSize: '1.25rem',
                        color: 'var(--text-secondary)',
                        maxWidth: '750px',
                        margin: '0 auto 3.5rem',
                        lineHeight: 1.6,
                        opacity: 0.9,
                        fontWeight: 400
                    }}>
                        DCATS is a next-generation platform built to combat digital misinformation through advanced AI detection, forensic metadata extraction, and OSINT-based tracing.
                    </p>
                    <div className="hero-buttons" style={{ display: 'flex', gap: '1.5rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                        <Link to="/scan" className="hover-card" style={{
                            background: 'var(--primary-color)',
                            color: '#FFFFFF',
                            padding: '16px 36px',
                            borderRadius: '8px',
                            fontWeight: 700,
                            fontSize: '1.1rem',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '10px',
                            textDecoration: 'none',
                            border: 'none',
                            boxShadow: '0 4px 15px rgba(6, 182, 212, 0.4)'
                        }}>
                            <Upload sx={{ fontSize: '1.3rem' }} /> Start Scanning <ArrowForward sx={{ fontSize: '1.3rem' }} />
                        </Link>
                        <Link to="/dashboard" className="hover-card" style={{
                            background: darkMode ? 'rgba(6, 182, 212, 0.1)' : 'white',
                            border: '1px solid var(--primary-color)',
                            color: 'var(--primary-color)',
                            padding: '16px 36px',
                            borderRadius: '8px',
                            fontWeight: 700,
                            fontSize: '1.1rem',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '10px',
                            textDecoration: 'none',
                            boxShadow: '0 4px 6px rgba(0,0,0,0.05)'
                        }}>
                            <Dashboard sx={{ fontSize: '1.3rem' }} /> View Dashboard
                        </Link>
                    </div>
                </div>
            </section>

            {/* System Features */}
            <section style={{
                padding: '6rem 2rem',
                background: darkMode ? '#020C1B' : 'var(--background-default)'
            }}>
                <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                    <h2 style={{ fontSize: '2.5rem', marginBottom: '1rem', fontWeight: 700 }}>Core Forensic Features</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>Modern modules for deep-level digital investigation</p>
                </div>
                <div style={{
                    display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem', maxWidth: '1200px', margin: '0 auto'
                }}>
                    <FeatureCard
                        icon={<Memory />}
                        title="AI Deepfake Detection"
                        desc="Advanced neural networks analyze facial artifacts, compression anomalies, and sync issues to spot manipulation."
                        color="var(--primary-color)"
                    />
                    <FeatureCard
                        icon={<Fingerprint />}
                        title="Metadata Forensics"
                        desc="Extract hidden EXIF, XMP, and device fingerprints. Analyze hex data for structural inconsistencies."
                        color="var(--secondary-color)"
                    />
                    <FeatureCard
                        icon={<Public />}
                        title="OSINT Intelligence"
                        desc="Cross-reference file hashes with VirusTotal, Shodan, and global threat databases for reputation checks."
                        color="var(--accent-color)"
                    />
                    <FeatureCard
                        icon={<Search />}
                        title="Propagation Tracing"
                        desc="Reverse image search and digital watermarking analysis to track content spread across the web."
                        color="#F59E0B"
                    />
                </div>
            </section>

            {/* Technology Stack */}
            <section style={{ padding: '6rem 2rem', background: 'var(--background-paper)' }}>
                <div style={{ textAlign: 'center', marginBottom: '5rem' }}>
                    <h2 style={{ fontSize: '2.5rem', marginBottom: '1rem', fontWeight: 700 }}>Technology Stack</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>Built on robust, scalable, and secure frameworks</p>
                </div>
                <div style={{ maxWidth: '1200px', margin: '0 auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
                    <TechCard
                        icon={<Code />}
                        title="Programming Languages"
                        items={["Python", "JavaScript", "ReactJS", "HTML", "CSS"]}
                        color="#6366F1"
                    />
                    <TechCard
                        icon={<Computer />}
                        title="Frontend Frameworks"
                        items={["ReactJS", "HTML", "Tailwind CSS"]}
                        color="#06B6D4"
                    />
                    <TechCard
                        icon={<Layers />}
                        title="Backend Frameworks"
                        items={["Flask", "Django"]}
                        color="#8B5CF6"
                    />
                    <TechCard
                        icon={<Science />}
                        title="AI Libraries"
                        items={["TensorFlow", "OpenCV", "Scikit", "PyTorch"]}
                        color="#EC4899"
                    />
                    <TechCard
                        icon={<Storage />}
                        title="Database"
                        items={["MongoDB", "PostgreSQL", "MySQL"]}
                        color="#F59E0B"
                    />
                    <TechCard
                        icon={<AutoGraph />}
                        title="Visualization Tools"
                        items={["React Charts", "Recharts", "Grafana", "Power BI"]}
                        color="#10B981"
                    />
                    <TechCard
                        icon={<SettingsSuggest />}
                        title="Forensics & OSINT"
                        items={["ExifTool", "FFprobe", "Maltego", "Shodan", "VirusTotal"]}
                        color="#3B82F6"
                    />
                    <TechCard
                        icon={<GitHub />}
                        title="DevOps & Deployment"
                        items={["GitHub", "GitLab", "Docker"]}
                        color="#64748B"
                    />
                </div>
            </section>

            {/* System Capabilities & Limitations */}
            <section style={{
                padding: '6rem 2rem',
                background: darkMode ? '#020C1B' : 'var(--background-default)'
            }}>
                <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
                    <h2 style={{ fontSize: '2.5rem', textAlign: 'center', marginBottom: '1rem', fontWeight: 700 }}>System Capabilities</h2>
                    <p style={{ textAlign: 'center', color: 'var(--text-secondary)', fontSize: '1.1rem', marginBottom: '4rem' }}>Advanced tools ensuring digital integrity</p>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(500px, 1fr))', gap: '3rem' }}>
                        {/* What DCATS Can Do */}
                        <div className="hover-card" style={{
                            background: 'var(--success-bg)',
                            padding: '3rem',
                            borderRadius: '24px',
                            border: `1px solid var(--success)`
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                                <Verified style={{ fontSize: '2.5rem', color: '#38BDF8' }} />
                                <h3 style={{ fontSize: '1.8rem', fontWeight: 700, color: '#38BDF8', margin: 0 }}>What DCATS Can Do</h3>
                            </div>
                            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                {[
                                    "Extract comprehensive metadata (EXIF, GPS, timestamps)",
                                    "Detect deepfakes and AI-generated content",
                                    "Identify image/video manipulation",
                                    "Trace earliest public sources",
                                    "Map content propagation across platforms",
                                    "Analyze public social media posts",
                                    "Forensic-grade investigation reports",
                                    "OSINT integration (Shodan, WHOIS, Maltego)"
                                ].map((item, idx) => (
                                    <li key={idx} style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '12px',
                                        color: 'var(--text-primary)',
                                        fontSize: '1.1rem',
                                        fontWeight: 500
                                    }}>
                                        <Verified style={{ color: 'var(--success)', fontSize: '1.4rem' }} /> {item}
                                    </li>
                                ))}
                            </ul>
                        </div>

                        {/* System Limitations */}
                        <div className="hover-card" style={{
                            background: 'var(--error-bg)',
                            padding: '3rem',
                            borderRadius: '24px',
                            border: `1px solid var(--error)`
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                                <Warning style={{ fontSize: '2.5rem', color: '#EF4444' }} />
                                <h3 style={{ fontSize: '1.8rem', fontWeight: 700, color: '#EF4444', margin: 0 }}>System Limitations</h3>
                            </div>
                            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                {[
                                    "Cannot access private encrypted chats",
                                    "Cannot bypass platform restrictions",
                                    "Cannot access WhatsApp/Telegram private data",
                                    "Cannot identify anonymous senders",
                                    "Cannot decrypt end-to-end encrypted content",
                                    "Limited to manually uploaded or public content",
                                    "Cannot track forwarding chains in private apps",
                                ].map((item, idx) => (
                                    <li key={idx} style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '12px',
                                        color: 'var(--text-primary)',
                                        fontSize: '1.1rem',
                                        fontWeight: 500
                                    }}>
                                        <Warning style={{ color: 'var(--error)', fontSize: '1.4rem' }} /> {item}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    </div>
                </div>
            </section>

            {/* Platform Analysis */}
            <section style={{ padding: '6rem 2rem', background: 'var(--background-paper)' }}>
                <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
                    <h2 style={{ fontSize: '2.5rem', textAlign: 'center', marginBottom: '1.5rem', fontWeight: 700 }}>Platform Analysis</h2>
                    <p style={{ textAlign: 'center', color: 'var(--text-secondary)', fontSize: '1.1rem', marginBottom: '4rem' }}>Comprehensive coverage across social media platforms</p>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '3rem' }}>
                        {/* Public Platforms */}
                        <div className="hover-card" style={{
                            background: darkMode ? 'rgba(255, 255, 255, 0.02)' : 'white',
                            padding: '3rem',
                            borderRadius: '24px',
                            border: darkMode ? '1px solid rgba(34, 197, 94, 0.3)' : '2px solid #22C55E'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                                <Verified style={{ fontSize: '2.5rem', color: '#38BDF8' }} />
                                <h3 style={{ fontSize: '1.8rem', fontWeight: 700, color: '#38BDF8', margin: 0 }}>Public Platforms</h3>
                            </div>
                            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                {[
                                    "TikTok, Instagram, Facebook",
                                    "YouTube, Twitter/X",
                                    "Public posts and metadata",
                                    "Account profiles and engagement",
                                    "Cross-platform matching"
                                ].map((item, idx) => (
                                    <li key={idx} style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '12px',
                                        color: darkMode ? '#94A3B8' : '#334155',
                                        fontSize: '1.1rem',
                                        fontWeight: 500
                                    }}>
                                        <span style={{ color: '#166534', fontSize: '1.5rem', lineHeight: 0 }}>•</span> {item}
                                    </li>
                                ))}
                            </ul>
                        </div>

                        {/* Private Platforms */}
                        <div className="hover-card" style={{
                            background: darkMode ? 'rgba(255, 255, 255, 0.02)' : 'white',
                            padding: '3rem',
                            borderRadius: '24px',
                            border: darkMode ? '1px solid rgba(249, 115, 22, 0.3)' : '2px solid #F97316'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                                <Warning style={{ fontSize: '2.5rem', color: '#C2410C' }} />
                                <h3 style={{ fontSize: '1.8rem', fontWeight: 700, color: darkMode ? '#FB923C' : '#9A3412', margin: 0 }}>Private Platforms</h3>
                            </div>
                            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                {[
                                    "WhatsApp, Messenger, Telegram",
                                    "Manual upload analysis only",
                                    "Compare with public versions",
                                    "Identify public origins",
                                    "Encrypted content limitations"
                                ].map((item, idx) => (
                                    <li key={idx} style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '12px',
                                        color: darkMode ? '#94A3B8' : '#334155',
                                        fontSize: '1.1rem',
                                        fontWeight: 500
                                    }}>
                                        <span style={{ color: '#C2410C', fontSize: '1.5rem', lineHeight: 0 }}>•</span> {item}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    </div>
                </div>
            </section>

            {/* System Architecture */}
            <section style={{
                padding: '6rem 2rem',
                background: darkMode ? '#010409' : 'var(--background-default)'
            }}>
                <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
                    <h2 style={{ fontSize: '2.5rem', marginBottom: '1rem', fontWeight: 700 }}>System Architecture</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>Multi-layered architecture designed for comprehensive content analysis</p>
                </div>
                <div style={{ maxWidth: '1200px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '4rem' }}>

                    {/* Phase 1: Acquisition */}
                    <div style={{ position: 'relative' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                            <div style={{ padding: '8px 16px', background: '#38BDF8', color: '#FFF', borderRadius: '4px', fontWeight: 800, fontSize: '0.8rem' }}>PHASE 01</div>
                            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>Data Acquisition & Ingestion</h3>
                            <div style={{ flex: 1, height: '1px', background: 'linear-gradient(to right, var(--border-color), transparent)' }} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
                            <LayerCard number="01" title="User Interface Layer" desc="Advanced web-based interface handling all user interactions and real-time visualization." icon={<Computer />} />
                            <LayerCard number="02" title="Ingestion Layer" desc="High-speed secure file upload module with automated metadata extraction workflows." icon={<Upload />} />
                            <LayerCard number="03" title="Forensic Metadata Layer" desc="Deep-level extraction of EXIF, GPS, device signatures, and structural hex data." icon={<Fingerprint />} />
                        </div>
                    </div>

                    {/* Phase 2: Analysis */}
                    <div style={{ position: 'relative' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                            <div style={{ padding: '8px 16px', background: '#8B5CF6', color: '#FFF', borderRadius: '4px', fontWeight: 800, fontSize: '0.8rem' }}>PHASE 02</div>
                            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>Forensic Analysis Engines</h3>
                            <div style={{ flex: 1, height: '1px', background: 'linear-gradient(to right, var(--border-color), transparent)' }} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
                            <LayerCard number="04" title="AI Detection Layer" desc="Multimodal neural networks optimized for deepfake and digital manipulation detection." icon={<Memory />} />
                            <LayerCard number="05" title="Origin Tracing Layer" desc="Cryptographic source tracking and content propagation analysis across global nodes." icon={<Search />} />
                            <LayerCard number="06" title="OSINT Integration Layer" desc="Real-time synchronization with external intelligence feeds and threat databases." icon={<Shield />} />
                        </div>
                    </div>

                    {/* Phase 3: Intelligence */}
                    <div style={{ position: 'relative' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                            <div style={{ padding: '8px 16px', background: '#10B981', color: '#FFF', borderRadius: '4px', fontWeight: 800, fontSize: '0.8rem' }}>PHASE 03</div>
                            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>Intelligence & Management</h3>
                            <div style={{ flex: 1, height: '1px', background: 'linear-gradient(to right, var(--border-color), transparent)' }} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
                            <LayerCard number="07" title="Database Layer" desc="Encrypted persistence layer for secure storage and high-speed forensic data retrieval." icon={<Storage />} />
                            <LayerCard number="08" title="Dashboard Layer" desc="Unified analytics command center providing mission-critical mission oversight." icon={<Dashboard />} />
                            <LayerCard number="09" title="Case Management Module" desc="End-to-end investigation workflow management and secure reporting pipeline." icon={<Verified />} />
                        </div>
                    </div>

                    {/* Phase 4: Infrastructure */}
                    <div style={{ position: 'relative' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                            <div style={{ padding: '8px 16px', background: '#F59E0B', color: '#FFF', borderRadius: '4px', fontWeight: 800, fontSize: '0.8rem' }}>PHASE 04</div>
                            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>Frameworks & Infrastructure</h3>
                            <div style={{ flex: 1, height: '1px', background: 'linear-gradient(to right, var(--border-color), transparent)' }} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
                            <LayerCard number="10" title="Frontend Architecture" desc="Modern ReactJS ecosystem utilizing Material UI for a responsive and intuitive Cyber-HUD." icon={<Code />} />
                            <LayerCard number="11" title="Backend Infrastructure" desc="Robust Django and Python service layer providing secure REST APIs and analysis logic." icon={<Api />} />
                            <LayerCard number="12" title="Deployment & DevSecOps" desc="Containerized deployment via Docker with integrated GitHub Actions for continuous security." icon={<GitHub />} />
                        </div>
                    </div>

                    {/* Phase 5: Quality & Docs */}
                    <div style={{ position: 'relative' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
                            <div style={{ padding: '8px 16px', background: '#E11D48', color: '#FFF', borderRadius: '4px', fontWeight: 800, fontSize: '0.8rem' }}>PHASE 05</div>
                            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>Testing & Documentation</h3>
                            <div style={{ flex: 1, height: '1px', background: 'linear-gradient(to right, var(--border-color), transparent)' }} />
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
                            <LayerCard number="13" title="Automated Testing" desc="Comprehensive suite of unit and integration tests ensuring core engine stability and accuracy." icon={<Science />} />
                            <LayerCard number="14" title="System Documentation" desc="In-depth API specifications, technical manuals, and investigator onboarding guides." icon={<Description />} />
                            <LayerCard number="15" title="QA & Benchmarking" desc="Continuous performance monitoring and security auditing for legal-grade forensic reliability." icon={<AssignmentTurnedIn />} />
                        </div>
                    </div>

                </div>
            </section>
        </div >
    );
};

// Helper Components

const FeatureCard = ({ icon, title, desc, color }) => (
    <div className="hover-card" style={{
        padding: '2rem',
        borderRadius: '12px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-start',
        borderTop: `4px solid ${color}`
    }}>
        <div style={{
            color: color,
            background: 'rgba(255,255,255,0.03)',
            padding: '12px',
            borderRadius: '8px',
            marginBottom: '1.5rem'
        }}>
            {React.cloneElement(icon, { sx: { fontSize: 32 } })}
        </div>
        <h3 style={{ fontSize: '1.5rem', marginBottom: '0.75rem', fontWeight: 600 }}>{title}</h3>
        <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '1rem', lineHeight: 1.7, fontWeight: 500 }}>{desc}</p>
    </div>
);

const LayerCard = ({ number, title, desc, icon }) => (
    <div className="hover-card" style={{
        padding: '2rem', borderRadius: '12px',
        display: 'flex', alignItems: 'center', gap: '2rem',
        borderLeft: `4px solid var(--primary-color)`
    }}>
        <div style={{
            fontSize: '2rem', fontWeight: 800, color: 'rgba(255,255,255,0.1)',
            minWidth: '60px'
        }}>{number}</div>
        <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '0.5rem' }}>
                {React.cloneElement(icon, { sx: { color: 'var(--primary-color)' } })}
                <h3 style={{ fontSize: '1.5rem', margin: 0, fontWeight: 700, letterSpacing: '-0.02em' }}>{title}</h3>
            </div>
            <p style={{ margin: 0, fontSize: '1.05rem', color: 'var(--text-secondary)', lineHeight: 1.7, fontWeight: 500 }}>{desc}</p>
        </div>
    </div>
);

const TechCard = ({ icon, title, items, color }) => (
    <div className="hover-card" style={{
        background: 'var(--card-bg)',
        padding: '2.5rem 2rem',
        borderRadius: '20px',
        border: '1px solid var(--border-color)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        textAlign: 'center',
        transition: 'all 0.3s ease',
        position: 'relative',
        overflow: 'hidden'
    }}>
        <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: '4px',
            background: color
        }} />
        <div style={{
            color: color,
            background: `${color}15`,
            padding: '16px',
            borderRadius: '16px',
            marginBottom: '1.5rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
        }}>
            {React.cloneElement(icon, { sx: { fontSize: 40 } })}
        </div>
        <h3 style={{ fontSize: '1.4rem', marginBottom: '1.25rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '-0.02em' }}>{title}</h3>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '8px' }}>
            {items.map((item, idx) => (
                <span key={idx} style={{
                    fontSize: '0.8rem',
                    padding: '6px 12px',
                    borderRadius: '50px',
                    background: 'var(--background-default)',
                    color: 'var(--text-secondary)',
                    fontWeight: 600,
                    border: '1px solid var(--border-color)'
                }}>
                    {item}
                </span>
            ))}
        </div>
    </div>
);




export default Home;
