import React, { useContext } from 'react';
import {
  Shield, Psychology, Public, Assignment, Verified, Info, Language, AutoAwesome
} from '@mui/icons-material';
import { ThemeContext } from '../context/ThemeContext';
import '../styles/pages/about.css';

const About = () => {
  const { darkMode } = useContext(ThemeContext);

  const cardStyle = {
    padding: '2.5rem',
    borderRadius: '24px',
    background: darkMode ? 'rgba(255, 255, 255, 0.02)' : '#FFFFFF',
    border: '1px solid var(--border-color)',
    backdropFilter: 'blur(10px)',
    height: '100%',
    display: 'flex',
    flexDirection: 'column',
    boxShadow: darkMode ? '0 10px 30px rgba(0,0,0,0.5)' : '0 10px 30px rgba(0,0,0,0.05)',
    transition: 'all 0.3s ease'
  };

  const iconBoxStyle = (color) => ({
    padding: '16px',
    borderRadius: '16px',
    background: `${color}20`,
    color: color,
    marginBottom: '1.5rem',
    width: 'fit-content',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'all 0.3s ease'
  });

  return (
    <div className="about-wrapper" style={{
      background: 'var(--background-default)',
      color: 'var(--text-primary)',
      minHeight: '100vh',
      fontFamily: "'Inter', system-ui, sans-serif"
    }}>
      {/* HERO SECTION */}
      <section className="about-hero" style={{
        position: 'relative',
        padding: '10rem 2rem 8rem',
        textAlign: 'center',
        overflow: 'hidden',
        background: darkMode
          ? 'radial-gradient(circle at center, #1a0b2e 0%, #16213e 100%)'
          : 'linear-gradient(135deg, #ffeef8 0%, #e0f2fe 100%)'
      }}>
        <div style={{
          position: 'absolute', top: 0, left: 0, width: '100%', height: '100%',
          opacity: 0.03, backgroundImage: 'radial-gradient(#a78bfa 1px, transparent 1px)',
          backgroundSize: '30px 30px', pointerEvents: 'none'
        }} />
        <div style={{ maxWidth: '900px', margin: '0 auto', position: 'relative', zIndex: 1 }}>
          <div style={{
            display: 'inline-block', padding: '10px 20px', borderRadius: '100px',
            background: 'rgba(167, 139, 250, 0.15)', color: '#a78bfa',
            fontWeight: 800, fontSize: '0.8rem', letterSpacing: '0.1em', marginBottom: '2rem'
          }}>
            OUR MISSION: SECURING DIGITAL TRUTH
          </div>
          <h1 style={{ fontSize: 'clamp(2.5rem, 5vw, 4rem)', fontWeight: 900, lineHeight: 1.1, marginBottom: '1.5rem', letterSpacing: '-0.02em' }}>
            DCATS: Digital Content Authenticity <br />
            <span style={{ 
              background: 'linear-gradient(135deg, #a78bfa 0%, #ec4899 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text'
            }}>& Tracking System.</span>
          </h1>
          <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', lineHeight: 1.6, maxWidth: '700px', margin: '0 auto' }}>
            An integrated forensic framework designed to combat misinformation and deepfakes through advanced AI detection and OSINT intelligence.
          </p>
        </div>
      </section>

      {/* OUR PURPOSE SECTION */}
      <section style={{ padding: '6rem 2rem', background: darkMode ? 'rgba(167, 139, 250, 0.03)' : '#faf5ff' }}>
        <div style={{ maxWidth: '900px', margin: '0 auto', textAlign: 'center' }}>
          <h2 style={{ fontSize: '2.5rem', fontWeight: 900, marginBottom: '2rem' }}>Our Purpose</h2>
          <p style={{ fontSize: '1.2rem', lineHeight: 1.8, color: 'var(--text-secondary)', marginBottom: '3rem' }}>
            DCATS is designed to combat the growing threat of digital manipulation and misinformation. In an era where deepfakes and AI-generated content can be created with alarming ease, our system provides the tools necessary to verify authenticity and trace content origins.
          </p>
          <p style={{ fontSize: '1.2rem', lineHeight: 1.8, color: 'var(--text-secondary)', marginBottom: '3rem' }}>
            By combining advanced AI detection algorithms with comprehensive OSINT capabilities, DCATS empowers investigators, journalists, and organizations to make informed decisions about digital content.
          </p>
          <div style={{ borderTop: '2px solid #a78bfa', paddingTop: '3rem' }}>
            <h3 style={{ fontSize: '1.8rem', fontWeight: 800, marginBottom: '1.5rem', color: '#a78bfa' }}>Mission</h3>
            <p style={{ fontSize: '1.15rem', lineHeight: 1.7, fontStyle: 'italic', color: 'var(--text-primary)' }}>
              To provide cutting-edge tools for digital content authentication, helping organizations and individuals distinguish between authentic and manipulated content in the digital landscape.
            </p>
          </div>
        </div>
      </section>

      {/* CONTEXT SECTION */}
      <section style={{ padding: '6rem 2rem' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(450px, 1fr))', gap: '4rem', alignItems: 'center' }}>
            <div>
              <h2 style={{ fontSize: '2.5rem', fontWeight: 900, marginBottom: '1.5rem' }}>The Information Shift</h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem', lineHeight: 1.8, marginBottom: '2rem' }}>
                The technological revolution has significantly shifted the way information travels, simplifying the distribution of tampered images, fake news, and deepfakes.
              </p>
              <div style={{ borderLeft: '4px solid #ec4899', paddingLeft: '2rem', fontStyle: 'italic', color: 'var(--text-primary)', fontSize: '1.15rem', fontWeight: 500 }}>
                "Misinformation and disinformation are undermining trust, influencing beliefs, and jeopardizing digital safety globally."
              </div>
            </div>
            <div style={{ position: 'relative' }}>
              <div className="hover-card" style={{
                padding: '3rem', borderRadius: '32px', border: '1px solid var(--border-color)',
                background: darkMode ? 'rgba(236, 72, 153, 0.03)' : '#fff1f2',
                boxShadow: '0 25px 50px -12px rgba(236, 72, 153, 0.2)'
              }}>
                <Language style={{ fontSize: '4rem', color: '#ec4899', marginBottom: '1.5rem' }} />
                <h3 style={{ fontSize: '1.8rem', fontWeight: 800, marginBottom: '1rem' }}>Context: Nepal</h3>
                <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7, margin: 0 }}>
                  In Nepal, social networks have become primary news sources. During political upheavals or natural calamities, misinformation spreads rapidly. DCATS serves as the automated solution to bridge this technological gap.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* OBJECTIVES GRID */}
      <section style={{ padding: '6rem 2rem', background: 'var(--background-paper)' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
            <h2 style={{ fontSize: '2.5rem', fontWeight: 900, marginBottom: '1rem' }}>Core Project Objectives</h2>
            <p style={{ color: 'var(--text-secondary)' }}>A multi-axis approach to digital content authentication.</p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#ec4899')}><Psychology fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Automated Detection</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Identify fake vs real content through neural networks and forensic signature analysis.</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#a78bfa')}><Public fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Source Attribution</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Trace the source and probable distributors using perceptual hashing and metadata analysis.</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#14b8a6')}><Assignment fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Case Documentation</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Offer a secure dashboard for managing and documenting forensic digital content audits.</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#8b5cf6')}><Verified fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Forensic Integrity</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Ensure all generated reports meet evidentiary standards for metadata verification.</p>
            </div>
          </div>
        </div>
      </section>

      {/* SOLUTION CALLOUT */}
      <section style={{ padding: '8rem 2rem' }}>
        <div style={{ maxWidth: '900px', margin: '0 auto', textAlign: 'center' }}>
          <h2 style={{ fontSize: '3rem', fontWeight: 900, marginBottom: '2rem' }}>DCATS as a <span style={{ 
            background: 'linear-gradient(135deg, #a78bfa 0%, #ec4899 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text'
          }}>Solution</span></h2>
          <p style={{ fontSize: '1.2rem', lineHeight: 1.8, color: 'var(--text-secondary)', marginBottom: '4rem' }}>
            Our system integrates deepfakes detectors, forensic investigations, and lightweight AI models. We provide reliable, fast, and evidence-based analysis for modern investigative needs.
          </p>
          <div style={{ display: 'flex', justifyContent: 'center', gap: '1.5rem', flexWrap: 'wrap' }}>
            {[
              { label: 'PROBABILISTIC ANALYSIS', icon: <AutoAwesome />, color: '#a78bfa' },
              { label: 'OSINT INTEGRATED', icon: <Shield />, color: '#ec4899' },
              { label: 'FORENSIC AUDIT TRAILS', icon: <Info />, color: '#14b8a6' }
            ].map((item, i) => (
              <div key={i} style={{
                padding: '1.5rem 2.5rem', borderRadius: '16px', border: `1px solid ${item.color}40`,
                display: 'flex', alignItems: 'center', gap: '15px', 
                background: darkMode ? `${item.color}10` : `${item.color}08`,
                fontWeight: 800, fontSize: '0.9rem', color: 'var(--text-primary)', 
                boxShadow: `0 4px 15px ${item.color}20`
              }}>
                {React.cloneElement(item.icon, { style: { color: item.color } })}
                {item.label}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* AGILE/SCRUM METHODOLOGY SUMMARY */}
      <section style={{ padding: '4rem 2rem', background: darkMode ? 'rgba(139, 92, 246, 0.04)' : '#f5f3ff' }}>
        <div style={{ maxWidth: '900px', margin: '0 auto', textAlign: 'center' }}>
          <h2 style={{ fontSize: '2rem', fontWeight: 900, marginBottom: '1.5rem', color: '#a78bfa' }}>Agile/SCRUM Methodology</h2>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)', marginBottom: '2.5rem' }}>
            DCATS is developed using Agile/SCRUM framework with 2-week sprints, ensuring rapid iteration and continuous improvement.
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '2.5rem' }}>
            <div style={{ minWidth: 220, background: darkMode ? 'rgba(236, 72, 153, 0.1)' : '#fce7f3', borderRadius: 16, padding: '2rem 1.5rem', boxShadow: '0 2px 12px rgba(236, 72, 153, 0.2)', border: '1px solid #ec4899', textAlign: 'left' }}>
              <h3 style={{ color: '#ec4899', fontWeight: 800, fontSize: '1.15rem', marginBottom: 8 }}>Sprint Planning</h3>
              <ul style={{ color: '#8b5cf6', fontSize: '1rem', margin: 0, paddingLeft: 18 }}>
                <li>2-week iteration cycles</li>
              </ul>
            </div>
            <div style={{ minWidth: 220, background: darkMode ? 'rgba(139, 92, 246, 0.1)' : '#f3e8ff', borderRadius: 16, padding: '2rem 1.5rem', boxShadow: '0 2px 12px rgba(139, 92, 246, 0.2)', border: '1px solid #8b5cf6', textAlign: 'left' }}>
              <h3 style={{ color: '#8b5cf6', fontWeight: 800, fontSize: '1.15rem', marginBottom: 8 }}>Daily Standups</h3>
              <ul style={{ color: '#14b8a6', fontSize: '1rem', margin: 0, paddingLeft: 18 }}>
                <li>Team synchronization</li>
              </ul>
            </div>
            <div style={{ minWidth: 220, background: darkMode ? 'rgba(20, 184, 166, 0.1)' : '#f0fdfa', borderRadius: 16, padding: '2rem 1.5rem', boxShadow: '0 2px 12px rgba(20, 184, 166, 0.2)', border: '1px solid #14b8a6', textAlign: 'left' }}>
              <h3 style={{ color: '#14b8a6', fontWeight: 800, fontSize: '1.15rem', marginBottom: 8 }}>Sprint Review</h3>
              <ul style={{ color: '#ec4899', fontSize: '1rem', margin: 0, paddingLeft: 18 }}>
                <li>Demo & feedback</li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* METHODOLOGY MODULE */}
      <section style={{ padding: '6rem 2rem', background: darkMode ? 'rgba(236, 72, 153, 0.03)' : '#fdf2f8' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
            <h2 style={{ fontSize: '2.5rem', fontWeight: 900, marginBottom: '1rem' }}>Development Methodology</h2>
            <p style={{ color: 'var(--text-secondary)' }}>Agile SCRUM Framework with 2-week sprints</p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem' }}>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#ec4899')}><Assignment fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 1</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 1-2</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>Project Setup</li>
                <li>Define scope and goals</li>
                <li>Literature review</li>
                <li>Architecture design</li>
                <li>Data source identification</li>
              </ul>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#a78bfa')}><Assignment fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 2</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 3-4</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>Database & Planning</li>
                <li>Database schema design</li>
                <li>Data models definition</li>
                <li>UI/UX sketches</li>
                <li>System planning</li>
              </ul>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#14b8a6')}><Psychology fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 3</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 5-6</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>AI Content Analysis</li>
                <li>Pre-trained AI models</li>
                <li>Fake/real detection</li>
                <li>Image/video testing</li>
                <li>Text analysis module</li>
              </ul>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#8b5cf6')}><Public fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 4</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 7-8</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>Tracking & Visualization</li>
                <li>Origin tracing algorithm</li>
                <li>Dashboard creation</li>
                <li>Visualization tools</li>
                <li>Interactive mapping</li>
              </ul>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#f472b6')}><Shield fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 5</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 9-10</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>OSINT Integration</li>
                <li>API connections</li>
                <li>Maltego integration</li>
                <li>Shodan/VirusTotal</li>
                <li>Performance testing</li>
              </ul>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#06b6d4')}><Verified fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Sprint 6</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, marginBottom: '1rem' }}><strong>Week 11-12</strong></p>
              <ul style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, paddingLeft: '1.2rem' }}>
                <li>Final Testing</li>
                <li>System debugging</li>
                <li>Documentation</li>
                <li>User manual</li>
                <li>Demo preparation</li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* TEAM & ORGANIZATION SECTION */}
      <section style={{ padding: '6rem 2rem', background: darkMode ? 'rgba(167, 139, 250, 0.03)' : '#faf5ff' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
            <h2 style={{ fontSize: '2.5rem', fontWeight: 900, marginBottom: '1rem' }}>Team & Organization</h2>
            <p style={{ color: 'var(--text-secondary)' }}>A multidisciplinary team driving DCATS development</p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem' }}>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#ec4899')}><Assignment fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Product Owner</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Vision, backlog prioritization</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#a78bfa')}><Psychology fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Scrum Master</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Agile facilitation, team coordination</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#14b8a6')}><AutoAwesome fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>AI/ML Engineers</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Detection models, algorithm development</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#8b5cf6')}><Public fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Frontend Developers</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>React UI/UX implementation</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#f472b6')}><Shield fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>Backend Developers</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>API, database, integration</p>
            </div>
            <div className="hover-card" style={cardStyle}>
              <div style={iconBoxStyle('#06b6d4')}><Info fontSize="large" /></div>
              <h3 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '1rem' }}>OSINT Specialists</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6 }}>Intelligence gathering, tool integration</p>
            </div>
          </div>
        </div>
      </section>

    </div>
  );
};

export default About;
