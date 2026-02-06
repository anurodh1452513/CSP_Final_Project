import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/';

const api = axios.create({
    baseURL: API_URL,
    timeout: 30000, // 30 second timeout
});

api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        console.log('🔍 API DEBUG: Request URL:', config.baseURL + (config.url || ''));
        console.log('🔍 API DEBUG: Method:', config.method);
        console.log('🔍 API DEBUG: Token exists:', !!token);
        console.log('🔍 API DEBUG: Token preview:', token ? token.substring(0, 20) + '...' : 'none');

        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }

        // Add cache busting to prevent stale data
        if (config.method === 'get') {
            const separator = config.url.includes('?') ? '&' : '?';
            config.url += `${separator}_t=${Date.now()}`;
        }

        // Force Fresh Data (Limit Cache)
        config.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate';
        config.headers['Pragma'] = 'no-cache';
        config.headers['Expires'] = '0';

        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Enhanced response interceptor with data validation
api.interceptors.response.use(
    (response) => {
        console.log('🔍 API DEBUG: Response received:', response.config.url);
        console.log('🔍 API DEBUG: Response status:', response.status);

        // Validate dashboard data
        if (response.config.url.includes('dashboard')) {
            const data = response.data;
            if (data.metrics) {
                // Check for inconsistent data
                if (data.metrics.ai_detected > data.metrics.total_scans) {
                    console.warn('⚠️ Fixing inconsistent AI detection count');
                    data.metrics.ai_detected = Math.min(data.metrics.ai_detected, data.metrics.total_scans);
                }

                // Add timestamp if missing
                if (!data.timestamp) {
                    data.timestamp = Date.now();
                }
            }
        }

        return response;
    },
    (error) => {
        console.error('🔍 API DEBUG: Response error:', error);

        // Auto-refresh token on 401 errors (except for login endpoints)
        if (error.response && error.response.status === 401 && !error.config.url.includes('token/')) {
            console.log('🔄 Attempting token refresh...');

            const refreshToken = localStorage.getItem('refreshToken');
            if (refreshToken) {
                return api.post('token/refresh/', { refresh: refreshToken })
                    .then(response => {
                        const { access } = response.data;
                        localStorage.setItem('token', access);

                        // Retry original request with new token
                        error.config.headers['Authorization'] = `Bearer ${access}`;
                        return api.request(error.config);
                    })
                    .catch(refreshError => {
                        console.error('Token refresh failed:', refreshError);
                        // Only logout if refresh failed due to auth error, not network issues
                        if (refreshError.response && (refreshError.response.status === 401 || refreshError.response.status === 403)) {
                            localStorage.removeItem('token');
                            localStorage.removeItem('refreshToken');
                            window.location.href = '/login';
                        } else {
                            // Network error during refresh - don't logout
                            console.log('Network error during token refresh - keeping user logged in');
                        }
                        return Promise.reject(refreshError);
                    });
            }
        }

        if (!error.response) {
            console.error('💥 NETWORK ERROR: Server unreachable or CORS issue');
            try {
                const { toast } = require('react-toastify');
                toast.error(`GLOBAL NET ERROR: ${error.message || 'Server not reachable'}. Check browser console.`);
            } catch (e) {
                console.error("Failed to toast error", e);
            }
        } else {
            console.error(`❌ API ERROR: ${error.response.status} - ${error.response.statusText}`);
        }

        return Promise.reject(error);
    }
);


export const login = (email, password, role) => {
    return api.post('token/', { username: email, password, role });
};

export const verifyLogin2FA = (email, code) => {
    return api.post('token/verify-2fa/', { email, code });
};

export const googleLogin = (token, role) => {
    return api.post('token/google/', { token, role });
};

export const setup2FA = () => {
    return api.post('v1/users/setup-2fa/');
};

export const verify2FA = (code) => {
    return api.post('v1/users/verify-2fa/', { code });
};

export const disable2FA = () => {
    return api.post('v1/users/disable-2fa/');
};

export const getMe = () => {
    return api.get('v1/users/me/');
};

export const register = (userData) => {
    return api.post('v1/users/', userData);
};

export const getDashboard = () => {
    return api.get('v1/dashboard/');
};

export const getCases = () => {
    return api.get('v1/cases/');
};

export const createCase = (data) => {
    return api.post('v1/cases/', data);
};

export const updateCase = (caseId, data) => {
    return api.patch(`v1/cases/${caseId}/`, data);
};

export const createCaseNote = (data) => {
    return api.post('v1/cases/notes/', data);
};

export const getCaseNotes = () => {
    return api.get('v1/cases/notes/');
};

export const attachEvidenceToCase = (caseId, scanId) => {
    return api.post(`v1/cases/${caseId}/attach_evidence/`, { scan_id: scanId });
};

export const getReports = () => {
    return api.get('v1/reports/');
};

export const getReport = (id) => {
    return api.get(`v1/reports/${id}/`);
};

export const getUsers = () => {
    return api.get('v1/users/');
};

export const updateUser = (userId, userData) => {
    return api.patch(`v1/users/${userId}/`, userData);
};

export const getLogs = () => {
    return api.get('v1/logs/');
};

export const getAdminSettings = () => {
    return api.get('v1/admin/settings/');
};

export const updateAdminSettings = (data) => {
    return api.put('v1/admin/settings/', data);
};

export const getAdminStats = () => {
    return api.get('v1/admin/stats/');
};

export const getMyScans = (params = {}) => {
    return api.get('v1/scans/', { params });
};

export const getScan = (id) => {
    return api.get(`v1/scans/${id}/`);
};

export const getOSINTStatus = () => {
    return api.get('v1/osint/status/');
};

export const deleteScan = (id) => {
    return api.delete(`v1/scans/${id}/`);
};

export const getTakedownDraft = (id) => {
    return api.get(`v1/scans/${id}/takedown/`);
};

export const getDecryptedFile = (id) => {
    return api.get(`v1/scans/${id}/decrypted-view/`, {
        responseType: 'blob'
    });
};

export const purgeHistory = () => {
    return api.delete('v1/scans/purge_history/');
};

export const purgeLogs = () => {
    return api.delete('v1/logs/purge-logs/');
};

export const generateReportFromScan = (scanId) => {
    return api.post('v1/reports/generate-from-scan/', { scan_id: scanId });
};

export const lookupOSINT = (tool, query) => {
    return api.post('v1/osint/lookup/', { tool, query });
};

export const scanFile = (formData) => {
    return api.post('v1/scans/', formData);
};

export const scanFileAI = (formData) => {
    // Corrected endpoint for real-time multi-signal AI detection
    // Using the default api instance ensures the api/v1/ prefix and auth headers are applied correctly
    return api.post('v1/ai_scan/scan-file/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        },
        timeout: 60000 // Multi-signal AI scan can take longer
    });
};

export const nextScan = (id) => {
    return api.post(`v1/scans/${id}/next-scan/`);
};

export const updateScan = (id, data) => {
    return api.patch(`v1/scans/${id}/`, data);
};

export const archiveScan = (id) => {
    return api.post(`v1/scans/${id}/archive/`);
};

export const scanUrlAI = (data) => {
    return api.post('v1/ai_scan/scan-url/', data);
};


export default api;
