import React, { useEffect, useContext } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { toast } from 'react-toastify';
import { Box, CircularProgress, Typography } from '@mui/material';

const GitHubCallback = () => {
    const { githubLogin } = useContext(AuthContext);
    const navigate = useNavigate();
    const location = useLocation();

    useEffect(() => {
        const handleCallback = async () => {
            const searchParams = new URLSearchParams(location.search);
            const code = searchParams.get('code');
            const error = searchParams.get('error');

            if (error) {
                toast.error("GitHub access denied");
                navigate('/login');
                return;
            }

            if (!code) {
                navigate('/login');
                return;
            }

            try {
                // Default role is USER, but could be passed in state if needed
                await githubLogin(code, 'USER');
                toast.success('Successfully logged in with GitHub!');
                navigate('/dashboard');
            } catch (err) {
                console.error("GitHub login error:", err);
                toast.error(err.response?.data?.error || "GitHub login failed");
                navigate('/login');
            }
        };

        handleCallback();
    }, [location, githubLogin, navigate]);

    return (
        <Box sx={{
            height: '100vh',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'var(--bg-body)'
        }}>
            <CircularProgress size={60} thickness={4} sx={{ color: 'var(--primary-color)', mb: 3 }} />
            <Typography variant="h6" sx={{ color: 'var(--text-primary)' }}>
                Authenticating with GitHub...
            </Typography>
        </Box>
    );
};

export default GitHubCallback;
