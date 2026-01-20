import React, { createContext, useState, useContext, useEffect } from 'react';
import api from '../services/api';

export const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      // Verify token and get user info
      api.get('v1/users/me/')
        .then(response => {
          setUser(response.data);
        })
        .catch(() => {
          logout();
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      setLoading(false);
    }
  }, [token]);

  const login = async (email, password, role = 'USER') => {
    try {
      const response = await api.post('/token/', {
        email,
        password,
        role
      });

      // Check if response exists and has data
      if (!response || !response.data) {
        throw new Error('Invalid response from server');
      }

      if (response.data.two_factor_required) {
        return {
          twoFactorRequired: true,
          email: response.data.email || email,
          isEmailOtp: response.data.is_email_otp || false,
          setupRequired: response.data.setup_required || false,
          qrCode: response.data.qr_code,
          debug_otp: response.data.debug_otp
        };
      }

      // Validate required fields for successful login
      if (!response.data.access || !response.data.user) {
        throw new Error('Invalid login response: missing access token or user data');
      }

      const { access, refresh, user: userData } = response.data;
      localStorage.setItem('token', access);
      localStorage.setItem('refreshToken', refresh);
      setToken(access);
      setUser(userData);
      return { success: true, role: userData.role };
    } catch (error) {
      // Enhanced error handling
      if (error.response) {
        // Server responded with error status
        const errorMessage = error.response.data?.error || error.response.data?.detail || `Login failed: ${error.response.status}`;
        throw new Error(errorMessage);
      } else if (error.request) {
        // Network error
        throw new Error('Network error: Unable to connect to server. Please check your connection.');
      } else {
        // Other error
        throw new Error(error.message || 'An unexpected error occurred during login');
      }
    }
  };

  const verify2FA = async (email, code) => {
    try {
      const response = await api.post('/token/verify-2fa/', {
        email,
        code
      });

      // Check if response exists and has data
      if (!response || !response.data) {
        throw new Error('Invalid response from server');
      }

      // Validate required fields
      if (!response.data.access || !response.data.user) {
        throw new Error('Invalid 2FA response: missing access token or user data');
      }

      const { access, refresh, user: userData } = response.data;
      localStorage.setItem('token', access);
      localStorage.setItem('refreshToken', refresh);
      setToken(access);
      setUser(userData);
      return { success: true, role: userData.role };
    } catch (error) {
      // Enhanced error handling
      if (error.response) {
        const errorMessage = error.response.data?.error || error.response.data?.detail || `2FA verification failed: ${error.response.status}`;
        throw new Error(errorMessage);
      } else if (error.request) {
        throw new Error('Network error: Unable to connect to server. Please check your connection.');
      } else {
        throw new Error(error.message || 'An unexpected error occurred during 2FA verification');
      }
    }
  };

  const verify2FALogin = verify2FA; // Alias for compatibility

  const googleLogin = async (credential, role = 'USER') => {
    try {
      const response = await api.post('/token/google/', {
        token: credential,
        role
      });

      // Check if response exists and has data
      if (!response || !response.data) {
        throw new Error('Invalid response from server');
      }

      if (response.data.two_factor_required) {
        return {
          twoFactorRequired: true,
          email: response.data.email || '',
          isEmailOtp: response.data.is_email_otp || false,
          debug_otp: response.data.debug_otp
        };
      }

      // Validate required fields for successful login
      if (!response.data.access || !response.data.user) {
        throw new Error('Invalid Google login response: missing access token or user data');
      }

      const { access, refresh, user: userData } = response.data;
      localStorage.setItem('token', access);
      localStorage.setItem('refreshToken', refresh);
      setToken(access);
      setUser(userData);
      return { success: true, role: userData.role };
    } catch (error) {
      // Enhanced error handling
      if (error.response) {
        const errorMessage = error.response.data?.error || error.response.data?.detail || `Google login failed: ${error.response.status}`;
        throw new Error(errorMessage);
      } else if (error.request) {
        throw new Error('Network error: Unable to connect to server. Please check your connection.');
      } else {
        throw new Error(error.message || 'An unexpected error occurred during Google login');
      }
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('refreshToken');
    setToken(null);
    setUser(null);
  };

  const isAdmin = () => {
    return user && user.role === 'ADMIN';
  };

  const isInvestigator = () => {
    return user && (user.role === 'ADMIN' || user.role === 'INVESTIGATOR');
  };

  const value = {
    user,
    role: user?.role,
    token,
    loading,
    login,
    verify2FA,
    verify2FALogin,
    googleLogin,
    logout,
    isAdmin,
    isInvestigator
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
