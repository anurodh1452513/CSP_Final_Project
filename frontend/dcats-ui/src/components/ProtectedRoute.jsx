import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-body)', color: 'var(--primary-color)' }}>
        <div className="cyber-loader">Verifying Credentials...</div>
      </div>
    );
  }

  if (!user) {
    console.log('🔍 ProtectedRoute: No user found, redirecting to login. User state:', user);
    console.log('🔍 ProtectedRoute: Available localStorage keys:', Object.keys(localStorage));
    console.log('🔍 ProtectedRoute: Token exists:', localStorage.getItem('token') ? 'YES' : 'NO');
    return <Navigate to="/login" replace />;
  }

  const userRole = (user.role || '').toUpperCase();
  const normalizedAllowedRoles = (allowedRoles || []).map(r => r.toUpperCase());

  if (allowedRoles && !normalizedAllowedRoles.includes(userRole)) {
    // If Admin tries to access User/Investigator pages, let them? 
    // Or redirect to Home.
    // Usually Admin should be allowed everywhere, or redirected to Admin panel.
    if (userRole === 'ADMIN') return children;

    return <Navigate to="/" replace />;
  }

  return children;
};

export default ProtectedRoute;
