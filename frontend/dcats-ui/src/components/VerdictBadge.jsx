import React from 'react';
import { getVerdictUI, validateVerdictColor } from '../services/verdictUI';

const VerdictBadge = ({ verdict }) => {
  const ui = getVerdictUI(verdict);

  // Safety validation - on error, display AI_GENERATED (red) as per PPO-2.0 binary system
  try {
    validateVerdictColor(verdict, ui.hex);
  } catch (error) {
    console.error("Verdict color validation failed:", error);
    // PPO-2.0: Display AI_GENERATED (red) for any validation error
    return (
      <div style={{
        backgroundColor: "#D32F2F",
        color: "#fff",
        padding: "8px 14px",
        borderRadius: "6px",
        fontWeight: "bold",
        display: "inline-flex",
        alignItems: "center",
        gap: "8px"
      }}>
        <span>⚠️</span>
        <span>AI GENERATED</span>
      </div>
    );
  }

  return (
    <div
      style={{
        backgroundColor: ui.color,
        color: "#fff",
        padding: "8px 14px",
        borderRadius: "6px",
        fontWeight: "bold",
        display: "inline-flex",
        alignItems: "center",
        gap: "8px"
      }}
    >
      <span>{ui.icon}</span>
      <span>{ui.label}</span>
    </div>
  );
};

export default VerdictBadge;