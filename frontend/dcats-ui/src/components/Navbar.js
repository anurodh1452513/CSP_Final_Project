import React, { useContext, useState } from 'react';
import { AppBar, Toolbar, Button, Box, Menu, MenuItem, IconButton, Tooltip } from '@mui/material';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { ThemeContext } from '../context/ThemeContext';
import { motion, AnimatePresence } from 'framer-motion';
import { prefetchRoute } from '../routeConfig';

// Icons
import AccountCircle from '@mui/icons-material/AccountCircle';
import DashboardIcon from '@mui/icons-material/Dashboard';
import SearchIcon from '@mui/icons-material/Search';
import HomeIcon from '@mui/icons-material/Home';
import InfoIcon from '@mui/icons-material/Info';
import FolderOpen from '@mui/icons-material/FolderOpen';
import Description from '@mui/icons-material/Description';
import AdminPanelSettings from '@mui/icons-material/AdminPanelSettings';
import Brightness4Icon from '@mui/icons-material/Brightness4';
import Brightness7Icon from '@mui/icons-material/Brightness7';
import Shield from '@mui/icons-material/Shield';

import Logo from './Logo';

const Navbar = () => {
    const { user, role, logout, loading } = useContext(AuthContext);
    const { darkMode, toggleTheme } = useContext(ThemeContext);
    const navigate = useNavigate();
    const location = useLocation();
    const [anchorEl, setAnchorEl] = useState(null);

    const isActive = (path) => {
        return location.pathname === path ? { color: 'var(--primary-color)', background: 'var(--card-hover)' } : { color: 'inherit' };
    };

    const handleMenu = (event) => {
        setAnchorEl(event.currentTarget);
    };

    const handleClose = () => {
        setAnchorEl(null);
    };

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <AppBar position="sticky" sx={{
            top: 0,
            zIndex: 1100,
            background: 'var(--nav-bg)',
            backdropFilter: 'blur(12px)',
            borderBottom: `1px solid var(--nav-border)`,
            boxShadow: 'var(--shadow-sm)'
        }}>
            <Toolbar>
                <Link to="/" style={{ textDecoration: 'none' }}>
                    <Logo variant="full" />
                </Link>
                <Box sx={{ flexGrow: 1 }} />


                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Button
                        component={Link} to="/"
                        onMouseEnter={() => prefetchRoute('Home')}
                        startIcon={<HomeIcon />}
                        sx={{ ...isActive('/'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                    >Home</Button>
                    <Button
                        component={Link} to="/about"
                        onMouseEnter={() => prefetchRoute('About')}
                        startIcon={<InfoIcon />}
                        sx={{ ...isActive('/about'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                    >About</Button>
                    {user && (
                        <>
                            <Button
                                component={Link} to="/scan"
                                onMouseEnter={() => prefetchRoute('Scan')}
                                startIcon={<SearchIcon />}
                                sx={{ ...isActive('/scan'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                            >Scan</Button>
                            <Button
                                component={Link} to="/dashboard"
                                onMouseEnter={() => prefetchRoute('Dashboard')}
                                startIcon={<DashboardIcon />}
                                sx={{ ...isActive('/dashboard'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                            >Dashboard</Button>
                            {(role === 'INVESTIGATOR' || role === 'ADMIN') && (
                                <Button
                                    component={Link} to="/cases"
                                    onMouseEnter={() => prefetchRoute('Cases')}
                                    startIcon={<FolderOpen />}
                                    sx={{ ...isActive('/cases'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                                >Cases</Button>
                            )}
                            <Button
                                component={Link} to="/reports"
                                onMouseEnter={() => prefetchRoute('Reports')}
                                startIcon={<Description />}
                                sx={{ ...isActive('/reports'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                            >Reports</Button>
                            {role === 'ADMIN' && (
                                <Button
                                    component={Link} to="/admin"
                                    onMouseEnter={() => prefetchRoute('AdminPanel')}
                                    startIcon={<AdminPanelSettings />}
                                    sx={{ ...isActive('/admin'), fontWeight: 700, px: 2, borderRadius: '12px', color: 'var(--text-primary)' }}
                                >Admin</Button>
                            )}
                        </>
                    )}

                    {!loading && (
                        !user ? (
                            <Box sx={{ display: 'flex', alignItems: 'center', ml: 2 }}>
                                <Button component={Link} to="/login" sx={{ fontWeight: 700, color: 'var(--text-primary)' }}>Login</Button>
                                <Button variant="contained" component={Link} to="/signup" sx={{ ml: 1, bgcolor: 'var(--primary-color)', '&:hover': { bgcolor: 'var(--primary-hover)' }, fontWeight: 700, borderRadius: '12px', boxShadow: '0 4px 12px var(--shadow-sm)' }}>Sign Up</Button>
                            </Box>
                        ) : (
                            <Box sx={{ display: 'flex', alignItems: 'center', ml: 2 }}>
                                <Button
                                    size="large"
                                    aria-label="account of current user"
                                    aria-controls="menu-appbar"
                                    aria-haspopup="true"
                                    onClick={handleMenu}
                                    color="inherit"
                                    startIcon={<AccountCircle />}
                                    sx={{ fontWeight: 700, textTransform: 'none', color: 'var(--text-primary)' }}
                                >
                                    {user.username}
                                    {user && (user.role === 'USER' || user.role === 'INVESTIGATOR') && (
                                        <Tooltip title={user.two_factor_enabled ? "2FA Protected" : "2FA Recommended"}>
                                            <Shield sx={{ ml: 1, fontSize: 18, color: user.two_factor_enabled ? '#10B981' : '#F97316' }} />
                                        </Tooltip>
                                    )}
                                </Button>
                                <Menu
                                    id="menu-appbar"
                                    anchorEl={anchorEl}
                                    anchorOrigin={{
                                        vertical: 'bottom',
                                        horizontal: 'right',
                                    }}
                                    keepMounted
                                    transformOrigin={{
                                        vertical: 'top',
                                        horizontal: 'right',
                                    }}
                                    open={Boolean(anchorEl)}
                                    onClose={handleClose}
                                    PaperProps={{
                                        sx: { mt: 1, bgcolor: 'var(--background-paper)', color: 'var(--text-primary)', border: `1px solid var(--border-color)`, boxShadow: 'var(--shadow-md)' }
                                    }}
                                >
                                    {role === 'ADMIN' && (
                                        <MenuItem onClick={() => { handleClose(); navigate('/security'); }}>Security</MenuItem>
                                    )}
                                    <MenuItem onClick={handleLogout} sx={{ color: '#F87171' }}>Logout</MenuItem>
                                </Menu>
                            </Box>
                        )
                    )}

                    <Tooltip title={`Switch to ${darkMode ? 'Light' : 'Dark'} Mode`}>
                        <IconButton
                            onClick={toggleTheme}
                            color="inherit"
                            sx={{ ml: 1, transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)', color: darkMode ? '#F8FAFC' : '#1E293B' }}
                        >
                            <AnimatePresence mode="wait">
                                <motion.div
                                    key={darkMode ? 'dark' : 'light'}
                                    initial={{ y: -10, opacity: 0 }}
                                    animate={{ y: 0, opacity: 1 }}
                                    exit={{ y: 10, opacity: 0 }}
                                    transition={{ duration: 0.2 }}
                                >
                                    {darkMode ? <Brightness7Icon sx={{ color: '#06B6D4' }} /> : <Brightness4Icon />}
                                </motion.div>
                            </AnimatePresence>
                        </IconButton>
                    </Tooltip>
                </Box>
            </Toolbar>
        </AppBar >
    );
};

export default Navbar;
