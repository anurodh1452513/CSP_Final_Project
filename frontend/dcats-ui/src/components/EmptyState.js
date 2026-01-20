import React from 'react';
import { Box, Typography, Button } from '@mui/material';
import { CloudOff } from '@mui/icons-material';

const EmptyState = ({ title, description, actionText, onAction, icon: Icon = CloudOff }) => {
    return (
        <Box
            sx={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                py: 12,
                px: 4,
                textAlign: 'center',
                background: 'rgba(255, 255, 255, 0.4)',
                backdropFilter: 'blur(10px)',
                borderRadius: '24px',
                border: '1px solid rgba(226, 232, 240, 0.8)',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05)',
                animation: 'fadeIn 0.6s ease-out',
                mx: 'auto',
                maxWidth: 600
            }}
        >
            <Box sx={{
                width: 100,
                height: 100,
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: 'linear-gradient(135deg, #F1F5F9 0%, #E2E8F0 100%)',
                mb: 3,
                boxShadow: 'inset 0 2px 4px 0 rgba(0,0,0,0.05)'
            }}>
                <Icon sx={{ fontSize: 48, color: '#64748B' }} />
            </Box>

            <Typography variant="h4" sx={{ fontWeight: 700, color: '#1E293B', mb: 1.5, letterSpacing: '-0.01em' }}>
                {title}
            </Typography>
            <Typography variant="body1" sx={{ color: '#64748B', mb: 4, maxWidth: 450, lineHeight: 1.6, fontSize: '1.1rem' }}>
                {description}
            </Typography>

            {actionText && onAction && (
                <Button
                    variant="contained"
                    onClick={onAction}
                    sx={{
                        px: 5,
                        py: 1.8,
                        borderRadius: '12px',
                        background: 'linear-gradient(135deg, #6366F1 0%, #4F46E5 100%)',
                        boxShadow: '0 10px 15px -3px rgba(99, 102, 241, 0.3)',
                        fontWeight: 700,
                        textTransform: 'none',
                        fontSize: '1rem',
                        '&:hover': {
                            transform: 'translateY(-2px)',
                            boxShadow: '0 20px 25px -5px rgba(99, 102, 241, 0.4)'
                        },
                        transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)'
                    }}
                >
                    {actionText}
                </Button>
            )}
        </Box>
    );
};

export default EmptyState;
