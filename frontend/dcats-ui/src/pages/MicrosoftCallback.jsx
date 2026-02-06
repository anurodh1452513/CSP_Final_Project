import React, { useEffect, useContext } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { toast } from 'react-toastify';
import { Box, CircularProgress, Typography } from '@mui/material';

const MicrosoftCallback = () => {
    const { microsoftLogin } = useContext(AuthContext);
    const navigate = useNavigate();
    const location = useLocation();

    useEffect(() => {
        const handleCallback = async () => {
            const searchParams = new URLSearchParams(location.search);
            const code = searchParams.get('code');
            const error = searchParams.get('error');

            if (error) {
                toast.error("Microsoft login denied");
                navigate('/login');
                return;
            }

            if (!code) {
                navigate('/login');
                return;
            }

            try {
                await microsoftLogin(code, 'USER');
                toast.success('Successfully logged in with Microsoft!');
                navigate('/dashboard');
            } catch (err) {
                console.error("Microsoft login error:", err);
                toast.error(err.response?.data?.error || "Microsoft login failed");
                navigate('/login');
            }
        };

        handleCallback();
    }, [location, microsoftLogin, navigate]);

    return (
        <Box sx={{
            height: '100vh',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'var(--bg-body)'
        }}>
            <CircularProgress size={60} thickness={4} sx={{ color: '#00A4EF', mb: 3 }} />
            <Typography variant="h6" sx={{ color: 'var(--text-primary)' }}>
                Authenticating with Microsoft...
            </Typography>
        </Box>
    );
};

export default MicrosoftCallback;
