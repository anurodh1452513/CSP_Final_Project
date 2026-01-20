import axios from 'axios';

const API_URL = 'http://localhost:8000/api/';

const api = axios.create({
    baseURL: API_URL,
});

api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`; // Corrected syntax
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response && error.response.status === 401) {
            localStorage.removeItem('token');
            // Avoid infinite loop if we're already on login
            if (!window.location.pathname.includes('/login')) {
                window.location.href = '/login?expired=true';
            }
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

export const getMyScans = () => {
    return api.get('v1/scans/');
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

export const nextScan = (id) => {
    return api.post(`v1/scans/${id}/next-scan/`);
};

export const updateScan = (id, data) => {
    return api.patch(`v1/scans/${id}/`, data);
};

export default api;
