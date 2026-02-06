import React from 'react';
import './VerdictBanner.css';

/**
 * CRITICAL: This component ONLY reads verdict and color from backend.
 * It NEVER calculates or overrides the verdict.
 */
const VerdictBanner = ({ verdict, color, neuralConfidence, reason }) => {
    // Map backend color to CSS class - Show green for authentic content, red only for high AI confidence
    const getColorClass = (color) => {
        const normalizedColor = (color || '').toUpperCase();

        if (normalizedColor === 'GREEN' || normalizedColor === '#10B981' || normalizedColor === '#2E7D32') {
            return 'verdict-green';
        }

        // All non-green colors map to red (AI_GENERATED per PPO-2.0)
        return 'verdict-red';
    };

    // Map verdict to banner text - Show AUTHENTIC for authentic content, AI GENERATED only for actual AI content
    const getBannerText = (verdict) => {
        const normalizedVerdict = (verdict || '').toUpperCase().trim();

        if (normalizedVerdict === 'AUTHENTIC') {
            return 'CONTENT ORIGIN ANALYSIS: AUTHENTIC';
        }

        if (normalizedVerdict === 'AI_GENERATED') {
            return 'CONTENT ORIGIN ANALYSIS: AI GENERATED';
        }

        return `CONTENT ORIGIN ANALYSIS: ${normalizedVerdict || 'INCONCLUSIVE'}`;
    };

    return (
        <div className={`verdict-banner ${getColorClass(color)}`}>
            <h2 className="verdict-title">
                {getBannerText(verdict)}
            </h2>

            {reason && (
                <p className="verdict-reason">{reason}</p>
            )}

            {/* Neural confidence is INFORMATIONAL only */}
            {neuralConfidence !== undefined && (
                <p className="verdict-confidence">
                    Neural similarity: {(() => {
                        const numericConfidence = Number(neuralConfidence) || 0;
                        // Handle both fractional (0.01) and percentage (1.0) inputs
                        const score = numericConfidence <= 1.0 ? numericConfidence * 100 : numericConfidence;
                        // Use toFixed(1) but ensure we don't show 0.0 if score > 0
                        const formatted = score.toFixed(1);
                        return (score > 0 && formatted === '0.0') ? '0.1' : formatted;
                    })()}%
                    <br />
                    <span className="confidence-advisory">
                        (This signal is advisory and does not determine verdict)
                    </span>
                </p>
            )}
        </div>
    );
};

export default VerdictBanner;