import React from 'react';
import { Box, Typography } from '@mui/material';


const Logo = ({ variant = 'full', sx = {} }) => {

    // Locked Brand Colors - Unified to a single "Match Color" for solid branding
    const primaryColor = '#06B6D4'; // Cyber Cyan matches theme
    const shieldFill = "rgba(6, 182, 212, 0.15)";

    return (
        <Box sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 1.5,
            userSelect: 'none',
            ...sx
        }}>
            {/* Geometric Shield Logo Icon */}
            <Box sx={{
                position: 'relative',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 40,
                height: 40,
                filter: 'drop-shadow(0 0 8px rgba(6, 182, 212, 0.6))' // Neon Glow
            }}>
                <svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M20 4L4 10V20C4 28.5 10.5 35 20 38C29.5 35 36 28.5 36 20V10L20 4Z"
                        stroke={primaryColor} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" fill={shieldFill} />
                    <circle cx="20" cy="20" r="6" fill={primaryColor} />
                    <path d="M20 10V14M20 26V30M14 20H10M30 20H26" stroke={primaryColor} strokeWidth="2" strokeLinecap="round" />
                </svg>
            </Box>

            {/* Typography */}
            {variant === 'full' && (
                <Box>
                    <Typography
                        variant="h6"
                        sx={{
                            fontWeight: 900,
                            lineHeight: 1,
                            letterSpacing: '0.1em',
                            fontFamily: '"Inter", "Roboto", sans-serif',
                            display: 'flex',
                            filter: 'drop-shadow(0 0 2px rgba(6, 182, 212, 0.3))'
                        }}
                    >
                        <span style={{
                            background: 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            backgroundClip: 'text'
                        }}>DC</span>
                        <span style={{
                            background: 'linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                            backgroundClip: 'text'
                        }}>ATS</span>
                    </Typography>
                </Box>
            )}


        </Box>
    );
};

export default Logo;
