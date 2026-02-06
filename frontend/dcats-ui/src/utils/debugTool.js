/**
 * Comprehensive Debug Tool for DCATS
 * Identifies all backend/frontend issues causing automatic logout and legacy data
 */

class DCATSDebugger {
  static async runFullDiagnostic() {
    console.log('🔍 ===== DCATS COMPREHENSIVE DIAGNOSTIC =====');
    
    // 1. Check Authentication State
    this.checkAuthState();
    
    // 2. Check Backend Connection
    await this.checkBackendConnection();
    
    // 3. Check Token Validity
    await this.checkTokenValidity();
    
    // 4. Check Storage State
    this.checkStorageState();
    
    // 5. Check Cache Issues
    this.checkCacheIssues();
    
    // 6. Check Network Issues
    await this.checkNetworkIssues();
    
    console.log('🔍 ===== DIAGNOSTIC COMPLETE =====');
  }
  
  static checkAuthState() {
    console.log('\n🔍 1. AUTHENTICATION STATE:');
    
    const token = localStorage.getItem('token');
    const refreshToken = localStorage.getItem('refreshToken');
    const user = localStorage.getItem('user');
    
    console.log('Token exists:', !!token);
    console.log('Refresh token exists:', !!refreshToken);
    console.log('User data exists:', !!user);
    
    if (token) {
      try {
        // Decode JWT token (simple decode)
        const payload = JSON.parse(atob(token.split('.')[1]));
        console.log('Token expires at:', new Date(payload.exp * 1000));
        console.log('Token expired:', payload.exp * 1000 < Date.now());
      } catch (e) {
        console.log('Token decode failed:', e.message);
      }
    }
  }
  
  static async checkBackendConnection() {
    console.log('\n🔍 2. BACKEND CONNECTION:');
    
    try {
      const response = await fetch('http://localhost:8000/api/', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      console.log('Backend status:', response.status);
      console.log('Backend reachable:', response.ok);
      
      if (!response.ok) {
        console.log('Backend error:', await response.text());
      }
    } catch (error) {
      console.log('Backend connection failed:', error.message);
    }
  }
  
  static async checkTokenValidity() {
    console.log('\n🔍 3. TOKEN VALIDITY:');
    
    const token = localStorage.getItem('token');
    if (!token) {
      console.log('No token to validate');
      return;
    }
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/users/me/', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      console.log('Token validation status:', response.status);
      
      if (response.ok) {
        const userData = await response.json();
        console.log('User data:', userData);
      } else {
        console.log('Token validation failed:', await response.text());
      }
    } catch (error) {
      console.log('Token validation error:', error.message);
    }
  }
  
  static checkStorageState() {
    console.log('\n🔍 4. STORAGE STATE:');
    
    // Check localStorage
    const lsKeys = Object.keys(localStorage);
    console.log('LocalStorage keys:', lsKeys);
    console.log('LocalStorage size:', JSON.stringify(localStorage).length, 'characters');
    
    // Check for problematic keys
    const problematicKeys = lsKeys.filter(key => 
      key.includes('scan') || 
      key.includes('recent') || 
      key.includes('dashboard') ||
      key.includes('dcats_')
    );
    console.log('Problematic keys:', problematicKeys);
    
    // Check sessionStorage
    const ssKeys = Object.keys(sessionStorage);
    console.log('SessionStorage keys:', ssKeys);
    console.log('SessionStorage size:', JSON.stringify(sessionStorage).length, 'characters');
  }
  
  static checkCacheIssues() {
    console.log('\n🔍 5. CACHE ISSUES:');
    
    // Check service workers
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.getRegistrations().then(registrations => {
        console.log('Service workers:', registrations.length);
        registrations.forEach(reg => console.log('SW:', reg.scope));
      });
    }
    
    // Check Cache API
    if ('caches' in window) {
      caches.keys().then(cacheNames => {
        console.log('Cache names:', cacheNames);
      });
    }
    
    // Check IndexedDB
    if (window.indexedDB && window.indexedDB.databases) {
      window.indexedDB.databases().then(databases => {
        console.log('IndexedDB databases:', databases);
      });
    }
  }
  
  static async checkNetworkIssues() {
    console.log('\n🔍 6. NETWORK ISSUES:');
    
    // Check CORS
    try {
      const response = await fetch('http://localhost:8000/api/token/', {
        method: 'OPTIONS',
        headers: {
          'Origin': 'http://localhost:3000',
          'Access-Control-Request-Method': 'POST',
          'Access-Control-Request-Headers': 'Content-Type'
        }
      });
      
      console.log('CORS preflight status:', response.status);
      console.log('CORS headers:', response.headers);
    } catch (error) {
      console.log('CORS check failed:', error.message);
    }
    
    // Check if backend is running
    try {
      const response = await fetch('http://localhost:8000/admin/', {
        method: 'GET'
      });
      console.log('Backend admin reachable:', response.ok);
    } catch (error) {
      console.log('Backend admin unreachable:', error.message);
    }
  }
  
  static forceCompleteCleanup() {
    console.log('\n🔥 FORCING COMPLETE CLEANUP:');
    
    // Clear everything except auth
    const token = localStorage.getItem('token');
    const refreshToken = localStorage.getItem('refreshToken');
    const user = localStorage.getItem('user');
    
    localStorage.clear();
    sessionStorage.clear();
    
    // Restore auth
    if (token) localStorage.setItem('token', token);
    if (refreshToken) localStorage.setItem('refreshToken', refreshToken);
    if (user) localStorage.setItem('user', user);
    
    console.log('Complete cleanup done');
  }
}

// Make it available globally
window.DCATSDebugger = DCATSDebugger;

console.log('🔍 DCATS Debugger loaded. Run DCATSDebugger.runFullDiagnostic() to start.');
