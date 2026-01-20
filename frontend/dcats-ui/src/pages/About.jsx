import React, { useContext } from 'react';
import '../styles/pages/about.css';
import { ThemeContext } from '../context/ThemeContext';
import {
  Visibility, TrackChanges, Lock, Speed, Public, Assessment, CheckCircle
} from '@mui/icons-material';

const About = () => {
  const { darkMode } = useContext(ThemeContext);

  return (
    <div className="about-container" style={{ color: 'var(--text-primary)', background: 'var(--background-default)', minHeight: '100vh', transition: 'all 0.5s ease' }}>
      {/* Hero Section */}
      <section className="about-hero" style={{
        position: 'relative',
        padding: '8rem 2rem 6rem',
        textAlign: 'center',
        background: darkMode
          ? 'radial-gradient(circle at center, #020617 0%, #0F172A 100%)'
          : 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)',
        overflow: 'hidden'
      }}>
        {darkMode && (
          <div style={{
            position: 'absolute',
            top: 0, left: 0, right: 0, bottom: 0,
            background: 'url("https://www.transparenttextures.com/patterns/carbon-fibre.png")',
            opacity: 0.1,
            pointerEvents: 'none'
          }} />
        )}
        <div style={{ position: 'relative', zIndex: 1, maxWidth: '800px', margin: '0 auto', animation: 'fadeIn 0.8s ease-out' }}>
          <h1 style={{ fontSize: '4rem', fontWeight: 800, marginBottom: '1.5rem', color: '#FFFFFF' }}>
            About <span style={{ color: '#FFFFFF' }}>DCATS</span>
          </h1>
          <p style={{ fontSize: '1.5rem', color: '#FFFFFF', lineHeight: 1.4, marginBottom: '2rem', opacity: 0.95, fontWeight: 600 }}>
            Understanding the Digital Content Authenticity and Tracking System
          </p>
        </div>
      </section>

      {/* Project Purpose & Objectives */}
      <section style={{ padding: '6rem 2rem', background: 'var(--background-paper)' }}>
        <div style={{ maxWidth: '1000px', margin: '0 auto' }}>
          <h2 style={{ fontSize: '2.5rem', fontWeight: 700, marginBottom: '1.5rem', color: darkMode ? '#06B6D4' : '#1E293B' }}>System Purpose & Objectives</h2>
          <p style={{ fontSize: '1.1rem', color: darkMode ? '#E6F1FF' : '#444', lineHeight: 1.8, marginBottom: '4rem', textAlign: 'justify', opacity: 0.9 }}>
            DCATS was developed to address the growing challenge of digital content manipulation and misinformation. In an era where deepfakes, AI-generated content, and manipulated media can spread rapidly across platforms, investigators and organizations need reliable tools to verify authenticity and trace content origins. Our system combines advanced AI detection, forensic metadata analysis, and OSINT techniques to provide comprehensive content verification and tracking capabilities.
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
            <div className="hover-card" style={{
              padding: '2.5rem',
              borderRadius: '24px',
              background: darkMode ? 'rgba(0, 243, 255, 0.03)' : '#F8FAFC',
              border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
              backdropFilter: 'blur(10px)'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
                <div style={{ background: '#06B6D4', color: 'white', borderRadius: '50%', padding: '10px', display: 'flex', boxShadow: darkMode ? '0 0 15px rgba(6, 182, 212, 0.5)' : 'none' }}>
                  <TrackChanges style={{ fontSize: '1.5rem' }} />
                </div>
                <h3 style={{ fontSize: '1.5rem', margin: 0, fontWeight: 700, color: darkMode ? '#E6F1FF' : '#1E293B' }}>Mission</h3>
              </div>
              <p style={{ margin: 0, color: darkMode ? '#8892B0' : '#64748B', fontSize: '1.05rem', lineHeight: 1.6 }}>By combining cutting-edge AI detection models with proven forensic methodologies and OSINT techniques, DCATS provides a comprehensive solution for digital content analysis.</p>
            </div>

            <div className="hover-card" style={{
              padding: '2.5rem',
              borderRadius: '24px',
              background: darkMode ? 'rgba(0, 243, 255, 0.03)' : '#F8FAFC',
              border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
              backdropFilter: 'blur(10px)'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
                <div style={{ background: '#06B6D4', color: 'white', borderRadius: '50%', padding: '10px', display: 'flex', boxShadow: darkMode ? '0 0 15px rgba(6, 182, 212, 0.5)' : 'none' }}>
                  <Visibility style={{ fontSize: '1.5rem' }} />
                </div>
                <h3 style={{ fontSize: '1.5rem', margin: 0, fontWeight: 700, color: darkMode ? '#E6F1FF' : '#1E293B' }}>Vision</h3>
              </div>
              <p style={{ margin: 0, color: darkMode ? '#8892B0' : '#64748B', fontSize: '1.05rem', lineHeight: 1.6 }}>Provide global investigators with AI-powered tools that set the standard for digital forensics. We aim to create a safer digital ecosystem where authenticity and truth prevail.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Use Cases */}
      <section style={{ padding: '6rem 2rem', background: 'var(--background-default)' }}>
        <h2 className="section-title" style={{ textAlign: 'center', marginBottom: '4rem', fontSize: '2.5rem', fontWeight: 700, color: darkMode ? '#06B6D4' : '#1E293B' }}>Analysis Vectors</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem', maxWidth: '1200px', margin: '0 auto' }}>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'var(--card-bg)',
            padding: '2rem',
            borderRadius: '16px',
            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid var(--border-color)',
            boxShadow: darkMode ? '0 4px 20px rgba(0, 243, 255, 0.05)' : 'none'
          }}>
            <h3 style={{ fontSize: '1.3rem', marginBottom: '1rem', fontWeight: 700, color: darkMode ? '#00F3FF' : 'var(--primary-color)' }}>Media Verification</h3>
            <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              Verify authenticity of images, videos, and audio files from social media and news sources using neural detection.
            </p>
          </div>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'var(--card-bg)',
            padding: '2rem',
            borderRadius: '16px',
            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid var(--border-color)',
            boxShadow: darkMode ? '0 4px 20px rgba(0, 243, 255, 0.05)' : 'none'
          }}>
            <h3 style={{ fontSize: '1.3rem', marginBottom: '1rem', fontWeight: 700, color: darkMode ? '#00F3FF' : 'var(--secondary-color)' }}>Forensic Tracing</h3>
            <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              Extract deep metadata and trace assets back to original hardware or platform origins for chain-of-custody.
            </p>
          </div>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'var(--card-bg)',
            padding: '2rem',
            borderRadius: '16px',
            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid var(--border-color)',
            boxShadow: darkMode ? '0 4px 20px rgba(0, 243, 255, 0.05)' : 'none'
          }}>
            <h3 style={{ fontSize: '1.3rem', marginBottom: '1rem', fontWeight: 700, color: darkMode ? '#00F3FF' : 'var(--accent-color)' }}>Threat Intelligence</h3>
            <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              Aggregated OSINT feeds providing real-time monitoring of disinformation campaigns across the digital landscape.
            </p>
          </div>

        </div>
      </section>


      {/* Platform Advantages */}
      <section style={{ padding: '6rem 2rem', background: darkMode ? 'rgba(0, 243, 255, 0.02)' : '#E0EBFF', borderRadius: darkMode ? '0' : '48px', margin: darkMode ? '0' : '2rem', borderTop: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : 'none', borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : 'none' }}>
        <div style={{ maxWidth: '800px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.8)' : '#FFFFFF',
            padding: '2rem',
            borderRadius: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '2rem',
            border: darkMode ? '1px solid rgba(56, 189, 248, 0.1)' : '1px solid rgba(0,0,0,0.05)',
            boxShadow: darkMode ? '0 10px 30px rgba(0,0,0,0.2)' : '0 10px 30px rgba(0,0,0,0.03)'
          }}>
            <div style={{ background: darkMode ? 'rgba(6, 182, 212, 0.1)' : '#F8FAFC', padding: '1.2rem', borderRadius: '16px' }}><Lock sx={{ color: '#06B6D4', fontSize: 32 }} /></div>
            <div>
              <h3 style={{ margin: '0 0 0.5rem', color: darkMode ? '#E6F1FF' : '#1E293B', fontSize: '1.3rem', fontWeight: 700 }}>Encrypted Protocols</h3>
              <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.6 }}>All data is encrypted and securely stored. Your investigations remain mission-confidential.</p>
            </div>
          </div>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.8)' : '#FFFFFF',
            padding: '2rem',
            borderRadius: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '2rem',
            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid rgba(0,0,0,0.05)',
            boxShadow: darkMode ? '0 10px 30px rgba(0,0,0,0.2)' : '0 10px 30px rgba(0,0,0,0.03)'
          }}>
            <div style={{ background: darkMode ? 'rgba(16, 185, 129, 0.1)' : '#F8FAFC', padding: '1.2rem', borderRadius: '16px' }}><Speed sx={{ color: '#10B981', fontSize: 32 }} /></div>
            <div>
              <h3 style={{ margin: '0 0 0.5rem', color: darkMode ? '#E6F1FF' : '#1E293B', fontSize: '1.3rem', fontWeight: 700 }}>Real-time Analysis</h3>
              <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.6 }}>Get instant neural results with our AI-powered parallel detection and exhaustive forensic analysis tools.</p>
            </div>
          </div>

          <div className="hover-card" style={{
            background: darkMode ? 'rgba(2, 12, 27, 0.8)' : '#FFFFFF',
            padding: '2rem',
            borderRadius: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '2rem',
            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid rgba(0,0,0,0.05)',
            boxShadow: darkMode ? '0 10px 30px rgba(0,0,0,0.2)' : '0 10px 30px rgba(0,0,0,0.03)'
          }}>
            <div style={{ background: darkMode ? 'rgba(59, 130, 246, 0.1)' : '#F8FAFC', padding: '1.2rem', borderRadius: '16px' }}><Public sx={{ color: '#3B82F6', fontSize: 32 }} /></div>
            <div>
              <h3 style={{ margin: '0 0 0.5rem', color: darkMode ? '#E6F1FF' : '#1E293B', fontSize: '1.3rem', fontWeight: 700 }}>Cross-Platform Tracking</h3>
              <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.6 }}>Track content propagation across TikTok, Instagram, Facebook, YouTube, Twitter, and adversarial networks.</p>
            </div>
          </div>

        </div>
      </section>

      {/* Team */}
      <section style={{ padding: '6rem 2rem', background: 'var(--background-paper)' }}>
        <h2 className="section-title" style={{ textAlign: 'center', marginBottom: '4rem', fontSize: '3rem', fontWeight: 900, color: darkMode ? '#06B6D4' : '#1E293B' }}>Team & Organization</h2>
        <div className="team-grid" style={{
          display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem', maxWidth: '1200px', margin: '0 auto', textAlign: 'center'
        }}>
          {[
            { role: "Product Owner", desc: "Vision, mission parameters, backlog priority" },
            { role: "Scrum Master", desc: "Agile flow, neural team synchronization" },
            { role: "AI/ML Engineers", desc: "Detection models, adversarial algorithm development" },
            { role: "Frontend Unit", desc: "UI/UX strategic implementation" },
            { role: "Backend Unit", desc: "Core API, secure database neural links" },
            { role: "OSINT Unit", desc: "Intelligence gathering, global tool integration" }
          ].map((member, i) => (
            <div key={i} className="hover-card" style={{
              background: darkMode ? 'rgba(0,0,0,0.2)' : '#FFFFFF',
              padding: '2.5rem',
              borderRadius: '24px',
              border: darkMode ? '1px solid rgba(255,255,255,0.05)' : '1px solid #f0f0f0',
              boxShadow: darkMode ? 'inset 0 0 20px rgba(0,0,0,0.5)' : '0 4px 6px -1px rgba(0, 0, 0, 0.05)'
            }}>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: darkMode ? '#06B6D4' : '#334155', marginBottom: '0.5rem' }}>{member.role.toUpperCase()}</h3>
              <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.95rem' }}>{member.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Development Methodology - Detailed Roadmap */}
      <section style={{ padding: '6rem 2rem', background: 'var(--background-default)', borderTop: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : 'none' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
            <h2 style={{ fontSize: '3rem', fontWeight: 900, color: darkMode ? '#06B6D4' : '#1E293B', marginBottom: '1rem' }}>Development Methodology</h2>
            <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Agile SCRUM Framework with 2-week sprints</p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '2.5rem' }}>
            {[
              {
                sprint: "Sprint 1", time: "Week 1-2", title: "Project Setup",
                tasks: ["Define scope and goals", "Literature review", "Architecture design", "Data source identification"]
              },
              {
                sprint: "Sprint 2", time: "Week 3-4", title: "Database & Planning",
                tasks: ["Database schema design", "Data models definition", "UI/UX sketches", "System planning"]
              },
              {
                sprint: "Sprint 3", time: "Week 5-6", title: "AI Content Analysis",
                tasks: ["Pre-trained AI models", "Fake/real detection", "Image/video testing", "Text analysis module"]
              },
              {
                sprint: "Sprint 4", time: "Week 7-8", title: "Tracking & Visualization",
                tasks: ["Origin tracing algorithm", "Dashboard creation", "Visualization tools", "Interactive mapping"]
              },
              {
                sprint: "Sprint 5", time: "Week 9-10", title: "OSINT Integration",
                tasks: ["API connections", "Maltego integration", "Shodan/VirusTotal", "Performance testing"]
              },
              {
                sprint: "Sprint 6", time: "Week 11-12", title: "Final Testing",
                tasks: ["System debugging", "Documentation", "User manual", "Demo preparation"]
              }
            ].map((item, i) => (
              <div key={i} className="hover-card" style={{
                background: darkMode ? 'rgba(2, 12, 27, 0.6)' : '#FFFFFF',
                padding: '2.5rem',
                borderRadius: '24px',
                border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                boxShadow: darkMode ? '0 10px 30px rgba(0,0,0,0.2)' : '0 10px 30px rgba(0,0,0,0.03)',
                position: 'relative',
                overflow: 'hidden'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
                  <div style={{ background: 'rgba(6, 182, 212, 0.1)', color: '#06B6D4', padding: '6px 16px', borderRadius: '50px', fontSize: '0.85rem', fontWeight: 700 }}>{item.sprint}</div>
                  <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 600 }}>{item.time}</div>
                </div>
                <h3 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '1.5rem', color: darkMode ? '#E6F1FF' : '#1E293B' }}>{item.title}</h3>
                <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {item.tasks.map((task, j) => (
                    <li key={j} style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '1rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                      <CheckCircle style={{ color: '#22C55E', fontSize: '1.2rem' }} /> {task}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Agile SCRUM Methodology */}
      <section style={{
        padding: '6rem 2rem',
        background: darkMode
          ? 'linear-gradient(135deg, #020617 0%, #0F172A 100%)'
          : 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)'
      }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{
            background: darkMode ? 'rgba(15, 23, 42, 0.6)' : 'rgba(255, 255, 255, 0.9)',
            borderRadius: '32px',
            padding: '4rem',
            border: darkMode ? '1px solid rgba(6, 182, 212, 0.3)' : '1px solid rgba(255, 255, 255, 0.5)',
            textAlign: 'center',
            boxShadow: '0 20px 50px rgba(0,0,0,0.1)',
            backdropFilter: 'blur(10px)'
          }}>
            <h2 style={{
              fontSize: '2.5rem',
              fontWeight: 900,
              color: darkMode ? '#06B6D4' : '#1E293B',
              marginBottom: '1.5rem',
              letterSpacing: '-0.02em'
            }}>
              Agile/SCRUM Methodology
            </h2>
            <p style={{
              fontSize: '1.25rem',
              maxWidth: '800px',
              margin: '0 auto 4rem',
              lineHeight: 1.6,
              color: darkMode ? '#94A3B8' : '#475569',
              fontWeight: 600
            }}>
              DCATS is developed using the Agile/SCRUM framework, emphasizing rapid iteration, continuous security auditing, and stakeholder transparency through 2-week mission cycles.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
              {[
                { title: "Sprint Planning", icon: <TrackChanges />, desc: "Tactical prioritization of forensic modules and security patches." },
                { title: "Daily Sync", icon: <Speed />, desc: "Rapid synchronization of AI logic and frontend HUD updates." },
                { title: "Sprint Retro", icon: <Assessment />, desc: "Deep-level review of performance metrics and user feedback." }
              ].map((item, i) => (
                <div key={i} style={{
                  padding: '2rem',
                  borderRadius: '20px',
                  background: darkMode ? 'rgba(2, 12, 27, 0.8)' : '#FFFFFF',
                  border: darkMode ? '1px solid rgba(6, 182, 212, 0.2)' : '1px solid #E2E8F0',
                  textAlign: 'left',
                  boxShadow: '0 4px 15px rgba(0,0,0,0.05)'
                }}>
                  <div style={{
                    color: '#06B6D4',
                    marginBottom: '1rem',
                    background: 'rgba(6, 182, 212, 0.1)',
                    width: 'fit-content',
                    padding: '12px',
                    borderRadius: '12px'
                  }}>
                    {item.icon}
                  </div>
                  <h3 style={{ fontSize: '1.3rem', fontWeight: 700, color: darkMode ? '#E6F1FF' : '#1E293B', marginBottom: '0.75rem' }}>{item.title}</h3>
                  <p style={{ margin: 0, fontSize: '1rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </div >
  );
};



export default About;
