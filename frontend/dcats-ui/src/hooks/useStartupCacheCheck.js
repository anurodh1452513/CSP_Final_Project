/**
 * useStartupCacheCheck - Automatic cache validation on app startup
 * 
 * This hook runs ONCE when the app loads and:
 * 1. Checks if cached data might be stale
 * 2. Clears caches if app version has changed
 * 3. Prevents legacy verdict data from persisting
 * 
 * CRITICAL: This prevents old verdict logic from appearing after restarts.
 */

import { useEffect, useRef } from 'react';

// App version - increment this to force cache clear on all clients
const APP_VERSION = '2.0.0-binary-verdict';
const VERSION_KEY = 'dcats_app_version';
const LAST_CLEAR_KEY = 'dcats_last_cache_clear';

/**
 * Clear all browser caches including verdict-related data
 */
const clearAllCaches = async () => {
  console.log('🔥 DCATS: Clearing all browser caches...');

  try {
    // Preserve auth tokens before clearing
    const authToken = localStorage.getItem('token'); // Correct key name
    const refreshToken = localStorage.getItem('refreshToken'); // Correct key name
    const user = localStorage.getItem('user'); // Preserve user data

    // Clear ALL localStorage except auth tokens
    const allKeys = Object.keys(localStorage);
    const keysToPreserve = ['token', 'refreshToken', 'user'];

    allKeys.forEach(key => {
      if (!keysToPreserve.includes(key)) {
        localStorage.removeItem(key);
      }
    });

    // Restore auth tokens
    if (authToken) localStorage.setItem('token', authToken);
    if (refreshToken) localStorage.setItem('refreshToken', refreshToken);
    if (user) localStorage.setItem('user', user);

    console.log('✓ LocalStorage cleared (auth preserved)');

    // Clear sessionStorage completely
    sessionStorage.clear();
    console.log('✓ SessionStorage cleared');

    // Clear Cache Storage API
    if ('caches' in window) {
      const cacheNames = await caches.keys();
      await Promise.all(cacheNames.map(name => caches.delete(name)));
      console.log('✓ Cache Storage API cleared');
    }

    // Unregister service workers
    if ('serviceWorker' in navigator) {
      const registrations = await navigator.serviceWorker.getRegistrations();
      for (const registration of registrations) {
        await registration.unregister();
      }
      console.log('✓ Service Workers unregistered');
    }

    // Clear IndexedDB
    if (window.indexedDB && window.indexedDB.databases) {
      try {
        const databases = await window.indexedDB.databases();
        for (const db of databases) {
          if (db.name) {
            window.indexedDB.deleteDatabase(db.name);
          }
        }
        console.log('✓ IndexedDB cleared');
      } catch (e) {
        // IndexedDB.databases() not supported in all browsers
        console.log('⚠ IndexedDB clear skipped (not supported)');
      }
    }

    return true;
  } catch (error) {
    console.error('Error clearing caches:', error);
    return false;
  }
};

/**
 * Check if caches should be cleared
 */
const shouldClearCache = () => {
  const storedVersion = localStorage.getItem(VERSION_KEY);
  const lastClear = localStorage.getItem(LAST_CLEAR_KEY);

  // Clear if version changed
  if (storedVersion !== APP_VERSION) {
    console.log(`🔄 Version change detected: ${storedVersion} → ${APP_VERSION}`);
    return true;
  }

  // Clear if last clear was more than 24 hours ago (safety net)
  if (lastClear) {
    const hoursSinceLastClear = (Date.now() - parseInt(lastClear, 10)) / (1000 * 60 * 60);
    if (hoursSinceLastClear > 24) {
      console.log(`🔄 Cache stale: ${hoursSinceLastClear.toFixed(1)} hours since last clear`);
      return true;
    }
  }

  return false;
};

/**
 * Custom hook for startup cache validation
 */
export const useStartupCacheCheck = () => {
  const hasRun = useRef(false);

  useEffect(() => {
    // Only run once per app instance
    if (hasRun.current) return;
    hasRun.current = true;

    const runStartupCheck = async () => {
      console.log('🔒 DCATS: Startup cache check running...');

      const storedVersion = localStorage.getItem(VERSION_KEY);
      if (storedVersion !== APP_VERSION) {
        console.log(`🔄 Version change detected: ${storedVersion} → ${APP_VERSION}. Performing targeted cleanup.`);

        // Preserve auth tokens (extra safety, though clearAllCaches should be updated)
        const keysToPreserve = ['token', 'refreshToken', 'user', VERSION_KEY, LAST_CLEAR_KEY];

        Object.keys(localStorage).forEach(key => {
          if (!keysToPreserve.includes(key)) {
            localStorage.removeItem(key);
          }
        });

        sessionStorage.clear();

        // Update version and timestamp
        localStorage.setItem(VERSION_KEY, APP_VERSION);
        localStorage.setItem(LAST_CLEAR_KEY, Date.now().toString());

        console.log('✅ Targeted cleanup complete. Version:', APP_VERSION);
      } else {
        console.log('✅ Cache valid. Version:', APP_VERSION);
      }
    };

    runStartupCheck();
  }, []);
};

/**
 * Force cache clear - can be called manually
 */
export const forceCacheClear = async () => {
  console.log('🔥 DCATS: Forcing complete cache clear...');
  await clearAllCaches();
  localStorage.setItem(VERSION_KEY, APP_VERSION);
  localStorage.setItem(LAST_CLEAR_KEY, Date.now().toString());
  console.log('✅ Forced cache clear complete');

  // Reload the page to apply changes
  window.location.reload();
};

export default useStartupCacheCheck;
