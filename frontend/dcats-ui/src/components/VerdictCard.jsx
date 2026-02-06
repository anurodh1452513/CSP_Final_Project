import React from 'react';
import { Check, WarningOutlined, Info } from '@mui/icons-material';
import './VerdictCard.css';

/**
 * VerdictCard Component
 * 
 * Displays comprehensive verdict information from tutor's 6-scenario framework:
 * - Verdict with color coding (red/green - binary system, PPO-2.0)
 * - Scenario (A1-A4, R1-R2)
 * - Confidence score
 * - Detailed reason/explanation
 * - Forensic markers detected
 * - Content origin classification (SYNTHETIC, AUTHENTIC, UNKNOWN)
 * - Provenance status
 * - False positive risk assessment
 * - Forensic notes (interpretation layers)
 * 
 * Props:
 *   - verdict: string ("AI_GENERATED", "AUTHENTIC")
 *   - color: string ("red", "green")
 *   - scenario: string ("A1"-"A4", "R1"-"R2")
 *   - reason: string (detailed explanation)
 *   - confidence: number (0-100)
 *   - platformDetected: string (detected AI platform, if any)
 *   - forensicMarkers: object (forensic detection flags)
 *   - contentOriginClass: string ("SYNTHETIC_CONFIRMED", "REAL_WORLD_POSSIBLE", "AUTHENTIC_VERIFIED")
 *   - provenanceStatus: string ("VERIFIED", "LOST_BY_TRANSFORMATION", "ABSENT")
 *   - falsePositiveRisk: string ("LOW", "MEDIUM", "HIGH")
 *   - forensicNotes: array of strings (explanation notes)
 */
const VerdictCard = ({
  verdict,
  color,
  scenario,
  reason,
  confidence,
  neural_confidence,
  neuralArtifactConfidence,
  platformDetected,
  forensicMarkers = {},
  contentOriginClass,
  provenanceStatus,
  falsePositiveRisk,
  forensicNotes = []
}) => {
  // IMMEDIATE DEBUG LOGGING - TOP OF COMPONENT
  console.log('🔍🔍🔍 VerdictCard COMPONENT LOADED!');
  console.log('🔍 VerdictCard PROPS:', {
    verdict,
    confidence,
    neural_confidence,
    neuralArtifactConfidence,
    contentOriginClass
  });

  const actualConfidence = confidence || neural_confidence || neuralArtifactConfidence || 0;
  console.log('🔍 VerdictCard ACTUAL CONFIDENCE:', actualConfidence);
  console.log('🔍 VerdictCard CONTENT ORIGIN CLASS:', contentOriginClass);
  // Map verdict to display text
  const normalizedVerdict = (verdict || '').toUpperCase();
  const verdictText = {
    'AI_GENERATED': 'AI GENERATED',
    'AUTHENTIC': 'AUTHENTIC',
    'INDETERMINATE': 'INDETERMINATE',
    'UNKNOWN': 'UNKNOWN'
  };

  // Map scenario to description (PPO-2.0 Binary System)
  const scenarioDesc = {
    'A1': 'C2PA Cryptographic AI Proof',
    'A2': 'Known AI Platform Attribution',
    'A3': 'Screenshot + Neural ≥90%',
    'A4': 'Structural Camera Impossibility',
    'R1': 'Verified Real Camera Hardware/EXIF',
    'R2': 'Default Path (No AI signals = AUTHENTIC)'
  };

  // Get color class - PPO-2.0 Binary System (RED=AI_GENERATED, GREEN=AUTHENTIC only)
  const getColorClass = (c) => {
    const colorLower = (c || '').toLowerCase();
    if (colorLower === 'green' || colorLower === '#10b981' || colorLower === '#2e7d32') {
      return 'verdict-green';
    }
    // All other colors default to red (AI_GENERATED per PPO-2.0)
    return 'verdict-red';
  };

  // Get icon for verdict - Binary System with neutral fallback
  const getIcon = (c, v) => {
    const colorLower = (c || '').toLowerCase();
    const verdictUpper = (v || '').toUpperCase();

    if (colorLower === 'green' || colorLower === '#10b981' || colorLower === '#2e7d32' || verdictUpper === 'AUTHENTIC') {
      return <Check sx={{ fontSize: '3rem', color: '#10B981' }} />;
    }

    if (colorLower === 'red' || colorLower === '#dc2626' || colorLower === '#ef4444' || verdictUpper === 'AI_GENERATED') {
      return <WarningOutlined sx={{ fontSize: '3rem', color: '#DC2626' }} />;
    }

    return <Info sx={{ fontSize: '3rem', color: '#6366F1' }} />;
  };

  return (
    <div className={`verdict-card ${getColorClass(color)}`}>
      {/* Header with icon and main verdict */}
      <div className="verdict-header">
        <div className="verdict-icon">
          {getIcon(color, verdict)}
        </div>
        <div className="verdict-main">
          <h2 className="verdict-title">{verdictText[normalizedVerdict] || normalizedVerdict || 'PENDING'}</h2>
          <p className="verdict-subtitle">Content Origin Analysis</p>
        </div>
      </div>

      {/* Scenario and Confidence */}
      <div className="verdict-meta">
        {scenario && (
          <div className="meta-item">
            <span className="meta-label">Detection Path:</span>
            <span className="meta-value">
              {scenario} - {scenarioDesc[scenario] || 'Unknown'}
            </span>
          </div>
        )}
        {confidence !== undefined && confidence !== null && (
          <div className="meta-item">
            <span className="meta-label">Neural Artifact Score:</span>
            <div className="confidence-bar-container">
              {(() => {
                const numericConfidence = Number(confidence) || 0;
                const score = numericConfidence <= 1.0 ? numericConfidence * 100 : numericConfidence;
                const formatted = score.toFixed(1);
                const displayValue = (score > 0 && formatted === '0.0') ? '0.1' : formatted;
                return (
                  <>
                    <div className="confidence-bar" style={{ width: `${Math.min(score, 100)}%` }} />
                    <span className="meta-value">{displayValue}% (Advisory Only)</span>
                  </>
                );
              })()}
            </div>
          </div>
        )}
      </div>

      {/* Detailed Reason */}
      {reason && (
        <div className="verdict-reason-section">
          <h3 className="reason-title">Analysis Reason</h3>
          <p className="reason-text">{reason}</p>
        </div>
      )}

      {/* Platform Detection */}
      {platformDetected && (
        <div className="verdict-platform">
          <span className="platform-label">📍 Detected Source:</span>
          <span className="platform-value">{platformDetected}</span>
        </div>
      )}

      {/* Interpretation Layers - NEW FIELDS */}
      <div className="verdict-interpretation">
        <h3 className="interpretation-title">Forensic Interpretation Layers</h3>

        {(contentOriginClass || confidence !== undefined || neural_confidence !== undefined || neuralArtifactConfidence !== undefined) && (
          <div className="interpretation-item">
            <span className="interpretation-label">Content Origin:</span>
            <span className="interpretation-value">
              {/* Trust backend verdict - simplified logic */}
              {(() => {
                // For AI_GENERATED verdict
                if (verdict === 'AI_GENERATED') {
                  if (contentOriginClass === 'SYNTHETIC_CONFIRMED') return '🤖 Synthetic Confirmed';
                  if (contentOriginClass === 'AI_GENERATED') return '🤖 AI Generated';
                  return '🤖 AI Generated';
                }

                // For AUTHENTIC verdict
                if (verdict === 'AUTHENTIC') {
                  if (contentOriginClass === 'AUTHENTIC_VERIFIED') return '✅ Authentic Verified';
                  if (contentOriginClass === 'AUTHENTIC') return '✅ Authentic';
                  if (contentOriginClass === 'REAL_WORLD_POSSIBLE') return '✅ Real World Possible';
                  return '✅ Authentic';
                }

                // Fallback (should not happen with binary verdicts)
                return contentOriginClass || 'Unknown';
              })()}
            </span>
          </div>
        )}

        {provenanceStatus && (
          <div className="interpretation-item">
            <span className="interpretation-label">Provenance Status:</span>
            <span className="interpretation-value">
              {provenanceStatus === 'VERIFIED' && '✓ Verified'}
              {provenanceStatus === 'LOST_BY_TRANSFORMATION' && '⚠️ Lost by Transformation'}
              {provenanceStatus === 'ABSENT' && '✗ Absent'}
            </span>
          </div>
        )}

        {/* External Attributions */}
        {forensicMarkers.external_signals && Object.keys(forensicMarkers.external_signals).length > 0 && (
          <div className="interpretation-item external-sources">
            <span className="interp-label">EXTERNAL AGENTS:</span>
            <div className="external-chips">
              {forensicMarkers.external_signals.hive_score !== undefined && (
                <span className="external-chip">Hive: {(forensicMarkers.external_signals.hive_score * 100).toFixed(0)}%</span>
              )}
              {forensicMarkers.external_signals.eden_score !== undefined && (
                <span className="external-chip">Eden AI: {(forensicMarkers.external_signals.eden_score * 100).toFixed(0)}%</span>
              )}
            </div>
          </div>
        )}

        {falsePositiveRisk && (
          <div className="interpretation-item">
            <span className="interpretation-label">False Positive Risk:</span>
            <span className={`interpretation-value risk-${falsePositiveRisk.toLowerCase()}`}>
              {falsePositiveRisk === 'LOW' && '🟢 Low'}
              {falsePositiveRisk === 'MEDIUM' && '🟡 Medium'}
              {falsePositiveRisk === 'HIGH' && '🔴 High'}
            </span>
          </div>
        )}
      </div>

      {/* Forensic Notes - Explanation Layer */}
      {forensicNotes && forensicNotes.length > 0 && (
        <div className="verdict-forensic-notes">
          <h3 className="notes-title">💡 Forensic Notes</h3>
          <ul className="notes-list">
            {forensicNotes.map((note, idx) => (
              <li key={idx} className="note-item">{note}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Forensic Markers */}
      {Object.keys(forensicMarkers).length > 0 && (
        <div className="verdict-markers">
          <h3 className="markers-title">Forensic Indicators</h3>
          <div className="markers-grid">
            {forensicMarkers.has_bayer_pattern && (
              <div className="marker-item marker-camera">
                <span className="marker-icon">📷</span>
                <span className="marker-name">Bayer Pattern</span>
                <span className="marker-hint">Camera CFA</span>
              </div>
            )}
            {forensicMarkers.has_sensor_noise && (
              <div className="marker-item marker-camera">
                <span className="marker-icon">🔊</span>
                <span className="marker-name">Sensor Noise</span>
                <span className="marker-hint">Camera signature</span>
              </div>
            )}
            {forensicMarkers.has_camera_pipeline && (
              <div className="marker-item marker-camera">
                <span className="marker-icon">⚙️</span>
                <span className="marker-name">ISP Pipeline</span>
                <span className="marker-hint">Camera processing</span>
              </div>
            )}
            {forensicMarkers.has_diffusion_artifacts && (
              <div className="marker-item marker-ai">
                <span className="marker-icon">🤖</span>
                <span className="marker-name">Diffusion Artifacts</span>
                <span className="marker-hint">AI generation</span>
              </div>
            )}
          </div>
        </div>
      )}

    </div>
  );
};

export default VerdictCard;
