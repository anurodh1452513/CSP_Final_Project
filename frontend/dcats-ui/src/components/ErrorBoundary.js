import React from 'react';
import { Box, Typography, Button, Container } from '@mui/material';
import { ErrorOutline, Refresh } from '@mui/icons-material';

class ErrorBoundary extends React.Component {
    constructor(props) {
        super(props);
        this.state = { hasError: false, error: null };
    }

    static getDerivedStateFromError(error) {
        return { hasError: true, error };
    }

    componentDidCatch(error, errorInfo) {
        console.error("Uncaught error:", error, errorInfo);
    }

    handleReset = () => {
        window.location.href = '/';
    };

    render() {
        if (this.state.hasError) {
            return (
                <Container maxWidth="md">
                    <Box
                        sx={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            justifyContent: 'center',
                            minHeight: '80vh',
                            textAlign: 'center',
                            py: 8,
                            animation: 'fadeIn 0.5s ease-out'
                        }}
                    >
                        <Box sx={{
                            width: 120,
                            height: 120,
                            borderRadius: '50%',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            background: 'rgba(239, 68, 68, 0.1)',
                            mb: 4,
                            animation: 'pulse 2s infinite'
                        }}>
                            <ErrorOutline sx={{ fontSize: 60, color: '#EF4444' }} />
                        </Box>

                        <Typography variant="h2" gutterBottom sx={{
                            fontWeight: 700,
                            color: '#1E293B',
                            letterSpacing: '-0.02em',
                            fontSize: { xs: '2rem', md: '3rem' }
                        }}>
                            System Interface Error
                        </Typography>

                        <Typography variant="h5" sx={{
                            color: '#64748B',
                            mb: 6,
                            maxWidth: 600,
                            lineHeight: 1.6
                        }}>
                            An unexpected forensic engine error occurred. The system state has been preserved.
                            You can attempt to recovery the current view or return to safety.
                        </Typography>

                        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', justifyContent: 'center' }}>
                            <Button
                                variant="contained"
                                size="large"
                                startIcon={<Refresh />}
                                onClick={() => window.location.reload()}
                                sx={{
                                    px: 4,
                                    py: 1.5,
                                    borderRadius: '12px',
                                    background: 'linear-gradient(135deg, #6366F1 0%, #4F46E5 100%)',
                                    boxShadow: '0 10px 15px -3px rgba(99, 102, 241, 0.3)',
                                    fontWeight: 700,
                                    '&:hover': {
                                        transform: 'translateY(-2px)',
                                        boxShadow: '0 20px 25px -5px rgba(99, 102, 241, 0.4)'
                                    }
                                }}
                            >
                                Recover Session
                            </Button>
                            <Button
                                variant="outlined"
                                size="large"
                                onClick={this.handleReset}
                                sx={{
                                    px: 4,
                                    py: 1.5,
                                    borderRadius: '12px',
                                    borderColor: '#E2E8F0',
                                    color: '#64748B',
                                    fontWeight: 700,
                                    borderWidth: '2px',
                                    '&:hover': {
                                        borderColor: '#CBD5E1',
                                        background: '#F8FAFC',
                                        transform: 'translateY(-2px)',
                                        borderWidth: '2px'
                                    }
                                }}
                            >
                                Security Exit
                            </Button>
                        </Box>

                        {process.env.NODE_ENV === 'development' && (
                            <Box sx={{
                                mt: 8,
                                textAlign: 'left',
                                p: 3,
                                bgcolor: '#0F172A',
                                borderRadius: 4,
                                width: '100%',
                                overflowX: 'auto',
                                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                            }}>
                                <Typography variant="caption" sx={{ fontFamily: 'monospace', color: '#818CF8', mb: 1, display: 'block' }}>
                                    Stack Trace Debug:
                                </Typography>
                                <Typography variant="caption" sx={{ fontFamily: 'Courier New, monospace', color: '#FCA5A5' }}>
                                    {this.state.error && this.state.error.toString()}
                                </Typography>
                            </Box>
                        )}
                    </Box>
                </Container>
            );
        }

        return this.props.children;
    }
}

export default ErrorBoundary;
