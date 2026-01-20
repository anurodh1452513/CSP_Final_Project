import { Link } from 'react-router-dom';
import "../styles/components/footer.css";
import SecurityIcon from '@mui/icons-material/Security';
import SpeedIcon from '@mui/icons-material/Speed';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import EmailIcon from '@mui/icons-material/Email';
import GitHubIcon from '@mui/icons-material/GitHub';
import CodeIcon from '@mui/icons-material/Code'; // Using Code icon for GitLab
import KeyboardDoubleArrowUpIcon from '@mui/icons-material/KeyboardDoubleArrowUp';
import { Box, Tooltip } from '@mui/material';
import { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import { RotatingShield, GlowingSignal } from './AnimatedIcons';
import { ThemeContext } from '../context/ThemeContext';

export default function Footer() {
  const { user } = useContext(AuthContext);
  const { darkMode } = useContext(ThemeContext);

  return (
    <div className="footer-wrapper" style={{ background: 'var(--footer-bg)', transition: 'background 0.3s ease' }}>
      {/* Trust Cards Section */}
      <div className="trust-cards-container" style={{ maxWidth: 1200, margin: '0 auto', padding: '3rem 2rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem' }}>

        <div style={{ background: 'var(--footer-trust-bg)', border: `1px solid var(--border-color)`, borderRadius: '12px', padding: '2rem', display: 'flex', gap: '1rem' }}>
          <SecurityIcon style={{ color: 'var(--primary-color)', fontSize: '2rem' }} />
          <div>
            <h4 style={{ color: 'var(--primary-color)', margin: '0 0 0.5rem' }}>Secure Processing</h4>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', margin: 0, lineHeight: 1.5 }}>Files are encrypted on delivery and deleted after analysis.</p>
          </div>
        </div>

        <div style={{ background: 'var(--footer-trust-bg)', border: `1px solid var(--border-color)`, borderRadius: '12px', padding: '2rem', display: 'flex', gap: '1rem' }}>
          <SpeedIcon style={{ color: 'var(--accent-blue)', fontSize: '2rem' }} />
          <div>
            <h4 style={{ color: 'var(--accent-blue)', margin: '0 0 0.5rem' }}>Fast Analysis</h4>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', margin: 0, lineHeight: 1.5 }}>Multi-threaded processing for sub-second results.</p>
          </div>
        </div>

        <div style={{ background: 'var(--footer-trust-bg)', border: `1px solid var(--border-color)`, borderRadius: '12px', padding: '2rem', display: 'flex', gap: '1rem' }}>
          <WarningAmberIcon style={{ color: 'var(--accent-violet)', fontSize: '2rem' }} />
          <div>
            <h4 style={{ color: 'var(--accent-violet)', margin: '0 0 0.5rem' }}>Privacy Notice</h4>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', margin: 0, lineHeight: 1.5 }}>Always ask consent before scanning private content.</p>
          </div>
        </div>

      </div>

      <footer className="footer" style={{
        padding: '4rem 2rem 2rem',
        background: 'var(--background-paper)',
        transition: 'all 0.3s ease'
      }}>

        {/* Legal Notice Banner */}
        <div className="legal-banner">
          <WarningAmberIcon style={{ color: 'var(--warning)' }} />
          <span style={{ color: 'var(--text-secondary)' }}>
            <strong style={{ color: 'var(--warning)' }}>Notice:</strong> This platform is designed for authorized forensic investigations and digital analysis. All activities are logged and monitored. Unauthorized access or misuse is strictly prohibited and may result in legal action.
          </span>
        </div>

        <div className="footer-top">
          <div className="footer-section" style={{ maxWidth: 300 }}>
            <h3>DCATS</h3>
            <p style={{ lineHeight: 1.6, fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
              Digital Content Authenticity and Tracking System (DCATS).
              Pioneering digital content integrity through advanced AI forensics and cryptographically-secure authenticity tracking.
            </p>
            <div className="footer-social-icons">
              <a href="mailto:contact@dcats.com" className="footer-social-link" title="Email Us"><EmailIcon fontSize="small" /></a>
              <a href="https://github.com/dcats" target="_blank" rel="noopener noreferrer" className="footer-social-link" title="GitHub"><GitHubIcon fontSize="small" /></a>
              <a href="https://gitlab.com/dcats" target="_blank" rel="noopener noreferrer" className="footer-social-link" title="GitLab"><CodeIcon fontSize="small" /></a>
            </div>
          </div>

          <div className="footer-section">
            <h4>Quick Links</h4>
            <ul className="footer-links-list">
              <li><Link to="/" className="footer-link">Home</Link></li>
              <li><Link to="/about" className="footer-link">About</Link></li>
              <li><Link to="/scan" className="footer-link">Scan Content</Link></li>
              <li><Link to="/dashboard" className="footer-link">Dashboard</Link></li>
            </ul>
          </div>

          <div className="footer-section">
            <h4>Resource</h4>
            <ul className="footer-links-list">
              <li><Link to="/docs" className="footer-link">Documentation</Link></li>
              <li><Link to="/api-docs" className="footer-link">API Access</Link></li>
              <li><Link to="/guide" className="footer-link">User Guide</Link></li>
              <li><Link to="/report-issue" className="footer-link">Report Issue</Link></li>
            </ul>
          </div>

          <div className="footer-section">
            <h4>Legal</h4>
            <ul className="footer-links-list">
              <li><Link to="/privacy" className="footer-link">Privacy Policy</Link></li>
              <li><Link to="/terms" className="footer-link">Terms & Conditions</Link></li>
              <li><Link to="/data-policy" className="footer-link">Data Policy</Link></li>
            </ul>
          </div>
        </div>

        <div className="footer-bottom" style={{ maxWidth: 1200, margin: '4rem auto 0', paddingTop: '2rem', textAlign: 'center', fontSize: '0.85rem' }}>
          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '2rem', marginBottom: '1.5rem' }}>
            {user && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 3, opacity: 0.8 }}>
                <Tooltip title="Core AI Engine: ACTIVE">
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#10B981', boxShadow: '0 0 8px #10B981' }} />
                    <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)', letterSpacing: '0.02em' }}>AI Core</span>
                  </Box>
                </Tooltip>

                <RotatingShield size={20} color={darkMode ? "#06B6D4" : "#1E88E5"} />

                <Tooltip title="Database Nodes: SYNCING">
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <GlowingSignal size={14} color={darkMode ? "#06B6D4" : "#1E88E5"} />
                    <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)', letterSpacing: '0.02em' }}>DB Sync</span>
                  </Box>
                </Tooltip>
              </Box>
            )}
          </div>
          <span style={{ color: 'var(--text-secondary)' }}>
            © {new Date().getFullYear()} DCATS - Digital Content Authenticity and Tracking System. All rights reserved.
          </span>
          <button
            onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
            className="scroll-to-top"
            title="Scroll to Top"
          >
            <KeyboardDoubleArrowUpIcon />
          </button>
        </div>
      </footer>
    </div>
  );
}
