import React, { useState, useContext } from 'react';
import { Container, TextField, Button, Typography, Box, Radio, RadioGroup, FormControlLabel, FormControl } from '@mui/material';
import { toast } from 'react-toastify';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { ThemeContext } from '../context/ThemeContext';
import { motion } from 'framer-motion';
import { Visibility, VisibilityOff } from '@mui/icons-material';
import { InputAdornment, IconButton } from '@mui/material';
import { GoogleLogin, GoogleOAuthProvider } from '@react-oauth/google';

// Google OAuth Client ID from .env
const googleClientId = process.env.REACT_APP_GOOGLE_CLIENT_ID;


const Signup = () => {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [selectedRole, setSelectedRole] = useState('User');
    const [isLoading, setIsLoading] = useState(false);
    const { signup, googleLogin } = useContext(AuthContext);
    const { darkMode } = useContext(ThemeContext);
    const navigate = useNavigate();

    const handleClickShowPassword = () => setShowPassword((show) => !show);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (isLoading) return;
        setIsLoading(true);
        try {
            if (password !== confirmPassword) return toast.error("Passwords do not match");
            await signup(name, email, password, selectedRole);
            toast.success("Account created successfully!");
            navigate('/');
        } catch (err) {
            console.error('Registration error:', err);
            if (!err.response) {
                toast.error(`Signup Net Error: ${err.message}. Check Backend.`);
            } else if (err.response.status === 400) {
                toast.error(err.response.data?.error || "Invalid registration data.");
            } else if (err.response.status === 500) {
                toast.error("Signup Server Error. Try again later.");
            } else {
                toast.error(err.response.data?.error || err.message || "Registration Failed");
            }
        } finally {
            setIsLoading(false);
        }
    };

    const handleGoogleSuccess = async (response) => {
        setIsLoading(true);
        try {
            const result = await googleLogin(response.credential, selectedRole);
            if (result.success) {
                toast.success(`Welcome, ${result.role}!`);
                navigate(result.role === 'ADMIN' ? '/admin' : '/dashboard');
            } else {
                toast.error("Google signup failed");
            }
        } catch (err) {
            toast.error(err.response?.data?.error || err.message || "Google signup failed");
        } finally {
            setIsLoading(false);
        }
    };

    // --- Modern Clean Aesthetics ---

    const glassBg = 'var(--card-bg)';
    const borderColor = 'var(--border-color)';
    const textColor = 'var(--text-primary)';
    const accentColor = 'var(--primary-color)';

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

    // Cyber Grid Background Styles (Dark Mode) vs Digital Stream (Light Mode)


    return (
        <Box sx={{
            minHeight: '100vh',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            background: 'var(--bg-body)',
        }}>

            <Container component="main" maxWidth="xs" sx={{ position: 'relative', zIndex: 10 }}>
                <motion.div
                    initial={{ opacity: 0, y: 30 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.6, ease: "circOut" }}
                >
                    <Box sx={{
                        padding: 5,
                        borderRadius: '16px',
                        background: glassBg,
                        border: `1px solid ${borderColor}`,
                        boxShadow: 'var(--shadow-sm)'
                    }}>
                        <Box sx={{ mb: 4, textAlign: 'center' }}>

                            <Typography variant="h4" sx={{ fontWeight: 700, color: textColor, mb: 1 }}>
                                Create Account
                            </Typography>
                            <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}>
                                Join DCATS to start analyzing content
                            </Typography>
                        </Box>

                        <Box component="form" onSubmit={handleSubmit}>
                            <TextField fullWidth margin="dense" label="Full Name" value={name} onChange={(e) => setName(e.target.value)} sx={inputStyle} />
                            <TextField fullWidth margin="dense" label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} sx={inputStyle} />
                            <TextField
                                fullWidth
                                margin="dense"
                                label="Password"
                                type={showPassword ? 'text' : 'password'}
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                sx={inputStyle}
                                InputProps={{
                                    endAdornment: (
                                        <InputAdornment position="end">
                                            <IconButton onClick={handleClickShowPassword} edge="end" sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}>
                                                {showPassword ? <VisibilityOff /> : <Visibility />}
                                            </IconButton>
                                        </InputAdornment>
                                    )
                                }}
                            />
                            <TextField
                                fullWidth
                                margin="dense"
                                label="Confirm Password"
                                type={showPassword ? 'text' : 'password'}
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                sx={inputStyle}
                                InputProps={{
                                    endAdornment: (
                                        <InputAdornment position="end">
                                            <IconButton onClick={handleClickShowPassword} edge="end" sx={{ color: darkMode ? '#94A3B8' : '#64748B' }}>
                                                {showPassword ? <VisibilityOff /> : <Visibility />}
                                            </IconButton>
                                        </InputAdornment>
                                    )
                                }}
                            />

                            <FormControl sx={{ mt: 2, width: '100%' }}>
                                <Typography variant="caption" sx={{ color: accentColor, fontWeight: 700, mb: 1, textTransform: 'uppercase', fontSize: '0.7rem' }}>Select Role</Typography>
                                <RadioGroup row value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} sx={{ justifyContent: 'space-between' }}>
                                    <FormControlLabel value="User" control={<Radio size="small" sx={{ color: darkMode ? '#64748B' : '#CBD5E1', '&.Mui-checked': { color: accentColor } }} />} label={<Typography fontSize="0.9rem" sx={{ color: textColor }}>User</Typography>} />
                                    <FormControlLabel value="Investigator" control={<Radio size="small" sx={{ color: darkMode ? '#64748B' : '#CBD5E1', '&.Mui-checked': { color: accentColor } }} />} label={<Typography fontSize="0.9rem" sx={{ color: textColor }}>Investigator</Typography>} />
                                </RadioGroup>
                            </FormControl>

                            <Button type="submit" fullWidth variant="contained" sx={{ mt: 3, py: 1.5, borderRadius: '12px', background: accentColor, fontSize: '1rem', fontWeight: 700, textTransform: 'none', boxShadow: `0 0 15px ${darkMode ? 'rgba(0, 243, 255, 0.4)' : 'rgba(37, 99, 235, 0.4)'}`, '&:hover': { background: darkMode ? '#22D3EE' : '#1D4ED8' } }}>
                                {isLoading ? 'Creating Account...' : 'Create Account'}
                            </Button>

                            <Box sx={{ mt: 2, display: 'flex', justifyContent: 'center' }}>
                                {googleClientId ? (
                                    <GoogleOAuthProvider clientId={googleClientId}>
                                        <GoogleLogin
                                            onSuccess={handleGoogleSuccess}
                                            onError={() => toast.error("Google signup failed")}
                                            theme={darkMode ? "filled_black" : "outline"}
                                            shape="pill"
                                            width="280px"
                                            text="signup_with"
                                        />
                                    </GoogleOAuthProvider>
                                ) : (
                                    <Typography variant="body2" sx={{ color: darkMode ? '#94A3B8' : '#64748B', textAlign: 'center' }}>
                                        Google signup not configured
                                    </Typography>
                                )}
                            </Box>

                            <Typography variant="body2" align="center" sx={{ mt: 3, color: darkMode ? '#94A3B8' : '#64748B' }}>
                                Already have an account? <Link to="/login" style={{ color: accentColor, fontWeight: 600, textDecoration: 'none' }}>Log in</Link>
                            </Typography>
                        </Box>
                    </Box>
                </motion.div>
            </Container>
        </Box>
    );
};

export default Signup;
