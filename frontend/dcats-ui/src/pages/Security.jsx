import React, { useContext } from 'react';
import { Container, Typography, Box, Paper, Divider } from '@mui/material';
import { useLocation } from 'react-router-dom';
import { ThemeContext } from '../context/ThemeContext';
import { Lock } from '@mui/icons-material';
import ShieldIcon from '@mui/icons-material/Shield';
import { motion } from 'framer-motion';
import { AuthContext } from '../context/AuthContext';
import { toast } from 'react-toastify';
import { updateUser } from '../services/api';
import TwoFactorAuth from '../components/TwoFactorAuth';

const Security = () => {
    const { darkMode } = useContext(ThemeContext);
    const { user } = useContext(AuthContext);
    // isAdmin removed as 2FA is now available to all users
    const location = useLocation();
    const [show2FA, setShow2FA] = React.useState(false);
    const [newPassword, setNewPassword] = React.useState('');

    React.useEffect(() => {
        const params = new URLSearchParams(location.search);
        if (params.get('setup2fa') === 'true' && !user?.two_factor_enabled) {
            setShow2FA(true);
        }
    }, [location, user]);

    const handlePasswordUpdate = async (e) => {
        e.preventDefault();
        try {
            await updateUser(user.id, { password: newPassword });
            toast.success("Password updated successfully");
            setNewPassword('');
        } catch (err) {
            toast.error("Failed to update password");
        }
    };

    const glassBg = darkMode ? 'rgba(30, 41, 59, 0.7)' : 'rgba(255, 255, 255, 0.8)';
    const borderColor = darkMode ? 'rgba(56, 189, 248, 0.2)' : 'rgba(226, 232, 240, 1)';
    const textColor = darkMode ? '#F8FAFC' : '#1E293B';

    if (!user) return null;

    return (
        <Box sx={{
            minHeight: '100vh',
            py: 8,
            background: darkMode ? '#0F172A' : '#F8FAFC',
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* Background elements */}
            {darkMode && (
                <Box sx={{
                    position: 'absolute',
                    top: '-10%',
                    right: '-5%',
                    width: '40%',
                    height: '40%',
                    background: 'radial-gradient(circle, rgba(56, 189, 248, 0.1) 0%, transparent 70%)',
                    zIndex: 0
                }} />
            )}

            <Container maxWidth="md" sx={{ position: 'relative', zIndex: 1 }}>
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.5 }}
                >
                    <Box sx={{ mb: 6, textAlign: 'center' }}>
                        <Box sx={{
                            display: 'inline-flex',
                            p: 2,
                            borderRadius: '20px',
                            background: darkMode ? 'rgba(56, 189, 248, 0.1)' : 'rgba(2, 132, 199, 0.1)',
                            mb: 2,
                            color: darkMode ? '#38BDF8' : '#0284C7'
                        }}>
                            <ShieldIcon sx={{ fontSize: 48 }} />
                        </Box>
                        <Typography variant="h3" sx={{ fontWeight: 700, color: textColor, mb: 1 }}>
                            Security Center
                        </Typography>
                        <Typography variant="body1" sx={{ color: darkMode ? '#94A3B8' : '#64748B', maxWidth: '600px', mx: 'auto' }}>
                            Manage your account protection and authentication settings to ensure your neural link remains secure.
                        </Typography>
                    </Box>

                    <Paper sx={{
                        p: { xs: 3, md: 5 },
                        borderRadius: '24px',
                        background: glassBg,
                        backdropFilter: 'blur(10px)',
                        border: `1px solid ${borderColor}`,
                        boxShadow: darkMode ? '0 20px 25px -5px rgba(0, 0, 0, 0.2)' : '0 10px 15px -3px rgba(0, 0, 0, 0.1)'
                    }}>
                        {/* 2FA Section - Restricted to Admin role as requested */}
                        {user.role === 'ADMIN' ? (
                            <>
                                <Typography variant="h5" sx={{ fontWeight: 800, color: textColor, mb: 4, display: 'flex', alignItems: 'center', gap: 1.5 }}>
                                    Two-Factor Authentication (2FA)
                                </Typography>
                                <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B', mb: 4 }}>
                                    2FA adds an extra layer of security to your account by requiring more than just a password to log in.
                                    Currently, {user.two_factor_enabled ? (
                                        <span style={{ color: '#10B981', fontWeight: 800 }}>ENABLED</span>
                                    ) : (
                                        <span style={{ color: '#EF4444', fontWeight: 800 }}>DISABLED</span>
                                    )}.
                                </Typography>

                                <button
                                    onClick={() => setShow2FA(true)}
                                    style={{
                                        padding: '12px 24px',
                                        background: '#06B6D4',
                                        color: 'white',
                                        border: 'none',
                                        borderRadius: '12px',
                                        fontWeight: 700,
                                        cursor: 'pointer',
                                        marginBottom: '2rem'
                                    }}
                                >
                                    {user.two_factor_enabled ? 'Re-configure 2FA' : 'Enable 2FA Now'}
                                </button>
                            </>
                        ) : (
                            <Box sx={{ mb: 4, p: 3, borderRadius: '16px', background: darkMode ? 'rgba(56, 189, 248, 0.05)' : 'rgba(2, 132, 199, 0.05)', border: `1px dashed ${borderColor}` }}>
                                <Typography variant="h6" sx={{ color: textColor, fontWeight: 700, mb: 1 }}>
                                    🔐 Administrative Security
                                </Typography>
                                <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}>
                                    Two-Factor Authentication is managed by system administrators for your account role ({user.role}).
                                    Please contact your lead administrator for security policy updates.
                                </Typography>
                            </Box>
                        )}

                        <Divider sx={{ mb: 4, opacity: 0.1 }} />

                        <Typography variant="h5" sx={{ fontWeight: 800, color: textColor, mb: 4, display: 'flex', alignItems: 'center', gap: 1.5 }}>
                            <Lock /> Password Management
                        </Typography>

                        <Box component="form" onSubmit={handlePasswordUpdate} sx={{ maxWidth: '400px', margin: '0 auto' }}>
                            <input
                                type="password"
                                placeholder="New Password"
                                value={newPassword}
                                onChange={(e) => setNewPassword(e.target.value)}
                                style={{
                                    width: '100%',
                                    padding: '12px',
                                    marginBottom: '1rem',
                                    borderRadius: '8px',
                                    border: `1px solid ${borderColor}`,
                                    background: darkMode ? 'rgba(255,255,255,0.05)' : 'white',
                                    color: textColor,
                                    fontSize: '1rem'
                                }}
                            />
                            <button
                                type="submit"
                                style={{
                                    width: '100%',
                                    padding: '12px 24px',
                                    background: 'var(--primary-color)',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '12px',
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                    opacity: newPassword ? 1 : 0.6,
                                    pointerEvents: newPassword ? 'auto' : 'none'
                                }}
                            >
                                Update Password
                            </button>
                        </Box>

                        <Divider sx={{ my: 4, opacity: 0.1 }} />
                    </Paper>

                    {
                        show2FA && (
                            <TwoFactorAuth
                                user={user}
                                darkMode={darkMode}
                                onCancel={() => setShow2FA(false)}
                                onSuccess={() => {
                                    setShow2FA(false);
                                    window.location.reload();
                                }}
                            />
                        )
                    }

                    <Box sx={{ mt: 4, textAlign: 'center' }}>
                        <Typography variant="caption" sx={{ color: darkMode ? '#475569' : '#94A3B8', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.1em' }}>
                            DCATS Security Protocol v4.2 // Secure Connection Active
                        </Typography>
                    </Box>
                </motion.div >
            </Container >
        </Box >
    );
};

export default Security;
