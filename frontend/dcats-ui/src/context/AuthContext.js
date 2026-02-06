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
    let isMounted = true;

    if (token) {
      setLoading(true);
      // Verify token and get user info
      api.get('v1/users/me/')
        .then(response => {
          if (isMounted) {
            setUser(response.data);
            setLoading(false);
          }
        })
        .catch(error => {
          console.error("Session verification failed:", error);

          // Only logout on authentication errors, not network errors
          if (error.response && (error.response.status === 401 || error.response.status === 403)) {
            console.log("Authentication failed - logging out");
            if (isMounted) {
              logout();
              setLoading(false);
            }
          } else {
            // Network errors or other issues - don't logout
            console.log("Network or server error - keeping user logged in");
            if (!error.response && isMounted) {
              const { toast } = require('react-toastify');
              toast.warning(`Connection issue: ${error.message}. You remain logged in.`);
            }
            if (isMounted) {
              setLoading(false);
            }
          }
        });
    } else {
      setLoading(false);
    }

    return () => { isMounted = false; };
  }, [token]);

  const refreshToken = async () => {
    try {
      const refresh = localStorage.getItem('refreshToken');
      if (!refresh) {
        throw new Error('No refresh token available');
      }

      const response = await api.post('token/refresh/', { refresh });
      const { access } = response.data;

      localStorage.setItem('token', access);
      setToken(access);

      return access;
    } catch (error) {
      console.error('Token refresh failed:', error);
      // Only logout on authentication errors, not network issues
      if (error.response && (error.response.status === 401 || error.response.status === 403)) {
        logout();
      }
      throw error;
    }
  };

  const login = async (email, password, role = 'USER') => {
    try {
      const response = await api.post('token/', {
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
      // Propagation: Throw the error object directly so the calling component can check error.response
      throw error;
    }
  };

  const verify2FA = async (email, code) => {
    try {
      const response = await api.post('token/verify-2fa/', {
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
      throw error;
    }
  };

  const verify2FALogin = verify2FA; // Alias for compatibility

  const googleLogin = async (credential, role = 'USER') => {
    try {
      const response = await api.post('token/google/', {
        token: credential,
        role: role.toUpperCase()
      });

      // Check if response exists and has data
      if (!response || !response.data) {
        throw new Error('Invalid response from server');
      }

      // Since 2FA is disabled, handle direct login
      if (response.data.access && response.data.user) {
        const { access, refresh, user } = response.data;

        // Store tokens
        localStorage.setItem('token', access);
        localStorage.setItem('refreshToken', refresh);

        // Update user state
        setUser(user);
        setToken(access);

        return {
          success: true,
          role: user.role,
          user: user
        };
      }

      throw new Error('Invalid login response');
    } catch (error) {
      console.error('Google login error:', error);
      throw error;
    }
  };

  const githubLogin = async (code, role = 'USER') => {
    try {
      const response = await api.post('token/github/', {
        code: code,
        role: role.toUpperCase()
      });

      if (response.data.access && response.data.user) {
        const { access, refresh, user } = response.data;
        localStorage.setItem('token', access);
        localStorage.setItem('refreshToken', refresh);
        setUser(user);
        setToken(access);
        return { success: true, role: user.role, user: user };
      }
      throw new Error('Invalid login response');
    } catch (error) {
      console.error('GitHub login error:', error);
      throw error;
    }
  };

  const microsoftLogin = async (code, role = 'USER') => {
    try {
      const response = await api.post('token/microsoft/', {
        code: code,
        role: role.toUpperCase()
      });

      if (response.data.access && response.data.user) {
        const { access, refresh, user } = response.data;
        localStorage.setItem('token', access);
        localStorage.setItem('refreshToken', refresh);
        setUser(user);
        setToken(access);
        return { success: true, role: user.role, user: user };
      }
      throw new Error('Invalid login response');
    } catch (error) {
      console.error('Microsoft login error:', error);
      throw error;
    }
  };

  const signup = async (name, email, password, role = 'USER') => {
    try {
      const response = await api.post('v1/users/', {
        full_name: name,
        email,
        password,
        role
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  };

  const logout = () => {
    console.log('🔍 LOGOUT TRIGGERED - Stack trace:', new Error().stack);
    console.log('🔍 LOGOUT TRIGGERED - Current token:', localStorage.getItem('token') ? 'exists' : 'missing');
    console.log('🔍 LOGOUT TRIGGERED - Current user:', user ? 'exists' : 'missing');

    // Clear authentication tokens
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
    signup,
    verify2FA,
    verify2FALogin,
    googleLogin,
    githubLogin,
    microsoftLogin,
    logout,
    refreshToken,
    isAdmin,
    isInvestigator
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
