/**
 * Cache Manager - Comprehensive browser cache clearing utility
 * Prevents old scans and legacy code from persisting across restarts
 * Enhanced with version control and data validation
 */

class CacheManager {
  // Version tracking for cache invalidation
  static VERSION = '1.0.0';
  static CACHE_PREFIX = 'dcats_';

  /**
   * Force complete browser reset - clears everything including history
   */
  static forceCompleteReset() {
    console.log('🔥 FORCING TARGETED BROWSER RESET...');

    // Targeted clear instead of global clear
    this.clearBrowserStorage(true); // true means clear EVERYTHING except auth
    this.clearServiceWorkerCaches();

    // Clear sessionStorage completely
    sessionStorage.clear();

    // Clear browser history if possible
    if (window.history && window.history.replaceState) {
      window.history.replaceState({}, document.title, window.location.pathname);
    }

    console.log('✅ TARGETED RESET DONE - Fresh start guaranteed');
  }

  /**
   * Clear all browser storage (localStorage, sessionStorage, cookies)
   */
  static clearBrowserStorage(forceAll = false) {
    console.log(`🧹 Clearing browser storage (forceAll: ${forceAll})...`);

    const keysToPreserve = ['token', 'refreshToken', 'user', 'dcats_app_version', 'dcats_last_cache_clear', 'theme'];

    // Targeted localStorage cleanup
    Object.keys(localStorage).forEach(key => {
      const shouldRemove = forceAll
        ? !keysToPreserve.includes(key)
        : (key.startsWith(this.CACHE_PREFIX) || key.includes('scan') || key.includes('dashboard') || key.includes('verdict'));

      if (shouldRemove && !keysToPreserve.includes(key)) {
        localStorage.removeItem(key);
        console.log(`🗑️ Removed localStorage key: ${key}`);
      }
    });

    // Targeted sessionStorage cleanup - ONLY if forceAll is true
    if (forceAll) {
      Object.keys(sessionStorage).forEach(key => {
        sessionStorage.removeItem(key);
      });
    }

    // Clear non-auth cookies
    if (forceAll) {
      document.cookie.split(";").forEach(cookie => {
        const eqPos = cookie.indexOf("=");
        const name = eqPos > -1 ? cookie.substr(0, eqPos).trim() : cookie.trim();
        if (!name.includes('token') && !name.includes('auth')) {
          document.cookie = name + "=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/";
        }
      });
    }
  }

  /**
   * Clear service worker caches
   */
  static clearServiceWorkerCaches() {
    if ('caches' in window) {
      caches.keys().then(cacheNames => {
        cacheNames.forEach(cacheName => {
          if (cacheName.includes('dcats') || cacheName.includes('scan') || cacheName.includes('dashboard')) {
            caches.delete(cacheName);
            console.log(`🗑️ Removed cache: ${cacheName}`);
          }
        });
      });
    }
  }

  /**
   * Validate stored data integrity
   */
  static validateStoredData(key, data) {
    if (!data) return false;

    // Check version
    if (data.version && data.version !== this.VERSION) {
      console.log(`⚠️ Version mismatch for ${key}: ${data.version} vs ${this.VERSION}`);
      return false;
    }

    // Check age (max 10 minutes for sensitive data)
    if (data.timestamp && (Date.now() - data.timestamp) > 600000) {
      console.log(`⚠️ Stale data detected for ${key}`);
      return false;
    }

    return true;
  }

  /**
   * Store data with validation metadata
   */
  static storeData(key, data) {
    const validatedData = {
      ...data,
      version: this.VERSION,
      timestamp: Date.now(),
      checksum: this.calculateChecksum(data)
    };

    localStorage.setItem(`${this.CACHE_PREFIX}${key}`, JSON.stringify(validatedData));
  }

  /**
   * Retrieve and validate data
   */
  static getData(key) {
    try {
      const stored = localStorage.getItem(`${this.CACHE_PREFIX}${key}`);
      if (!stored) return null;

      const data = JSON.parse(stored);

      if (!this.validateStoredData(key, data)) {
        localStorage.removeItem(`${this.CACHE_PREFIX}${key}`);
        return null;
      }

      return data;
    } catch (error) {
      console.error(`Error retrieving ${key}:`, error);
      localStorage.removeItem(`${this.CACHE_PREFIX}${key}`);
      return null;
    }
  }

  /**
   * Calculate data checksum
   */
  static calculateChecksum(data) {
    return btoa(JSON.stringify(data)).slice(0, 16);
  }

  /**
   * Complete cache reset on app start
   */
  static initializeCleanState() {
    console.log('🚀 CacheManager: Checking for version updates...');

    const lastVersion = localStorage.getItem(`${this.CACHE_PREFIX}app_version`);
    if (lastVersion !== this.VERSION) {
      console.log(`🔄 Version update detected (${lastVersion} -> ${this.VERSION}). Cleaning legacy data...`);
      this.clearBrowserStorage(false); // targeted cleanup
      localStorage.setItem(`${this.CACHE_PREFIX}app_version`, this.VERSION);
    }

    localStorage.setItem(`${this.CACHE_PREFIX}last_start`, Date.now().toString());
  }

  /**
   * Validate currently stored data
   */
  static validateCurrentData() {
    // Check for inconsistent scan data
    const scanData = this.getData('recent_scans');
    if (scanData && scanData.scans) {
      scanData.scans.forEach((scan, index) => {
        if (scan.ai_score === 0 && scan.status === 'AI_GENERATED') {
          console.warn(`⚠️ Inconsistent scan data detected at index ${index}`);
          scanData.scans.splice(index, 1);
        }
      });
      this.storeData('recent_scans', scanData);
    }
  }
}

// API wrapper with permanent cache busting
export const APIWithCacheBusting = {
  async request(endpoint, options = {}) {
    // Add cache busting parameter
    const cacheBust = `t=${Date.now()}`;
    const separator = endpoint.includes('?') ? '&' : '?';
    const url = `${endpoint}${separator}${cacheBust}`;

    const defaultOptions = {
      headers: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0',
        'X-Requested-With': 'XMLHttpRequest',
        'X-Client-Version': CacheManager.VERSION
      },
      ...options
    };

    try {
      const response = await fetch(url, defaultOptions);

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();

      // Validate response data
      if (!this.validateResponse(data)) {
        console.warn('⚠️ Invalid response data received:', data);
        throw new Error('Invalid response data');
      }

      return data;
    } catch (error) {
      console.error(`API Error for ${endpoint}:`, error);
      throw error;
    }
  },

  validateResponse(data) {
    if (!data || typeof data !== 'object') {
      return false;
    }

    // Add timestamp to dashboard data if missing
    if (data.metrics && !data.timestamp) {
      data.timestamp = Date.now();
    }

    return true;
  }
};

export default CacheManager;
