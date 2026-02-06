import React, { Suspense, lazy } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider as CustomThemeProvider, ThemeContext } from './context/ThemeContext';
import { GoogleOAuthProvider } from '@react-oauth/google';
import Navbar from './components/Navbar';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import './styles/components/navbar.css';
import './styles/global.css';

// Components
import LoadingSpinner from './components/LoadingSpinner';
import Footer from './components/Footer';
import ProtectedRoute from './components/ProtectedRoute';
import ScrollToTop from './components/ScrollToTop';
import GlobalShortcuts from './components/GlobalShortcuts';
import BreadcrumbNav from './components/BreadcrumbNav';

// Cache Manager for preventing legacy data issues
import CacheManager from './utils/cacheManager';

// Startup cache check - prevents legacy verdict data from persisting
import { useStartupCacheCheck } from './hooks/useStartupCacheCheck';
import { unregister as unregisterServiceWorker } from './serviceWorkerRegistration';

import { Box, ThemeProvider, createTheme, CssBaseline } from '@mui/material';

// Lazy-loaded Pages from routeConfig
import { Home, About, Login, Signup, GitHubCallback, MicrosoftCallback, AdminPanel, Dashboard, Scan, Cases, Reports, Security } from './routeConfig';

// Create Light Theme
// Create Light Theme - Cyber Future Palette
const lightTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#6366F1', // Electric Indigo
      light: '#818CF8',
      dark: '#4F46E5',
    },
    secondary: {
      main: '#06B6D4', // Cyber Cyan
      light: '#22D3EE',
      dark: '#0891B2',
    },
    background: {
      default: '#F8FAFC', // Slate 50 w/ blue tint
      paper: '#FFFFFF',
    },
    text: {
      primary: '#1E293B', // Slate 800
      secondary: '#64748B', // Slate 500
    },
    divider: '#E2E8F0',
  },
  typography: {
    fontFamily: "'Inter', 'Roboto', sans-serif",
    h1: { fontWeight: 700, letterSpacing: '-0.02em', color: '#1E293B' },
    h2: { fontWeight: 700, letterSpacing: '-0.01em', color: '#1E293B' },
    h3: { fontWeight: 700, color: '#1E293B' },
    h4: { fontWeight: 600, color: '#1E293B' },
    button: { textTransform: 'none', fontWeight: 600 },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: 'none',
          '&:hover': {
            boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)', // Indigo Glow
            transform: 'translateY(-1px)',
          },
          transition: 'all 0.2s ease-in-out',
        },
        containedPrimary: {
          background: 'linear-gradient(135deg, #6366F1 0%, #4F46E5 100%)',
        }
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          borderRadius: 16,
          border: '1px solid rgba(226, 232, 240, 0.8)',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)',
        }
      }
    }
  },
});



// Create Light Theme

// Create Dark Theme - Cyber HUD Palette
const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00F3FF', // Cyan Neon
      light: '#64FFDA',
      dark: '#00B8D4',
    },
    secondary: {
      main: '#6366F1', // Electric Indigo
    },
    background: {
      default: '#020C1B', // Deep Space Blue
      paper: 'rgba(2, 12, 27, 0.7)',
    },
    text: {
      primary: '#E6F1FF',
      secondary: '#8892B0',
    },
    divider: 'rgba(0, 243, 255, 0.2)',
  },
  typography: lightTheme.typography,
  components: {
    ...lightTheme.components,
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          borderRadius: 16,
          border: '1px solid rgba(0, 243, 255, 0.2)',
          backdropFilter: 'blur(10px)',
          boxShadow: '0 0 20px rgba(0, 243, 255, 0.05)',
        }
      }
    },
    MuiButton: {
      styleOverrides: {
        root: {
          ...lightTheme.components.MuiButton.styleOverrides.root,
          '&:hover': {
            boxShadow: '0 0 15px rgba(0, 243, 255, 0.4)',
          }
        }
      }
    }
  }
});

function AppContent() {
  const { darkMode } = React.useContext(ThemeContext);
  const theme = darkMode ? darkTheme : lightTheme;

  // Run startup cache validation to prevent legacy verdict data
  useStartupCacheCheck();

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <ScrollToTop />
        <GlobalShortcuts />
        <ToastContainer
          position="top-right"
          autoClose={3000}
          hideProgressBar={false}
          newestOnTop
          closeOnClick
          rtl={false}
          pauseOnFocusLoss
          draggable
          pauseOnHover
          theme={darkMode ? "dark" : "light"}
        />
        <div className={darkMode ? 'dark-theme' : 'light-theme'} style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
          <Navbar />
          <BreadcrumbNav />
          <Box sx={{ flex: 1 }}>
            <Suspense fallback={<LoadingSpinner fullScreen={false} />}>
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />
                <Route path="/signup" element={<Signup />} />
                <Route path="/auth/github/callback" element={<GitHubCallback />} />
                <Route path="/auth/microsoft/callback" element={<MicrosoftCallback />} />
                <Route path="/admin" element={
                  <ProtectedRoute allowedRoles={['Admin']}>
                    <AdminPanel />
                  </ProtectedRoute>
                } />
                <Route path="/dashboard" element={
                  <ProtectedRoute allowedRoles={['User', 'Investigator']}>
                    <Dashboard />
                  </ProtectedRoute>
                } />
                <Route path="/scan" element={
                  <ProtectedRoute allowedRoles={['User', 'Investigator']}>
                    <Scan />
                  </ProtectedRoute>
                } />
                <Route path="/cases" element={
                  <ProtectedRoute allowedRoles={['Investigator']}>
                    <Cases />
                  </ProtectedRoute>
                } />
                <Route path="/reports" element={
                  <ProtectedRoute allowedRoles={['User', 'Investigator']}>
                    <Reports />
                  </ProtectedRoute>
                } />
                <Route path="/security" element={
                  <ProtectedRoute allowedRoles={['Admin']}>
                    <Security />
                  </ProtectedRoute>
                } />
                <Route path="/about" element={<About />} />
                <Route path="*" element={<Navigate to="/" />} />
              </Routes>
            </Suspense>
          </Box>
          <Footer />
        </div>
      </Router>
    </ThemeProvider>
  );
}

function App() {
  React.useEffect(() => {
    // Initialize clean state on app start
    CacheManager.initializeCleanState();

    // Force unregister stale service workers
    unregisterServiceWorker();

    // Log app version for debugging
    console.log(` DCATS App v${CacheManager.VERSION} started`);
    console.log(` Started at: ${new Date().toISOString()}`);
  }, []);

  // Debug: Check if Google Client ID is loaded
  React.useEffect(() => {
    console.log('🔍 Google Client ID:', process.env.REACT_APP_GOOGLE_CLIENT_ID ? 'LOADED' : 'NOT FOUND');
    console.log('🔍 Client ID value:', process.env.REACT_APP_GOOGLE_CLIENT_ID);
  }, []);

  return (
    <GoogleOAuthProvider clientId={process.env.REACT_APP_GOOGLE_CLIENT_ID}>
      <AuthProvider>
        <CustomThemeProvider>
          <AppContent />
        </CustomThemeProvider>
      </AuthProvider>
    </GoogleOAuthProvider>
  );
}

export default App;
