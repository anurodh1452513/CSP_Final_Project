import React, { useState, useContext, useEffect, useCallback } from 'react';
import {
    Container, TextField, Button, Typography, Box, Radio, RadioGroup,
    FormControlLabel, FormControl, Checkbox, Link, Dialog, DialogTitle,
    DialogContent, DialogActions, InputAdornment, IconButton
} from '@mui/material';
import { toast } from 'react-toastify';
import { AuthContext } from '../context/AuthContext';
import { ThemeContext } from '../context/ThemeContext';
import { useNavigate, Link as RouterLink } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { VpnKey, Visibility, VisibilityOff, GitHub, Window } from '@mui/icons-material';
import api from '../services/api';
import { GoogleLogin, GoogleOAuthProvider } from '@react-oauth/google';

// Google OAuth Client ID from .env
const googleClientId = process.env.REACT_APP_GOOGLE_CLIENT_ID;
// GitHub OAuth Client ID from .env
const githubClientId = process.env.REACT_APP_GITHUB_CLIENT_ID;
// Microsoft Client ID
const microsoftClientId = process.env.REACT_APP_MICROSOFT_CLIENT_ID;

const Login = () => {
    // 1. STATE DEFINITIONS
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [selectedRole, setSelectedRole] = useState('User');
    const [rememberMe, setRememberMe] = useState(false);
    const [forgotPasswordOpen, setForgotPasswordOpen] = useState(false);
    const [resetEmail, setResetEmail] = useState('');
    const [show2FA, setShow2FA] = useState(false);
    const [isEmailOtp, setIsEmailOtp] = useState(false);
    const [twoFACode, setTwoFACode] = useState('');
    const [setupRequired, setSetupRequired] = useState(false);
    const [qrCode, setQrCode] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    // 2. CONTEXT & NAVIGATION
    const { login, verify2FALogin, googleLogin, token, user, loading: authLoading } = useContext(AuthContext);
    const { darkMode } = useContext(ThemeContext);
    const navigate = useNavigate();

    // 3. AESTHETIC CONSTANTS
    const accentColor = 'var(--accent-cyan)';
    const textColor = 'var(--text-primary)';
    const borderColor = 'var(--border-color)';
    const glassBg = 'var(--card-bg)';

    const inputStyle = {
        '& .MuiOutlinedInput-root': {
            borderRadius: '12px',
            backgroundColor: 'var(--background-paper)',
            '& fieldset': { borderColor: 'var(--border-color)' },
            '&:hover fieldset': { borderColor: accentColor },
            '&.Mui-focused fieldset': { borderColor: accentColor, borderWidth: '2px' },
            color: textColor,
        },
        '& .MuiInputLabel-root': { color: 'var(--text-secondary)' },
        '& .MuiInputLabel-root.Mui-focused': { color: accentColor }
    };

    const backgroundStyle = {
        position: 'absolute',
        top: 0, left: 0, right: 0, bottom: 0,
        zIndex: 0,
        background: 'var(--bg-body)',
        backgroundImage: darkMode
            ? `linear-gradient(rgba(0, 243, 255, 0.05) 1px, transparent 1px),
               linear-gradient(90deg, rgba(0, 243, 255, 0.05) 1px, transparent 1px)`
            : `radial-gradient(var(--primary-faded) 2px, transparent 2px)`,
        backgroundSize: darkMode ? '40px 40px' : '30px 30px',
        animation: darkMode ? 'panGrid 20s linear infinite' : 'floatDots 60s linear infinite',
    };

    // 4. LOGIC FUNCTIONS
    const handleLoginSuccess = useCallback((role) => {
        toast.success(`Welcome back, ${role}`);
        if (role === 'ADMIN') { navigate('/admin'); }
        else { navigate('/dashboard'); }
    }, [navigate]);

    useEffect(() => {
        if (!authLoading && token && user) {
            handleLoginSuccess(user.role);
        }
    }, [token, user, authLoading, handleLoginSuccess]);

    const handleClickShowPassword = () => setShowPassword((show) => !show);
    const handleMouseDownPassword = (e) => e.preventDefault();

    const performLogin = async () => {
        try {
            const result = await login(email, password, selectedRole);
            if (result.twoFactorRequired) {
                setShow2FA(true);
                if (result.isEmailOtp) setIsEmailOtp(true);
                if (result.setupRequired) {
                    setSetupRequired(true);
                    setQrCode(result.qrCode);
                    toast.info("2FA Setup Required");
                } else if (result.debug_otp) {
                    toast.warning(`DEV MODE: Your OTP is ${result.debug_otp}`, { autoClose: false });
                } else {
                    toast.info("Security verification required");
                }
            } else {
                handleLoginSuccess(result.role);
            }
        } catch (err) {
            console.error('Login error:', err);
            if (!err.response) {
                // REAL network error
                toast.error(`Net Error: ${err.message}. Check Terminal for CORS DEBUG.`);
            } else if (err.response.status === 401) {
                toast.error("Invalid username or password");
            } else if (err.response.status === 500) {
                toast.error("Server error. Please try again.");
            } else {
                toast.error(err.response?.data?.error || err.message || "Something went wrong");
            }
        }
    };

    const perform2FAVerify = async () => {
        try {
            const result = await verify2FALogin(email, twoFACode, selectedRole);
            handleLoginSuccess(result.role);
        } catch (err) {
            console.error('2FA error:', err);
            if (!err.response) {
                toast.error("Network Error: Server not reachable.");
            } else {
                toast.error("Invalid 2FA code");
            }
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (isLoading) return;
        setIsLoading(true);
        try {
            if (show2FA) {
                if (!twoFACode) { toast.warning("Enter 2FA code"); return; }
                await perform2FAVerify();
            } else {
                if (!email || !password) { toast.warning("Credentials required"); return; }
                await performLogin();
            }
        } catch (err) {
            toast.error(err.message || 'Login failed');
        } finally {
            setIsLoading(false);
        }
    };

    const handleGoogleSuccess = async (response) => {
        setIsLoading(true);
        try {
            const result = await googleLogin(response.credential, selectedRole);
            if (result.success) {
                handleLoginSuccess(result.role);
            } else {
                toast.error("Google login failed");
            }
        } catch (err) {
            toast.error(err.response?.data?.error || err.message || "Google login failed");
        } finally {
            setIsLoading(false);
        }
    };


    const handleGithubLogin = () => {
        if (!githubClientId) {
            toast.error("GitHub login not configured");
            return;
        }
        // Redirect to GitHub OAuth Authorization URL
        const redirectUri = `${window.location.origin}/auth/github/callback`;
        const scope = 'user:email read:user';
        window.location.href = `https://github.com/login/oauth/authorize?client_id=${githubClientId}&redirect_uri=${redirectUri}&scope=${scope}`;
    };

    const handleMicrosoftLogin = () => {
        if (!microsoftClientId) {
            toast.error("Microsoft login not configured");
            return;
        }
        const redirectUri = `${window.location.origin}/auth/microsoft/callback`;
        const scope = 'User.Read';
        window.location.href = `https://login.microsoftonline.com/common/oauth2/v2.0/authorize?client_id=${microsoftClientId}&response_type=code&redirect_uri=${redirectUri}&response_mode=query&scope=${scope}`;
    };

    const handleForgotPasswordSubmit = async () => {
        if (!resetEmail) { toast.warning('Please enter email'); return; }
        try {
            await api.post('v1/users/password-reset/', { email: resetEmail });
            toast.success('Reset link sent!');
            setForgotPasswordOpen(false);
        } catch (err) {
            toast.error(err.response?.data?.error || 'Failed to send link.');
        }
    };

    // 5. RENDER
    return (
        <Box sx={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', overflow: 'hidden' }}>
            <AnimatePresence>
                {(isLoading || authLoading) && (
                    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                        style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, zIndex: 9999, background: 'var(--bg-body)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', backdropFilter: 'blur(10px)' }}>
                        <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                            style={{ width: 40, height: 40, border: `4px solid ${accentColor}`, borderTopColor: 'transparent', borderRadius: '50%', marginBottom: '1rem' }} />
                        <Typography variant="body2" sx={{ color: textColor, fontWeight: 600 }}>{authLoading ? 'System Initializing...' : 'Securing Session...'}</Typography>
                    </motion.div>
                )}
            </AnimatePresence>

            <div style={backgroundStyle} />
            <style>{`
                @keyframes panGrid { 0% { transform: perspective(500px) rotateX(20deg) translateY(0); } 100% { transform: perspective(500px) rotateX(20deg) translateY(40px); } }
                @keyframes floatDots { 0% { background-position: 0 0; } 100% { background-position: 1000px 1000px; } }
            `}</style>

            <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', zIndex: 1, background: darkMode ? 'radial-gradient(circle, transparent 20%, var(--bg-body) 90%)' : 'rgba(255,255,255,0.4)' }} />

            <Container component="main" maxWidth="xs" sx={{ position: 'relative', zIndex: 10 }}>
                <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6, ease: "circOut" }}>
                    <Box sx={{ padding: 5, borderRadius: '24px', background: glassBg, backdropFilter: 'blur(20px)', border: `1px solid ${borderColor}`, boxShadow: darkMode ? '0 0 40px rgba(0, 243, 255, 0.1)' : '0 10px 40px rgba(37, 99, 235, 0.15)' }}>
                        <Box sx={{ mb: 4, textAlign: 'center' }}>
                            <div style={{ display: 'inline-block', padding: '10px', borderRadius: '50%', background: 'var(--primary-faded)', marginBottom: '1rem', color: accentColor }}>
                                <VpnKey fontSize="large" />
                            </div>
                            <Typography variant="h4" sx={{ fontWeight: 700, color: textColor, mb: 1 }}>Welcome Back</Typography>
                            <Typography variant="body2" sx={{ color: 'var(--text-secondary)' }}>Sign in to continue to DCATS</Typography>
                        </Box>

                        <AnimatePresence mode="wait">
                            {!show2FA ? (
                                <motion.div key="creds" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }}>
                                    <TextField fullWidth margin="normal" label="Email" value={email} onChange={(e) => setEmail(e.target.value)} sx={inputStyle} />
                                    <TextField fullWidth margin="normal" label="Password" type={showPassword ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)} sx={inputStyle}
                                        InputProps={{
                                            endAdornment: (
                                                <InputAdornment position="end">
                                                    <IconButton aria-label="toggle pass" onClick={handleClickShowPassword} onMouseDown={handleMouseDownPassword} edge="end" sx={{ color: 'var(--text-secondary)' }}>
                                                        {showPassword ? <VisibilityOff /> : <Visibility />}
                                                    </IconButton>
                                                </InputAdornment>
                                            )
                                        }}
                                    />
                                    <FormControl sx={{ mt: 2, width: '100%' }}>
                                        <Typography variant="caption" sx={{ color: accentColor, fontWeight: 700, mb: 1, textTransform: 'uppercase', fontSize: '0.7rem' }}>Account Type</Typography>
                                        <RadioGroup row value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} sx={{ justifyContent: 'space-between' }}>
                                            {['User', 'Investigator', 'Admin'].map((role) => (
                                                <FormControlLabel key={role} value={role} control={<Radio size="small" sx={{ color: 'var(--text-secondary)', '&.Mui-checked': { color: accentColor } }} />} label={<Typography fontSize="0.9rem" sx={{ color: textColor }}>{role}</Typography>} />
                                            ))}
                                        </RadioGroup>
                                    </FormControl>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mt: 1 }}>
                                        <FormControlLabel control={<Checkbox checked={rememberMe} onChange={(e) => setRememberMe(e.target.checked)} size="small" sx={{ color: 'var(--text-secondary)', '&.Mui-checked': { color: accentColor } }} />} label={<Typography fontSize="0.8rem" sx={{ color: textColor }}>Remember me</Typography>} />
                                        <Link href="#" onClick={() => { setForgotPasswordOpen(true); }} underline="none" sx={{ fontSize: '0.8rem', color: accentColor, fontWeight: 600 }}>Forgot Password?</Link>
                                    </Box>
                                    <Button onClick={handleSubmit} disabled={isLoading} fullWidth variant="contained" sx={{ mt: 3, py: 1.5, borderRadius: '12px', background: accentColor, fontSize: '1rem', fontWeight: 700, textTransform: 'none', boxShadow: `0 0 15px ${darkMode ? 'rgba(0, 243, 255, 0.4)' : 'rgba(37, 99, 235, 0.4)'}`, '&:hover': { background: darkMode ? '#22D3EE' : '#1D4ED8' } }}>
                                        {isLoading ? 'Signing In...' : 'Sign In'}
                                    </Button>
                                    <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', gap: 2, alignItems: 'center' }}>
                                        {googleClientId ? (
                                            <GoogleOAuthProvider clientId={googleClientId}>
                                                <GoogleLogin
                                                    onSuccess={handleGoogleSuccess}
                                                    onError={() => toast.error("Google login failed")}
                                                    theme={darkMode ? "filled_black" : "outline"}
                                                    shape="pill"
                                                    width="280px"
                                                />
                                            </GoogleOAuthProvider>
                                        ) : (
                                            <Typography variant="body2" sx={{ color: 'var(--text-secondary)', textAlign: 'center' }}>
                                                Google login not configured
                                            </Typography>
                                        )}

                                        {/* GitHub Login Button */}
                                        <Button
                                            onClick={handleGithubLogin}
                                            startIcon={<GitHub />}
                                            sx={{
                                                width: '280px',
                                                backgroundColor: darkMode ? '#24292e' : '#24292e',
                                                color: '#ffffff',
                                                textTransform: 'none',
                                                borderRadius: '20px',
                                                py: 0.8,
                                                fontWeight: 500,
                                                fontSize: '0.9rem',
                                                border: '1px solid #e0e0e0',
                                                boxShadow: '0 1px 3px rgba(0,0,0,0.12)',
                                                '&:hover': {
                                                    backgroundColor: '#1b1f23',
                                                    boxShadow: '0 2px 5px rgba(0,0,0,0.2)'
                                                }
                                            }}
                                        >
                                            Sign in with GitHub
                                        </Button>

                                        {/* Microsoft Login Button */}
                                        <Button
                                            onClick={handleMicrosoftLogin}
                                            startIcon={<Window />}
                                            sx={{
                                                width: '280px',
                                                backgroundColor: '#2F2F2F', // Microsoft Dark Grey/Black usually prefered in dark themes, or brand blue
                                                // using brand blue for main button
                                                background: '#00A4EF',
                                                color: '#ffffff',
                                                textTransform: 'none',
                                                borderRadius: '20px',
                                                py: 0.8,
                                                fontWeight: 500,
                                                fontSize: '0.9rem',
                                                border: 'none',
                                                boxShadow: '0 1px 3px rgba(0,0,0,0.12)',
                                                '&:hover': {
                                                    background: '#0089C7',
                                                    boxShadow: '0 2px 5px rgba(0,0,0,0.2)'
                                                }
                                            }}
                                        >
                                            Sign in with Microsoft
                                        </Button>
                                    </Box>
                                    <Typography variant="body2" align="center" sx={{ mt: 3, color: 'var(--text-muted)', fontSize: '0.7rem' }}>
                                        DEBUG_MODE: [CSP-v3.01-LOGS-ACTIVE]
                                    </Typography>
                                    <Typography variant="body2" align="center" sx={{ mt: 1, color: darkMode ? '#94A3B8' : '#64748B' }}>
                                        Don't have an account? <Link to="/signup" style={{ color: accentColor, fontWeight: 600, textDecoration: 'none' }}>Sign up</Link>
                                    </Typography>
                                </motion.div>
                            ) : (
                                <motion.div key="2fa" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                                    <Box sx={{ textAlign: 'center', mb: 3 }}>
                                        <Typography variant="h6" sx={{ color: textColor, fontWeight: 700 }}>{setupRequired ? "Setup 2FA Security" : "Enter Security Code"}</Typography>
                                        {setupRequired && qrCode && <Box sx={{ my: 2, p: 2, bgcolor: 'white', borderRadius: 2, display: 'inline-block' }}><img src={qrCode} alt="2FA QR" style={{ width: 150, height: 150 }} /></Box>}
                                        <Typography variant="body2" sx={{ color: 'var(--text-secondary)', mt: 1 }}>{setupRequired ? "Scan QR code, then enter the 6-digit code." : (isEmailOtp ? "Check your email for the code." : "Check your authenticator app.")}</Typography>
                                    </Box>
                                    <TextField fullWidth autoFocus label="6-Digit Verification Code" variant="outlined" value={twoFACode} onChange={(e) => setTwoFACode(e.target.value.replace(/[^0-9]/g, '').slice(0, 6))} sx={inputStyle} inputProps={{ style: { textAlign: 'center', fontSize: '1.5rem', fontWeight: 700 } }} />
                                    <Button onClick={handleSubmit} disabled={isLoading} fullWidth variant="contained" sx={{ mt: 3, py: 1.5, borderRadius: '12px', background: accentColor, fontWeight: 700, textTransform: 'none' }}>{isLoading ? 'Verifying...' : 'Verify & Login'}</Button>
                                    <Button fullWidth onClick={() => setShow2FA(false)} sx={{ mt: 2, color: 'var(--text-secondary)', fontWeight: 600 }}>Back to Login</Button>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </Box>
                </motion.div>
            </Container>

            <Dialog open={forgotPasswordOpen} onClose={() => setForgotPasswordOpen(false)} PaperProps={{ sx: { bgcolor: darkMode ? '#1E293B' : '#fff', color: textColor, borderRadius: '16px' } }}>
                <DialogTitle>Password Recovery</DialogTitle>
                <DialogContent>
                    <Typography variant="body2" sx={{ mb: 2, color: 'var(--text-secondary)' }}>Enter your email to receive a reset link.</Typography>
                    <TextField autoFocus fullWidth label="Email" value={resetEmail} onChange={(e) => setResetEmail(e.target.value)} sx={inputStyle} />
                </DialogContent>
                <DialogActions sx={{ p: 2 }}><Button onClick={() => setForgotPasswordOpen(false)}>Cancel</Button><Button onClick={handleForgotPasswordSubmit} variant="contained" sx={{ background: accentColor }}>Send</Button></DialogActions>
            </Dialog>
        </Box>
    );
};

export default Login;
