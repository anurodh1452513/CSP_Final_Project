import React, { useState, useContext } from 'react';
import { Container, TextField, Button, Typography, Box, Radio, RadioGroup, FormControlLabel, FormControl, Checkbox, Link, Dialog, DialogTitle, DialogContent, DialogActions, InputAdornment, IconButton } from '@mui/material';
import { toast } from 'react-toastify';
import { AuthContext } from '../context/AuthContext';
import { ThemeContext } from '../context/ThemeContext';
import { useNavigate, Link as RouterLink } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { VpnKey, Visibility, VisibilityOff } from '@mui/icons-material';
import api from '../services/api';
import { GoogleLogin } from '@react-oauth/google';

const Login = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false); // Visibility Toggle State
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
    const { login, verify2FALogin, googleLogin } = useContext(AuthContext);
    const { darkMode } = useContext(ThemeContext);
    const navigate = useNavigate();

    const handleClickShowPassword = () => setShowPassword((show) => !show);

    const handleMouseDownPassword = (event) => {
        event.preventDefault();
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (isLoading) return; // Prevent multiple clicks

        setIsLoading(true);

        try {
            if (show2FA) {
                if (!twoFACode) {
                    toast.warning("Enter 2FA code");
                    return;
                }
                await perform2FAVerify();
            } else {
                if (!email || !password) {
                    toast.warning("Credentials required");
                    return;
                }
                await performLogin();
            }
        } catch (err) {
            const errorMessage = err.message || 'Login failed';
            toast.error(errorMessage);
        } finally {
            setIsLoading(false);
        }
    };

    const performLogin = async () => {
        try {
            const loginResult = await login(email, password, selectedRole);
            if (loginResult.twoFactorRequired) {
                setShow2FA(true);
                if (loginResult.isEmailOtp) setIsEmailOtp(true);

                if (loginResult.setupRequired) {
                    setSetupRequired(true);
                    setQrCode(loginResult.qrCode);
                    toast.info("2FA Setup Required");
                } else {
                    // [DEV] Show OTP on screen if provided by backend
                    if (loginResult.debug_otp) {
                        toast.warning(`DEV MODE: Your OTP is ${loginResult.debug_otp}`, { autoClose: false });
                    } else {
                        toast.info("Security verification required");
                    }
                }
            } else {
                handleLoginSuccess(loginResult.role);
            }
        } catch (err) {
            toast.error(err.response?.data?.error || err.message || "Invalid credentials");
        }
    };

    const perform2FAVerify = async () => {
        try {
            const result = await verify2FALogin(email, twoFACode, selectedRole);
            handleLoginSuccess(result.role);
        } catch (err) {
            toast.error("Invalid 2FA code");
        }
    };

    const handleLoginSuccess = (role) => {
        toast.success(`Welcome back, ${role}`);
        if (role === 'ADMIN') {
            navigate('/admin');
        } else {
            navigate('/');
        }
    };

    const handleGoogleSuccess = async (credentialResponse) => {
        try {
            const result = await googleLogin(credentialResponse.credential, selectedRole);
            if (result.twoFactorRequired) {
                setEmail(result.email);
                setShow2FA(true);
                if (result.isEmailOtp) setIsEmailOtp(true);

                // [DEV] Show OTP on screen if provided by backend
                if (result.debug_otp) {
                    toast.warning(`DEV MODE: Your OTP is ${result.debug_otp}`, { autoClose: false });
                } else {
                    toast.info("Security verification required");
                }
            } else {
                handleLoginSuccess(result.role);
            }
        } catch (err) {
            toast.error(err.response?.data?.error || "Google login failed");
        }
    };

    const handleGoogleError = () => {
        toast.error("Google sign-in was unsuccessful. Try again later.");
    };

    const handleForgotPasswordSubmit = async () => {
        if (!resetEmail) {
            toast.warning('Please enter your email address');
            return;
        }
        try {
            await api.post('v1/users/password-reset/', { email: resetEmail });
            toast.success('Reset link sent!');
            setForgotPasswordOpen(false);
        } catch (err) {
            toast.error(err.response?.data?.error || 'Failed to send link.');
        }
    };

    // --- Modern Clean Aesthetics ---
    const glassBg = 'var(--card-bg)';
    const borderColor = 'var(--border-color)';
    const textColor = 'var(--text-primary)';
    const accentColor = 'var(--primary-color)';
    const mutedColor = 'var(--text-secondary)';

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

    // Cyber Grid Background Styles
    const backgroundStyle = {
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 0,
        background: 'var(--bg-body)',
        backgroundImage: darkMode
            ? `linear-gradient(rgba(0, 243, 255, 0.05) 1px, transparent 1px),
               linear-gradient(90deg, rgba(0, 243, 255, 0.05) 1px, transparent 1px)`
            : `radial-gradient(var(--primary-faded) 2px, transparent 2px), radial-gradient(var(--primary-faded) 2px, transparent 2px)`,
        backgroundSize: darkMode ? '40px 40px' : '30px 30px',
        backgroundPosition: '0 0, 15px 15px',
        animation: darkMode ? 'panGrid 20s linear infinite' : 'floatDots 60s linear infinite',
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* Animated Background */}
            <div style={backgroundStyle} />
            <style>
                {`
                    @keyframes panGrid {
                        0% { transform: perspective(500px) rotateX(20deg) translateY(0); }
                        100% { transform: perspective(500px) rotateX(20deg) translateY(40px); }
                    }
                    @keyframes floatDots {
                        0% { background-position: 0 0, 15px 15px; }
                        100% { background-position: 1000px 1000px, 1015px 1015px; }
                    }
                `}
            </style>

            {/* Overlay */}
            <div style={{
                position: 'absolute', top: 0, left: 0, width: '100%', height: '100%',
                background: darkMode
                    ? 'radial-gradient(circle, transparent 20%, var(--bg-body) 90%)'
                    : 'linear-gradient(135deg, rgba(255,255,255,0.8) 0%, rgba(240,249,255,0.4) 100%)',
                zIndex: 1
            }} />

            <Container component="main" maxWidth="xs" sx={{ position: 'relative', zIndex: 10 }}>
                <motion.div
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.6, ease: "circOut" }}
                >
                    <Box sx={{
                        padding: 5,
                        borderRadius: '24px',
                        background: glassBg,
                        backdropFilter: 'blur(20px)',
                        border: `1px solid ${borderColor}`,
                        boxShadow: darkMode ? '0 0 40px rgba(0, 243, 255, 0.1)' : '0 10px 40px rgba(37, 99, 235, 0.15)'
                    }}>
                        <Box sx={{ mb: 4, textAlign: 'center' }}>
                            <div style={{
                                display: 'inline-block',
                                padding: '10px',
                                borderRadius: '50%',
                                background: 'var(--primary-faded)',
                                marginBottom: '1rem',
                                color: accentColor
                            }}>
                                <VpnKey fontSize="large" />
                            </div>
                            <Typography variant="h4" sx={{ fontWeight: 700, color: textColor, mb: 1 }}>
                                Welcome Back
                            </Typography>
                            <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}>
                                Sign in to continue to DCATS
                            </Typography>
                        </Box>

                        <AnimatePresence mode="wait">
                            {!show2FA ? (
                                <motion.div key="creds" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }}>
                                    <TextField fullWidth margin="normal" label="Email" value={email} onChange={(e) => setEmail(e.target.value)} sx={inputStyle} />
                                    <TextField
                                        fullWidth
                                        margin="normal"
                                        label="Password"
                                        type={showPassword ? 'text' : 'password'}
                                        value={password}
                                        onChange={(e) => setPassword(e.target.value)}
                                        sx={inputStyle}
                                        InputProps={{
                                            endAdornment: (
                                                <InputAdornment position="end">
                                                    <IconButton
                                                        aria-label="toggle password visibility"
                                                        onClick={handleClickShowPassword}
                                                        onMouseDown={handleMouseDownPassword}
                                                        edge="end"
                                                        sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}
                                                    >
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
                                        <Link href="#" onClick={() => { setForgotPasswordOpen(true); setResetEmail(''); }} underline="none" sx={{ fontSize: '0.8rem', color: accentColor, fontWeight: 600 }}>Forgot Password?</Link>
                                    </Box>

                                    <Button
                                        onClick={handleSubmit}
                                        disabled={isLoading}
                                        fullWidth
                                        variant="contained"
                                        sx={{
                                            mt: 3,
                                            py: 1.5,
                                            borderRadius: '12px',
                                            background: accentColor,
                                            fontSize: '1rem',
                                            fontWeight: 700,
                                            textTransform: 'none',
                                            boxShadow: `0 0 15px ${darkMode ? 'rgba(0, 243, 255, 0.4)' : 'rgba(37, 99, 235, 0.4)'}`,
                                            '&:hover': { background: darkMode ? '#22D3EE' : '#1D4ED8' },
                                            '&:disabled': {
                                                background: darkMode ? 'rgba(0, 243, 255, 0.3)' : 'rgba(37, 99, 235, 0.3)',
                                                color: darkMode ? '#94A3B8' : '#64748B'
                                            }
                                        }}
                                    >
                                        {isLoading ? 'Signing In...' : 'Sign In'}
                                    </Button>

                                    <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
                                        {(!process.env.REACT_APP_GOOGLE_CLIENT_ID || process.env.REACT_APP_GOOGLE_CLIENT_ID.includes('PLACEHOLDER')) ? (
                                            <Box sx={{
                                                p: 1.5,
                                                borderRadius: '12px',
                                                border: `1px solid ${darkMode ? 'rgba(249, 115, 22, 0.2)' : 'rgba(249, 115, 22, 0.1)'}`,
                                                background: darkMode ? 'rgba(249, 115, 22, 0.05)' : '#FFF7ED',
                                                textAlign: 'center',
                                                position: 'relative',
                                                overflow: 'hidden'
                                            }}>
                                                <div style={{ position: 'absolute', top: 0, left: 0, width: '4px', height: '100%', background: '#F97316' }}></div>
                                                <Typography variant="caption" sx={{ color: '#F97316', fontWeight: 800, display: 'block', mb: 0.5, letterSpacing: '0.02em', textTransform: 'uppercase' }}>
                                                    Google Auth Setup Required
                                                </Typography>
                                                <Typography variant="caption" sx={{ color: mutedColor, fontSize: '0.7rem', display: 'block', lineHeight: 1.4 }}>
                                                    Configure <code>REACT_APP_GOOGLE_CLIENT_ID</code> in <code>.env</code> to activate third-party authentication.
                                                </Typography>
                                            </Box>
                                        ) : (
                                            <div style={{ display: 'flex', justifyContent: 'center' }}>
                                                <GoogleLogin
                                                    onSuccess={handleGoogleSuccess}
                                                    onError={handleGoogleError}
                                                    useOneTap
                                                    theme={darkMode ? "filled_black" : "outline"}
                                                    shape="pill"
                                                    width="280px"
                                                />
                                            </div>
                                        )}
                                    </Box>

                                    <Typography variant="body2" align="center" sx={{ mt: 3, color: darkMode ? '#94A3B8' : '#64748B' }}>
                                        New here? <Link component={RouterLink} to="/signup" sx={{ color: accentColor, fontWeight: 600, textDecoration: 'none' }}>Create an account</Link>
                                    </Typography>
                                </motion.div>
                            ) : (
                                <motion.div key="2fa" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                                    <Box sx={{ textAlign: 'center', mb: 3 }}>
                                        <Typography variant="h6" sx={{ color: textColor, fontWeight: 700 }}>
                                            {setupRequired ? "Setup 2FA Security" : "Enter Security Code"}
                                        </Typography>

                                        {setupRequired && qrCode && (
                                            <Box sx={{ my: 2, p: 2, bgcolor: 'white', borderRadius: 2, display: 'inline-block' }}>
                                                <img src={qrCode} alt="2FA QR Code" style={{ width: 150, height: 150 }} />
                                            </Box>
                                        )}

                                        <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B', mt: 1 }}>
                                            {setupRequired
                                                ? "Scan the QR code with your authenticator app, then enter the 6-digit code below to verify."
                                                : (isEmailOtp
                                                    ? "Check your email for the 6-digit verification code."
                                                    : "Check your authenticator app for the 6-digit code.")
                                            }
                                        </Typography>
                                    </Box>

                                    <TextField
                                        fullWidth
                                        autoFocus
                                        label="6-Digit Verification Code"
                                        variant="outlined"
                                        value={twoFACode}
                                        onChange={(e) => setTwoFACode(e.target.value.replace(/[^0-9]/g, '').slice(0, 6))}
                                        sx={inputStyle}
                                        inputProps={{ style: { textAlign: 'center', fontSize: '1.5rem', fontWeight: 700 } }}
                                    />

                                    <Button
                                        onClick={handleSubmit}
                                        disabled={isLoading}
                                        fullWidth
                                        variant="contained"
                                        sx={{
                                            mt: 3,
                                            py: 1.5,
                                            borderRadius: '12px',
                                            background: accentColor,
                                            fontSize: '1rem',
                                            fontWeight: 700,
                                            textTransform: 'none',
                                            '&:disabled': {
                                                background: darkMode ? 'rgba(0, 243, 255, 0.3)' : 'rgba(37, 99, 235, 0.3)',
                                                color: darkMode ? '#94A3B8' : '#64748B'
                                            }
                                        }}
                                    >
                                        {isLoading ? 'Verifying...' : 'Verify & Login'}
                                    </Button>

                                    <Button fullWidth onClick={() => setShow2FA(false)} sx={{ mt: 2, color: darkMode ? '#94A3B8' : '#64748B', fontWeight: 600 }}>
                                        Back to Login
                                    </Button>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </Box>
                </motion.div>
            </Container>

            {/* Forgot Password Dialog */}
            <Dialog open={forgotPasswordOpen} onClose={() => setForgotPasswordOpen(false)} PaperProps={{ sx: { bgcolor: darkMode ? '#1E293B' : '#fff', color: textColor, borderRadius: '16px' } }}>
                <DialogTitle>Password Recovery</DialogTitle>
                <DialogContent>
                    <Typography variant="body2" sx={{ mb: 2, color: darkMode ? '#94A3B8' : '#64748B' }}>Enter your email address to receive a password reset link.</Typography>
                    <TextField autoFocus fullWidth label="Email" value={resetEmail} onChange={(e) => setResetEmail(e.target.value)} sx={inputStyle} />
                </DialogContent>
                <DialogActions sx={{ p: 2 }}>
                    <Button onClick={() => setForgotPasswordOpen(false)}>Cancel</Button>
                    <Button onClick={handleForgotPasswordSubmit} variant="contained" sx={{ background: accentColor }}>Send</Button>
                </DialogActions>
            </Dialog>
        </Box>
    );
};

export default Login;
