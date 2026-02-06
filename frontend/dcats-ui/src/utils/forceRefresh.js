/**
 * Force Refresh Tool - Clears all caches and forces reload
 */

// Clear all caches and reload
const forceRefresh = () => {
  console.log('🔄 FORCING COMPLETE REFRESH...');

  // Clear localStorage except auth
  const token = localStorage.getItem('token');
  const refreshToken = localStorage.getItem('refreshToken');
  const user = localStorage.getItem('user');

  localStorage.clear();

  if (token) localStorage.setItem('token', token);
  if (refreshToken) localStorage.setItem('refreshToken', refreshToken);
  if (user) localStorage.setItem('user', user);

  // Clear sessionStorage
  sessionStorage.clear();

  // Clear service workers
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.getRegistrations().then(registrations => {
      registrations.forEach(registration => {
        registration.unregister();
      });
    });
  }

  // Clear caches
  if ('caches' in window) {
    caches.keys().then(cacheNames => {
      return Promise.all(cacheNames.map(cacheName => caches.delete(cacheName)));
    });
  }

  // Force reload with cache busting
  setTimeout(() => {
    window.location.reload(true);
  }, 1000);
};

// Make it available globally
window.forceRefresh = forceRefresh;

console.log('🔄 Force refresh tool loaded. Run forceRefresh() to clear everything and reload.');
