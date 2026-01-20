import React from 'react';
import { Box } from '@mui/material';

export const RotatingShield = ({ size = 24, color = '#38BDF8' }) => (
    <Box sx={{ display: 'inline-flex', animation: 'spin 10s linear infinite' }}>
        <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
            <path d="M12 2L4 5V11C4 16.1 7.4 20.8 12 22C16.6 20.8 20 16.1 20 11V5L12 2Z"
                stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M12 7V12" stroke={color} strokeWidth="2" strokeLinecap="round" />
            <circle cx="12" cy="15" r="1" fill={color} />
        </svg>
        <style>{`
      @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    `}</style>
    </Box>
);

export const PulsingRadar = ({ size = 24, color = '#38BDF8' }) => (
    <Box sx={{ display: 'inline-flex', position: 'relative' }}>
        <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="9" stroke={color} strokeWidth="1" strokeDasharray="2 2" />
            <path d="M12 12L12 3" stroke={color} strokeWidth="2" strokeLinecap="round">
                <animateTransform attributeName="transform" type="rotate" from="0 12 12" to="360 12 12" dur="3s" repeatCount="indefinite" />
            </path>
            <circle cx="12" cy="12" r="2" fill={color} />
        </svg>
        <Box sx={{
            position: 'absolute',
            width: '100%',
            height: '100%',
            borderRadius: '50%',
            border: `1px solid ${color}`,
            animation: 'pulse-radar 2s infinite ease-out'
        }} />
        <style>{`
      @keyframes pulse-radar {
        0% { transform: scale(1); opacity: 0.8; }
        100% { transform: scale(1.5); opacity: 0; }
      }
    `}</style>
    </Box>
);

export const GlowingSignal = ({ size = 24, color = '#38BDF8' }) => (
    <Box sx={{ display: 'inline-flex' }}>
        <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
            <path d="M1 12C1 12 5 4 12 4C19 4 23 12 23 12C23 12 19 20 12 20C5 20 1 12 1 12Z"
                stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <circle cx="12" cy="12" r="3" fill={color}>
                <animate attributeName="opacity" values="0.3;1;0.3" dur="1.5s" repeatCount="indefinite" />
            </circle>
        </svg>
    </Box>
);
