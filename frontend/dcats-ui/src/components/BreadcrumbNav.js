import React, { useContext } from 'react';
import { Breadcrumbs, Link, Typography, Box } from '@mui/material';
import { Link as RouterLink, useLocation } from 'react-router-dom';
import { Home } from '@mui/icons-material';
import { ThemeContext } from '../context/ThemeContext';
import { AuthContext } from '../context/AuthContext';

const BreadcrumbNav = () => {
    const location = useLocation();
    const { darkMode } = useContext(ThemeContext);
    const { loading } = useContext(AuthContext);
    const pathnames = location.pathname.split('/').filter((x) => x);

    // Breadcrumb Mapping for Pretty Names
    const breadcrumbNameMap = {
        'dashboard': 'Dashboard',
        'scan': 'Scan Unit',
        'cases': 'Investigation Cases',
        'reports': 'Forensic Reports',
        'admin': 'Admin Core',
        'about': 'About',
        'login': 'Login',
        'signup': 'Signup'
    };

    const getBreadcrumbName = (path, value) => {
        // Check if value is a numeric ID or UUID
        const isId = /^\d+$/.test(value) || /^[0-9a-fA-F-]{36}$/.test(value);
        if (isId) {
            return `Ref ID: ${value.slice(0, 8)}${value.length > 8 ? '...' : ''}`;
        }

        return breadcrumbNameMap[value.toLowerCase()] || value.charAt(0).toUpperCase() + value.slice(1).replace(/-/g, ' ');
    };

    if (loading || location.pathname === '/' || location.pathname === '/login' || location.pathname === '/signup') {
        return null;
    }

    return (
        <Box sx={{
            px: 4,
            py: 1,
            background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'rgba(255, 255, 255, 0.5)',
            backdropFilter: 'blur(12px)',
            borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.15)' : '1px solid #E2E8F0',
            mb: 0,
            transition: 'all 0.3s ease',
            zIndex: 10,
            position: 'relative'
        }}>
            <Breadcrumbs
                separator={<Box component="span" sx={{ color: darkMode ? '#00F3FF' : '#94A3B8', mx: 0.5, opacity: 0.5 }}>{"//"}</Box>}
                aria-label="breadcrumb"
            >
                <Link
                    component={RouterLink}
                    to="/"
                    sx={{
                        display: 'flex',
                        alignItems: 'center',
                        color: darkMode ? '#8892B0' : '#64748B',
                        textDecoration: 'none',
                        fontSize: '0.75rem',
                        fontWeight: 700,
                        letterSpacing: '0.1em',
                        textTransform: 'uppercase',
                        transition: 'color 0.2s',
                        '&:hover': { color: darkMode ? '#00F3FF' : '#2563EB' }
                    }}
                >
                    <Home sx={{ mr: 0.5, fontSize: 14 }} />
                    Root
                </Link>
                {pathnames.map((value, index) => {
                    const last = index === pathnames.length - 1;
                    const to = `/${pathnames.slice(0, index + 1).join('/')}`;
                    const displayName = getBreadcrumbName(to, value);

                    return last ? (
                        <Typography
                            key={to}
                            sx={{
                                fontSize: '0.75rem',
                                fontWeight: 700,
                                color: darkMode ? '#00F3FF' : '#1E293B',
                                letterSpacing: '0.05em',
                                textTransform: 'capitalize',
                                textShadow: darkMode ? '0 0 10px rgba(0, 243, 255, 0.3)' : 'none'
                            }}
                        >
                            {displayName}
                        </Typography>
                    ) : (
                        <Link
                            key={to}
                            component={RouterLink}
                            to={to}
                            sx={{
                                color: darkMode ? '#8892B0' : '#64748B',
                                textDecoration: 'none',
                                fontSize: '0.75rem',
                                fontWeight: 700,
                                letterSpacing: '0.1em',
                                textTransform: 'uppercase',
                                transition: 'color 0.2s',
                                '&:hover': { color: darkMode ? '#00F3FF' : '#2563EB' }
                            }}
                        >
                            {displayName}
                        </Link>
                    );
                })}
            </Breadcrumbs>
        </Box>
    );
};

export default BreadcrumbNav;
