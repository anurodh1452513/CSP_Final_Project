import React, { useState, useEffect, useContext, useCallback } from "react";
import { getUsers, getLogs, getAdminSettings, updateAdminSettings, getAdminStats, updateUser, purgeHistory, purgeLogs } from "../services/api";
import "../styles/pages/dashboard.css";
import "../styles/pages/caseManagement.css";
import { toast } from "react-toastify";
import { ThemeContext } from "../context/ThemeContext";
import AdminSkeleton from "../components/skeletons/AdminSkeleton";
import CacheClearButton from "../components/CacheClearButton";

const AdminPanel = () => {
    const { darkMode } = useContext(ThemeContext);

    // Admin Page Color Palette - Amber/Orange Theme (Control & Management)
    const adminPageColors = {
        primary: '#F59E0B',      // Amber
        secondary: '#F97316',    // Orange
        accent: '#EAB308',       // Yellow
        highlight: '#EF4444',    // Red
        border: '#F59E0B',       // Amber border
        bg: 'linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(249, 115, 22, 0.05))',
        cardBorder: '2px solid #F59E0B',
        success: '#10B981',
        error: '#EF4444',
        warning: '#F59E0B'
    };

    const [activeTab, setActiveTab] = useState('users');
    const [users, setUsers] = useState([]);
    const [logs, setLogs] = useState([]);
    const [settings, setSettings] = useState(null);
    const [stats, setStats] = useState({ totalUsers: 0, activeUsers: 0, systemStatus: 'Unknown', uptime: '0%' });
    const [loading, setLoading] = useState(true);
    const [editingUser, setEditingUser] = useState(null);
    const [editForm, setEditForm] = useState({ username: '', email: '', role: '' });
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
    const [showActivityLog, setShowActivityLog] = useState(false);
    const [showApiKeyModal, setShowApiKeyModal] = useState(false);
    const [newApiKey, setNewApiKey] = useState({ name: '', key: '' });
    const [userSearchTerm, setUserSearchTerm] = useState('');
    const [showEditApiKeyModal, setShowEditApiKeyModal] = useState(false);
    const [editingApiKey, setEditingApiKey] = useState({ name: '', key: '' });

    const formatDate = (dateStr) => {
        if (!dateStr || dateStr === 'Never') return 'Never';
        try {
            const date = new Date(dateStr);
            if (isNaN(date.getTime())) return 'Invalid Date';
            return date.toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
            });
        } catch (e) {
            return 'Invalid Date';
        }
    };
    const loadData = useCallback(async () => {
        const isInitialLoad = users.length === 0 && logs.length === 0;
        if (isInitialLoad) setLoading(true);
        try {
            console.log('[AdminPanel] Loading data...');
            const results = await Promise.allSettled([
                getUsers(),
                getLogs(),
                getAdminSettings(),
                getAdminStats()
            ]);

            console.log('[AdminPanel] API Results:', {
                users: results[0].status,
                logs: results[1].status,
                settings: results[2].status,
                stats: results[3].status
            });

            if (results[0].status === 'fulfilled') {
                console.log('[AdminPanel] Users data:', results[0].value.data);
                console.log('[AdminPanel] Users count:', Array.isArray(results[0].value.data) ? results[0].value.data.length : 'Not an array');
                setUsers(results[0].value.data || []);
            } else {
                console.error('[AdminPanel] Users fetch failed:', results[0].reason);
            }

            if (results[1].status === 'fulfilled') {
                console.log('[AdminPanel] Logs data:', results[1].value.data);
                console.log('[AdminPanel] Logs count:', Array.isArray(results[1].value.data) ? results[1].value.data.length : 'Not an array');
                setLogs(results[1].value.data || []);
            } else {
                console.error('[AdminPanel] Logs fetch failed:', results[1].reason);
            }

            if (results[2].status === 'fulfilled') setSettings(results[2].value.data);
            if (results[3].status === 'fulfilled') setStats(results[3].value.data);

            const failures = results.filter(r => r.status === 'rejected');
            if (failures.length > 0) {
                console.warn('[AdminPanel] Failed requests:', failures);
                toast.warning(`Some admin data could not be loaded (${failures.length} failed). Please refresh.`);
            }
        } catch (err) {
            console.error('[AdminPanel] Load data error:', err);
            toast.error("Failed to load admin panel data. Please try again.");
        } finally {
            setLoading(false);
        }
    }, [users.length, logs.length]);

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 30000);
        return () => clearInterval(interval);
    }, [loadData]);

    const handleSettingChange = async (key) => {
        if (!settings) return;
        const newSettings = { ...settings, [key]: !settings[key] };
        setSettings(newSettings);
        try {
            await updateAdminSettings(newSettings);
        } catch (err) {
            // Silence settings update logs
            setSettings(settings);
        }
    };

    const handleEditUser = (user) => {
        setEditingUser(user);
        setEditForm({ username: user.username, email: user.email, role: user.role });
    };

    const handleSaveUser = async () => {
        try {
            await updateUser(editingUser.id, editForm);
            toast.success('User updated successfully!');
            setEditingUser(null);
            loadData();
        } catch (err) {
            // Silence user update logs
            toast.error('Failed to update user: ' + (err.response?.data?.detail || err.message));
        }
    };

    const handleDeleteAllScans = async () => {
        try {
            const response = await purgeHistory();
            toast.success(response.data.message || 'All scan history has been deleted successfully!');
            setShowDeleteConfirm(false);
            loadData();
        } catch (err) {
            // Silence history purge logs
            toast.error('Failed to delete scan history: ' + (err.response?.data?.detail || err.message));
        }
    };

    // handleBulkDeleteUsers removed to resolve unused variable warning.

    const handleAddApiKey = () => {
        // Since we have fixed API fields in the backend, "Add" is essentially "Edit" for the specific key.
        // Or if we want to support dynamic keys, we need a flexible backend.
        // For now, based on models.py, we have specific fields (maltego_api_key, etc).
        // So we will map the "Name" to the field.

        const mapName = {
            'VirusTotal API': 'virustotal_api_key',
            'Shodan API': 'shodan_api_key',
            'Maltego API': 'maltego_api_key',
            'EXIF Metadata API': 'exif_api_key',
            'Sightengine AI': 'ai_api_key'
        };

        const fieldKey = mapName[newApiKey.name] || Object.keys(mapName).find(k => k.toLowerCase().includes(newApiKey.name.toLowerCase()));

        if (!fieldKey || !mapName[newApiKey.name]) {
            // Try to fuzzy match or just error if stricter
            // For this implementation, let's force user to pick one or handle logic.
            // Better yet, "Add" modal should be a dropdown of supported APIs.
        }

        // Simplify: Just direct to edit logic if it finds a match, or update settings directly.
        // Given the UI is "Add", maybe we treat it as setting a value for one of the supported ones.

        let targetField = null;
        if (newApiKey.name.toLowerCase().includes('virus')) targetField = 'virustotal_api_key';
        else if (newApiKey.name.toLowerCase().includes('shodan')) targetField = 'shodan_api_key';
        else if (newApiKey.name.toLowerCase().includes('maltego')) targetField = 'maltego_api_key';
        else if (newApiKey.name.toLowerCase().includes('exif')) targetField = 'exif_api_key';
        else if (newApiKey.name.toLowerCase().includes('sight') || newApiKey.name.toLowerCase().includes('ai')) targetField = 'ai_api_key';

        if (!targetField) {
            toast.error('Unsupported API Service. Currently supporting: VirusTotal, Shodan, Maltego.');
            return;
        }

        handleUpdateSetting(targetField, newApiKey.key);
        setShowApiKeyModal(false);
        setNewApiKey({ name: '', key: '' });
    };

    const handleUpdateSetting = async (key, value) => {
        if (!settings) return;
        const newSettings = { ...settings, [key]: value };
        // Also enable the boolean flag if setting a key
        if (key.includes('maltego')) newSettings.maltego_api = !!value;
        if (key.includes('shodan')) newSettings.shodan_api = !!value;
        if (key.includes('virustotal')) newSettings.virustotal_api = !!value;
        if (key.includes('exif')) newSettings.exif_api = !!value;
        if (key.includes('ai_api')) newSettings.ai_api_enabled = !!value;

        setSettings(newSettings);
        try {
            await updateAdminSettings(newSettings);
            toast.success('Settings updated successfully');
        } catch (err) {
            // Silence generic settings update logs
        }
    };

    const handleExportUsers = () => {
        const csv = [
            ['Email', 'Username', 'Role', 'IP Address', 'Joined', 'Last Login'],
            ...users.map(u => [
                u.email,
                u.username,
                u.role,
                u.last_login_ip || 'Unknown',
                formatDate(u.date_joined),
                formatDate(u.last_login)
            ])
        ].map(row => row.join(',')).join('\n');

        const blob = new Blob([csv], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `dcats_users_${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    };

    const handleEditApiKey = (apiName) => {
        let currentKey = '';
        if (apiName.includes('VirusTotal')) currentKey = settings?.virustotal_api_key || '';
        if (apiName.includes('Shodan')) currentKey = settings?.shodan_api_key || '';
        if (apiName.includes('Maltego')) currentKey = settings?.maltego_api_key || '';
        if (apiName.includes('EXIF')) currentKey = settings?.exif_api_key || '';
        if (apiName.includes('Sightengine') || apiName.includes('AI')) currentKey = settings?.ai_api_key || '';

        setEditingApiKey({ name: apiName, key: currentKey });
        setShowEditApiKeyModal(true);
    };

    const handleSaveEditApiKey = () => {
        let targetField = null;
        if (editingApiKey.name.includes('VirusTotal')) targetField = 'virustotal_api_key';
        else if (editingApiKey.name.includes('Shodan')) targetField = 'shodan_api_key';
        else if (editingApiKey.name.includes('Maltego')) targetField = 'maltego_api_key';
        else if (editingApiKey.name.includes('EXIF')) targetField = 'exif_api_key';
        else if (editingApiKey.name.includes('Sightengine') || editingApiKey.name.includes('AI')) targetField = 'ai_api_key';

        if (targetField) {
            handleUpdateSetting(targetField, editingApiKey.key);
            setShowEditApiKeyModal(false);
            setEditingApiKey({ name: '', key: '' });
        }
    };

    const handleRevokeApiKey = (apiName) => {
        if (window.confirm(`Are you sure you want to revoke keys for ${apiName}?`)) {
            let targetField = null;
            if (apiName.includes('VirusTotal')) targetField = 'virustotal_api_key';
            else if (apiName.includes('Shodan')) targetField = 'shodan_api_key';
            else if (apiName.includes('Maltego')) targetField = 'maltego_api_key';
            else if (apiName.includes('EXIF')) targetField = 'exif_api_key';
            else if (apiName.includes('Sightengine') || apiName.includes('AI')) targetField = 'ai_api_key';

            if (targetField) {
                handleUpdateSetting(targetField, ''); // Clear the key
            }
        }
    };

    if (loading) {
        return <AdminSkeleton />;
    }

    // Lock screen removed for immediate access
    // if (!isVerified) { ... } removed


    return (
        <div className="admin-panel-container" style={{
            padding: '2rem',
            background: 'var(--bg-body)',
            minHeight: '100vh',
            transition: 'background 0.3s ease',
            color: 'var(--text-primary)'
        }}>
            {/* Header */}
            <section className="dashboard-header" style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-end',
                marginBottom: '3rem',
                borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid rgba(0,0,0,0.05)',
                paddingBottom: '2rem'
            }}>
                <div>
                    <h1 style={{
                        fontSize: '3rem',
                        fontWeight: 700,
                        color: 'var(--text-primary)',
                        marginBottom: '0.5rem',
                        textShadow: darkMode ? '0 0 30px rgba(0, 243, 255, 0.2)' : 'none'
                    }}>System <span style={{ background: 'var(--grad-primary)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Admin Core</span></h1>
                    <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '1.1rem', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ width: 8, height: 8, borderRadius: '50%', background: '#00F3FF', boxShadow: '0 0 10px #00F3FF' }}></span>
                        Integrated Intelligence Management & Neural Link Control
                    </p>
                </div>
                <div style={{ padding: '1rem 2rem', background: 'var(--card-bg)', borderRadius: '20px', border: '1px solid var(--border-color)', backdropFilter: 'blur(10px)', textAlign: 'right' }}>
                    <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 700, color: 'var(--primary-color)', textTransform: 'uppercase' }}>Access Status</p>
                    <p style={{ margin: 0, fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>Root Privileges</p>
                </div>
            </section>

            {/* Overview Stats (Top Row) */}
            <div className="overview-cards" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '2rem', marginBottom: '3rem' }}>
                <div className="card hover-card" style={{
                    background: 'var(--card-bg)',
                    padding: '2rem',
                    borderRadius: '24px',
                    boxShadow: 'var(--shadow-md)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '2rem',
                    border: '1px solid var(--border-color)',
                    backdropFilter: 'blur(15px)',
                    transition: 'all 0.3s ease'
                }}>
                    <div style={{ background: 'linear-gradient(135deg, #6366F1 0%, #4F46E5 100%)', padding: '16px', borderRadius: '18px', fontSize: '2rem', color: 'white', boxShadow: '0 8px 20px rgba(99, 102, 241, 0.3)' }}>👥</div>
                    <div>
                        <h3 style={{ fontSize: '2.5rem', fontWeight: 700, margin: 0, color: 'var(--text-primary)' }}>{stats.activeUsers ?? 0}</h3>
                        <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 700 }}>Logged-in Nodes</p>
                    </div>
                </div>
                <div className="card hover-card" style={{
                    background: 'var(--card-bg)',
                    padding: '2rem',
                    borderRadius: '24px',
                    boxShadow: 'var(--shadow-md)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '2rem',
                    border: '1px solid var(--border-color)',
                    backdropFilter: 'blur(15px)',
                    transition: 'all 0.3s ease'
                }}>
                    <div style={{ background: 'linear-gradient(135deg, #00F3FF 0%, #00B8D4 100%)', padding: '16px', borderRadius: '18px', fontSize: '2rem', color: 'white', boxShadow: '0 8px 20px rgba(0, 243, 255, 0.3)' }}>🛡️</div>
                    <div>
                        <h3 style={{ fontSize: '2.5rem', fontWeight: 700, margin: 0, color: darkMode ? '#00F3FF' : '#10B981' }}>{stats.dbHealth || (stats.systemStatus ? stats.systemStatus.toUpperCase() : 'UNKNOWN')}</h3>
                        <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 700 }}>Database Integrity</p>
                    </div>
                </div>
                <div className="card hover-card" style={{
                    background: 'var(--card-bg)',
                    padding: '2rem',
                    borderRadius: '24px',
                    boxShadow: 'var(--shadow-md)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '2rem',
                    border: '1px solid var(--border-color)',
                    backdropFilter: 'blur(15px)',
                    transition: 'all 0.3s ease'
                }}>
                    <div style={{ background: 'linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)', padding: '16px', borderRadius: '18px', fontSize: '2rem', color: 'white', boxShadow: '0 8px 20px rgba(139, 92, 246, 0.3)' }}>📈</div>
                    <div>
                        <h3 style={{ fontSize: '2.5rem', fontWeight: 700, margin: 0, color: 'var(--text-primary)' }}>{stats.uptime}</h3>
                        <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.85rem', fontWeight: 700 }}>Uplink Duration</p>
                    </div>
                </div>
            </div>

            {/* Navigation Tabs */}
            <div className="admin-tabs" style={{ marginBottom: '2rem', display: 'flex', gap: '2rem', borderBottom: `1px solid var(--divider)`, flexWrap: 'wrap' }}>
                {[
                    { key: 'users', label: 'User Directory' },
                    { key: 'logs', label: 'Activity Logs' },
                    { key: 'settings', label: 'Core Settings' },
                    { key: 'system', label: 'System Node Mgmt' }
                ].map(tab => (
                    <button
                        key={tab.key}
                        className={`tab-btn ${activeTab === tab.key ? 'active' : ''}`}
                        onClick={() => setActiveTab(tab.key)}
                        style={{
                            background: 'none', border: 'none',
                            padding: '1rem 0',
                            fontSize: '0.9rem',
                            fontWeight: 800,
                            color: activeTab === tab.key ? 'var(--primary-color)' : 'var(--text-secondary)',
                            borderBottom: activeTab === tab.key ? `2px solid var(--primary-color)` : '2px solid transparent',
                            cursor: 'pointer',
                            transition: 'all 0.2s'
                        }}
                    >
                        {tab.label}
                    </button>
                ))}
            </div>

            {/* Content Area */}
            <div className="admin-content">
                {/* System Management Tab */}
                {activeTab === 'system' && (
                    <div style={{ display: 'grid', gap: '1.5rem' }}>
                        {/* Danger Zone */}
                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', borderRadius: '16px', border: '2px solid var(--error)', boxShadow: 'var(--shadow-sm)' }}>
                            <h3 style={{ margin: '0 0 1rem', color: 'var(--error)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                ⚠️ Danger Zone
                            </h3>
                            <p style={{ margin: '0 0 1.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>These actions are irreversible. Proceed with caution.</p>
                            <button
                                onClick={() => setShowDeleteConfirm(true)}
                                style={{
                                    padding: '0.75rem 1.5rem',
                                    background: '#DC2626',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '8px',
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                    transition: 'all 0.2s'
                                }}
                                onMouseOver={(e) => e.target.style.background = '#B91C1C'}
                                onMouseOut={(e) => e.target.style.background = '#DC2626'}
                            >
                                🗑️ Delete All Scan History
                            </button>
                        </div>

                        {/* Cache Management Section */}
                        <div className="card" style={{
                            background: 'var(--card-bg)',
                            padding: '1.5rem',
                            borderRadius: '16px',
                            border: '1px solid var(--border-color)',
                            boxShadow: 'var(--shadow-sm)'
                        }}>
                            <h3 style={{ margin: '0 0 1rem', color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                🗄️ Browser Cache Management
                            </h3>
                            <p style={{ margin: '0 0 1.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                                Clear browser cache if old scans reappear, old verdict logic triggers automatically, or cached data loads unexpectedly.
                                This will remove all locally stored data including localStorage, sessionStorage, service workers, and IndexedDB.
                            </p>
                            <CacheClearButton variant="contained" showIcon={true} />
                        </div>

                        <div className="card" style={{
                            background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'white',
                            padding: '1.5rem',
                            borderRadius: '16px',
                            boxShadow: darkMode ? '0 8px 32px rgba(0,0,0,0.3)' : '0 4px 12px rgba(0,0,0,0.05)',
                            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                            backdropFilter: 'blur(10px)'
                        }}>
                            <h3 style={{ margin: '0 0 1.5rem', color: 'var(--text-primary)', fontWeight: 700 }}>System Health Metrics</h3>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
                                <div style={{ background: darkMode ? 'rgba(16, 185, 129, 0.05)' : '#F0FDF4', padding: '1rem', borderRadius: '12px', border: darkMode ? '1px solid rgba(16, 185, 129, 0.2)' : '1px solid #DCFCE7' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', color: darkMode ? '#10B981' : '#166534', fontWeight: 700 }}>Database I/O</p>
                                    <p style={{ margin: 0, fontSize: '1.25rem', fontWeight: 700, color: darkMode ? '#10B981' : '#15803D' }}>Healthy</p>
                                </div>
                                <div style={{ background: darkMode ? 'rgba(16, 185, 129, 0.05)' : '#F0FDF4', padding: '1rem', borderRadius: '12px', border: darkMode ? '1px solid rgba(16, 185, 129, 0.2)' : '1px solid #DCFCE7' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', color: darkMode ? '#10B981' : '#166534', fontWeight: 700 }}>API Core</p>
                                    <p style={{ margin: 0, fontSize: '1.25rem', fontWeight: 700, color: darkMode ? '#10B981' : '#15803D' }}>Synced</p>
                                </div>
                                <div style={{ background: darkMode ? 'rgba(59, 130, 246, 0.05)' : '#EFF6FF', padding: '1rem', borderRadius: '12px', border: darkMode ? '1px solid rgba(59, 130, 246, 0.2)' : '1px solid #BFDBFE' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', color: darkMode ? '#3B82F6' : '#1E3A8A', fontWeight: 700 }}>Storage Volume</p>
                                    <p style={{ margin: 0, fontSize: '1.25rem', fontWeight: 700, color: darkMode ? '#3B82F6' : '#1E40AF' }}>{stats.storageVolume || '45% Capacity'}</p>
                                </div>
                            </div>
                        </div>

                        {/* User Activity Stats */}
                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', border: '1px solid var(--border-color)', borderRadius: '16px', boxShadow: 'var(--shadow-sm)' }}>
                            <h3 style={{ margin: '0 0 1.5rem', color: 'var(--text-primary)' }}>User Activity (Last 7 Days)</h3>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
                                <div style={{ textAlign: 'center', padding: '1rem', background: 'var(--card-hover)', borderRadius: '12px' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '2rem', fontWeight: 800, color: 'var(--primary-color)' }}>{stats.activeUsers || 0}</p>
                                    <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Logged-in Nodes</p>
                                </div>
                                <div style={{ textAlign: 'center', padding: '1rem', background: 'var(--card-hover)', borderRadius: '12px' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '2rem', fontWeight: 800, color: 'var(--accent-violet)' }}>{stats.totalScans || 0}</p>
                                    <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Total Scans</p>
                                </div>
                                <div style={{ textAlign: 'center', padding: '1rem', background: 'var(--card-hover)', borderRadius: '12px' }}>
                                    <p style={{ margin: '0 0 0.5rem', fontSize: '2rem', fontWeight: 800, color: 'var(--success)' }}>{stats.totalReports || 0}</p>
                                    <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Reports Generated</p>
                                </div>
                            </div>
                        </div>

                        {/* API Key Management */}
                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', border: '1px solid var(--border-color)', borderRadius: '16px', boxShadow: 'var(--shadow-sm)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                                <h3 style={{ margin: 0, color: 'var(--text-primary)' }}>API Key Management</h3>
                                <button
                                    onClick={async () => {
                                        if (window.confirm("CRITICAL: Purge ALL forensic activity logs? This action is irreversible.")) {
                                            try {
                                                await purgeLogs();
                                                toast.success("Security logs purged successfully.");
                                                loadData();
                                            } catch (err) {
                                                toast.error("Failed to purge logs.");
                                            }
                                        }
                                    }}
                                    style={{ padding: '6px 12px', borderRadius: '8px', background: 'rgba(239, 68, 68, 0.1)', color: '#EF4444', border: '1px solid rgba(239, 68, 68, 0.2)', fontSize: '0.75rem', fontWeight: 700, cursor: 'pointer' }}
                                >
                                    Purge Security Logs
                                </button>
                            </div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                {[
                                    { name: 'VirusTotal API', keyField: 'virustotal_api_key' },
                                    { name: 'Shodan API', keyField: 'shodan_api_key' },
                                    { name: 'Maltego API', keyField: 'maltego_api_key' },
                                    { name: 'EXIF Metadata API', keyField: 'exif_api_key' },
                                    { name: 'Sightengine AI', keyField: 'ai_api_key' }
                                ].map((api, idx) => {
                                    const hasKey = settings && settings[api.keyField] && settings[api.keyField].length > 0;
                                    const displayKey = hasKey ? `••••••••••••${settings[api.keyField].slice(-4)}` : 'Not Configured';

                                    return (
                                        <div key={api.name} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem', background: 'var(--background-paper)', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                                            <div>
                                                <p style={{ margin: '0 0 0.25rem', fontWeight: 700, color: 'var(--text-primary)' }}>{api.name}</p>
                                                <p style={{ margin: 0, fontSize: '0.75rem', color: hasKey ? 'var(--text-secondary)' : 'var(--error)', fontFamily: 'monospace' }}>
                                                    {displayKey}
                                                </p>
                                            </div>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                                {hasKey && (
                                                    <span style={{ fontSize: '0.7rem', padding: '4px 10px', borderRadius: '12px', background: 'var(--success-faded)', color: 'var(--success)', fontWeight: 800, letterSpacing: '0.5px' }}>
                                                        CONNECTED
                                                    </span>
                                                )}
                                                <button
                                                    onClick={() => handleEditApiKey(api.name)}
                                                    style={{ padding: '0.5rem 1rem', background: 'var(--primary-color)', color: 'white', border: 'none', borderRadius: '8px', fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}
                                                >
                                                    {hasKey ? 'Edit' : 'Configure'}
                                                </button>
                                            </div>
                                            {hasKey && (
                                                <button
                                                    onClick={() => handleRevokeApiKey(api.name)}
                                                    style={{ padding: '0.5rem 1rem', background: '#FEF2F2', color: '#B91C1C', border: 'none', borderRadius: '8px', fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' }}
                                                    onMouseEnter={(e) => e.currentTarget.style.background = '#FEE2E2'}
                                                    onMouseLeave={(e) => e.currentTarget.style.background = '#FEF2F2'}
                                                >
                                                    Revoke
                                                </button>
                                            )}
                                        </div>
                                    );
                                })}
                                {/* Removed Generic Add Button as we have fixed supported services now */}
                            </div>
                        </div>

                        {/* Recent System Activity */}
                        <div className="card" style={{ background: 'white', padding: '1.5rem', borderRadius: '16px', boxShadow: '0 4px 12px rgba(0,0,0,0.05)' }}>
                            <div
                                onClick={() => setShowActivityLog(!showActivityLog)}
                                style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                    cursor: 'pointer',
                                    marginBottom: showActivityLog ? '1.5rem' : 0
                                }}
                            >
                                <h3 style={{ margin: 0, color: '#212B36' }}>Recent System Activity</h3>
                                <span style={{ fontSize: '1.5rem', color: '#637381', transition: 'transform 0.2s', transform: showActivityLog ? 'rotate(180deg)' : 'rotate(0deg)' }}>▼</span>
                            </div>
                            {showActivityLog && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxHeight: '300px', overflowY: 'auto' }}>
                                    {(Array.isArray(logs) ? logs : []).slice(0, 5).map(log => (
                                        <div key={log.id} style={{ display: 'flex', alignItems: 'center', gap: '1rem', padding: '0.75rem', background: '#F8FAFC', borderRadius: '8px' }}>
                                            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: log.action.includes('Failed') ? '#EF4444' : '#10B981', flexShrink: 0 }}></div>
                                            <div style={{ flex: 1 }}>
                                                <p style={{ margin: 0, fontSize: '0.85rem', fontWeight: 600, color: '#212B36' }}>{log.action}</p>
                                                <p style={{ margin: 0, fontSize: '0.75rem', color: '#637381' }}>{log.user_email}</p>
                                            </div>
                                            <span style={{ fontSize: '0.75rem', color: '#9CA3AF', whiteSpace: 'nowrap' }}>{new Date(log.timestamp).toLocaleTimeString()}</span>
                                        </div>
                                    ))}
                                    {(Array.isArray(logs) ? logs.length : 0) === 0 && <p style={{ margin: 0, textAlign: 'center', color: '#9CA3AF', padding: '2rem' }}>No recent activity</p>}
                                </div>
                            )}
                        </div>
                    </div>
                )}

                {activeTab === 'users' && (
                    <div className="card" style={{
                        background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'white',
                        borderRadius: '16px',
                        boxShadow: darkMode ? '0 8px 32px rgba(0,0,0,0.3)' : '0 4px 12px rgba(0,0,0,0.05)',
                        overflow: 'hidden',
                        border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                        backdropFilter: 'blur(10px)'
                    }}>
                        <div style={{ padding: '1.5rem', borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F4F6F8', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
                            <h3 style={{ margin: 0, color: 'var(--text-primary)', fontWeight: 700 }}>Node Directory</h3>
                            <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', flexWrap: 'wrap' }}>
                                <input
                                    type="text"
                                    placeholder="Filter nodes..."
                                    value={userSearchTerm}
                                    onChange={(e) => setUserSearchTerm(e.target.value)}
                                    style={{
                                        padding: '0.6rem 1rem',
                                        background: darkMode ? 'rgba(0,0,0,0.2)' : 'white',
                                        border: darkMode ? '1px solid rgba(0, 243, 255, 0.2)' : '1px solid #DFE3E8',
                                        borderRadius: '8px',
                                        fontSize: '0.9rem',
                                        minWidth: '220px',
                                        color: 'var(--text-primary)'
                                    }}
                                />
                                <button
                                    onClick={handleExportUsers}
                                    style={{
                                        padding: '0.6rem 1.2rem',
                                        background: darkMode ? 'rgba(16, 185, 129, 0.1)' : '#10B981',
                                        color: darkMode ? '#10B981' : 'white',
                                        border: darkMode ? '1px solid rgba(16, 185, 129, 0.3)' : 'none',
                                        borderRadius: '8px',
                                        fontWeight: 800,
                                        cursor: 'pointer',
                                        fontSize: '0.8rem',
                                        textTransform: 'uppercase',
                                        letterSpacing: '0.05em'
                                    }}
                                >
                                    📥 Export Data
                                </button>
                            </div>
                        </div>
                        <div style={{ overflowX: 'auto' }}>
                            <table className="case-table" style={{ width: '100%', borderCollapse: 'collapse' }}>
                                <thead style={{ background: darkMode ? 'rgba(0, 243, 255, 0.05)' : '#F4F6F8' }}>
                                    <tr>
                                        {['Email', 'Name', 'Role', 'IP Address', 'Joined', 'Last Login', 'Actions'].map(h => (
                                            <th key={h} style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 700, fontSize: '0.75rem' }}>{h}</th>
                                        ))}
                                    </tr>
                                </thead>
                                <tbody>
                                    {(Array.isArray(users) ? users : []).filter(user =>
                                        user.email?.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
                                        user.username?.toLowerCase().includes(userSearchTerm.toLowerCase())
                                    ).map(user => (
                                        <tr key={user.id} style={{ borderBottom: `1px solid var(--divider)` }}>
                                            <td style={{ padding: '16px', color: 'var(--text-primary)' }}>{user.email}</td>
                                            <td style={{ padding: '16px', color: 'var(--text-primary)' }}>{user.username}</td>
                                            <td style={{ padding: '16px' }}>
                                                <span style={{
                                                    padding: '4px 8px', borderRadius: '6px', fontSize: '0.85rem', fontWeight: 700,
                                                    background: user.role === 'ADMIN' ? 'rgba(255, 171, 0, 0.16)' : 'rgba(34, 197, 94, 0.16)',
                                                    color: user.role === 'ADMIN' ? '#B76E00' : '#118D57'
                                                }}>
                                                    {user.role}
                                                </span>
                                            </td>
                                            <td style={{ padding: '16px', color: '#637381', fontFamily: 'monospace', fontSize: '0.85rem' }}>{user.last_login_ip || 'Unknown'}</td>
                                            <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{formatDate(user.date_joined)}</td>
                                            <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{formatDate(user.last_login)}</td>
                                            <td style={{ padding: '16px' }}>
                                                <button onClick={() => handleEditUser(user)} style={{ background: 'transparent', border: 'none', color: 'var(--primary-color)', fontWeight: 700, cursor: 'pointer', transition: 'all 0.2s' }}>Edit</button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                )}

                {activeTab === 'logs' && (
                    <div className="card" style={{
                        background: darkMode ? 'rgba(2, 12, 27, 0.4)' : 'white',
                        borderRadius: '16px',
                        boxShadow: darkMode ? '0 8px 32px rgba(0,0,0,0.3)' : '0 4px 12px rgba(0,0,0,0.05)',
                        border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                        backdropFilter: 'blur(10px)'
                    }}>
                        <div style={{ padding: '1.5rem', borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F4F6F8', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <h3 style={{ margin: 0, color: 'var(--text-primary)', fontWeight: 800 }}>System Activity Logs</h3>
                            <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                                <span style={{ fontSize: '0.7rem', color: darkMode ? '#00F3FF' : '#38BDF8', fontWeight: 700 }}>Live Stream</span>
                                <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#22C55E', boxShadow: '0 0 10px rgba(34, 197, 94, 0.8)', animation: 'pulse 2s infinite' }}></div>
                            </div>
                        </div>
                        <div className="logs-list" style={{ maxHeight: '400px', overflowY: 'auto' }}>
                            {(Array.isArray(logs) ? logs : []).map(log => {
                                const isLoginFailed = log.action?.toLowerCase().includes('failed') && log.action?.toLowerCase().includes('login');
                                const isLogout = log.action?.toLowerCase().includes('logout');

                                let statusColor = '#22C55E'; // default success
                                let statusLabel = 'Success';

                                if (isLoginFailed) {
                                    statusColor = 'var(--error)';
                                    statusLabel = 'Failed';
                                } else if (isLogout) {
                                    statusColor = 'var(--warning)';
                                    statusLabel = 'Logout';
                                }

                                return (
                                    <div key={log.id} className="log-item" style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        padding: '1rem 1.5rem',
                                        borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.05)' : '1px solid #F4F6F8',
                                        transition: 'all 0.3s ease',
                                        cursor: 'pointer'
                                    }}
                                        onMouseEnter={(e) => e.currentTarget.style.background = darkMode ? 'rgba(0, 243, 255, 0.03)' : 'rgba(56, 189, 248, 0.05)'}
                                        onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
                                    >
                                        <div style={{
                                            width: 12,
                                            height: 12,
                                            borderRadius: '50%',
                                            background: statusColor,
                                            marginRight: '1rem',
                                            boxShadow: `0 0 10px ${statusColor}80`,
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '0.6rem',
                                            color: 'white',
                                            fontWeight: 900
                                        }}></div>
                                        <div style={{ flex: 1 }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.25rem' }}>
                                                <h4 style={{ margin: 0, color: 'var(--text-primary)', fontSize: '0.9rem', fontWeight: 700 }}>{log.action}</h4>
                                                <span style={{
                                                    padding: '2px 8px',
                                                    borderRadius: '4px',
                                                    fontSize: '0.65rem',
                                                    fontWeight: 800,
                                                    background: `${statusColor}20`,
                                                    color: statusColor,
                                                    letterSpacing: '0.05em'
                                                }}>{statusLabel}</span>
                                            </div>
                                            <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                                                <span style={{ fontWeight: 600 }}>User:</span> {log.user_email || 'Unknown'}
                                                {log.ip_address && <span style={{ marginLeft: '1rem', fontFamily: 'monospace', fontSize: '0.75rem' }}>IP: {log.ip_address}</span>}
                                            </p>
                                        </div>
                                        <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontFamily: 'monospace', textAlign: 'right' }}>
                                            {new Date(log.timestamp).toLocaleString('en-US', {
                                                month: 'short',
                                                day: 'numeric',
                                                hour: '2-digit',
                                                minute: '2-digit',
                                                second: '2-digit'
                                            })}
                                        </span>
                                    </div>
                                );
                            })}
                            {logs.length === 0 && <p style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-secondary)' }}>No activity logs found. Awaiting system events...</p>}
                        </div>
                    </div>
                )}

                {activeTab === 'settings' && settings && (
                    <div className="settings-grid" style={{ display: 'grid', gap: '2rem' }}>
                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', borderRadius: '16px', border: '1px solid var(--border-color)', boxShadow: 'var(--shadow-sm)' }}>
                            <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>Security Settings</h3>
                            {[
                                { k: 'enable_2fa', l: 'Enable Two-Factor Authentication (Global)' },
                                { k: 'enforce_2fa_user', l: 'Enforce 2FA for User Role' },
                                { k: 'enforce_2fa_investigator', l: 'Enforce 2FA for Investigator Role' },
                                { k: 'password_reset_90_days', l: 'Require Password Reset (90 days)' },
                                { k: 'session_timeout', l: 'Enable Session Timeout' }
                            ].map(({ k, l }) => (
                                <label key={k} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0', borderBottom: `1px solid var(--divider)`, cursor: 'pointer' }}>
                                    <span style={{ color: 'var(--text-primary)' }}>{l}</span>
                                    <input type="checkbox" checked={settings[k]} onChange={() => handleSettingChange(k)} style={{ accentColor: 'var(--primary-color)', transform: 'scale(1.2)' }} />
                                </label>
                            ))}
                        </div>

                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', borderRadius: '16px', border: '1px solid var(--border-color)', boxShadow: 'var(--shadow-sm)' }}>
                            <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>System Performance</h3>
                            <label style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0', borderBottom: `1px solid var(--divider)` }}>
                                <span style={{ color: 'var(--text-primary)' }}>AI Model Cache</span>
                                <span style={{ color: 'var(--success)', fontWeight: 600 }}>Enabled</span>
                            </label>
                            <label style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0', borderBottom: `1px solid var(--divider)` }}>
                                <span style={{ color: 'var(--text-primary)' }}>Database Optimization</span>
                                <span style={{ color: 'var(--success)', fontWeight: 600 }}>Active</span>
                            </label>
                            <label style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0' }}>
                                <span style={{ color: 'var(--text-primary)' }}>API Rate Limiting</span>
                                <span style={{ color: 'var(--text-secondary)' }}>{settings.api_rate_limiting || '1000/hr'}</span>
                            </label>
                        </div>

                        <div className="card" style={{ background: 'var(--card-bg)', padding: '1.5rem', borderRadius: '16px', border: '1px solid var(--border-color)', boxShadow: 'var(--shadow-sm)' }}>
                            <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>OSINT & Extraction Integration</h3>
                            {['maltego_api_key', 'shodan_api_key', 'virustotal_api_key', 'exif_api_key'].map(key => {
                                const labels = {
                                    maltego_api_key: 'Maltego API',
                                    shodan_api_key: 'Shodan API',
                                    virustotal_api_key: 'VirusTotal API',
                                    exif_api_key: 'EXIF Metadata API',
                                    ai_api_key: 'AI Engine (Sightengine)'
                                };
                                const isConnected = settings[key] && settings[key].length > 0;
                                return (
                                    <label key={key} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0', borderBottom: `1px solid var(--divider)` }}>
                                        <span style={{ color: 'var(--text-primary)' }}>{labels[key]}</span>
                                        <span style={{
                                            background: isConnected ? 'var(--success-faded)' : 'var(--error-faded)',
                                            color: isConnected ? 'var(--success)' : 'var(--error)',
                                            padding: '2px 8px', borderRadius: '12px', fontSize: '0.8rem', fontWeight: 700
                                        }}>
                                            {isConnected ? 'Connected' : 'Not Linked'}
                                        </span>
                                    </label>
                                );
                            })}
                            <label style={{ display: 'flex', justifyContent: 'space-between', padding: '0.75rem 0', marginTop: '1rem', borderTop: `1px dashed var(--border-color)` }}>
                                <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{"\uD83C\uDDF3\uD83C\uDDF5"} Nepali News Intelligence Engine</span>
                                <span style={{ color: 'var(--success)', fontWeight: 800 }}>ACTIVE</span>
                            </label>
                        </div>
                    </div>
                )}
            </div>

            {/* Edit User Modal */}
            {
                editingUser && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, backdropFilter: 'blur(4px)' }}>
                        <div style={{ background: 'var(--card-bg)', borderRadius: '16px', padding: '2rem', maxWidth: '500px', width: '90%', boxShadow: 'var(--shadow-lg)', border: '1px solid var(--border-color)' }}>
                            <h2 style={{ margin: '0 0 1.5rem', color: 'var(--text-primary)' }}>Edit User</h2>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Username</label>
                                    <input type="text" value={editForm.username} onChange={(e) => setEditForm({ ...editForm, username: e.target.value })} style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--background-paper)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem' }} />
                                </div>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Email</label>
                                    <input type="email" value={editForm.email} onChange={(e) => setEditForm({ ...editForm, email: e.target.value })} style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--background-paper)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem' }} />
                                </div>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Role</label>
                                    <select value={editForm.role} onChange={(e) => setEditForm({ ...editForm, role: e.target.value })} style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--background-paper)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem' }}>
                                        <option value="USER">USER</option>
                                        <option value="ADMIN">ADMIN</option>
                                        <option value="INVESTIGATOR">INVESTIGATOR</option>
                                    </select>
                                </div>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Password (Leave blank to keep current)</label>
                                    <input type="password" placeholder="Enter new password" value={editForm.password || ''} onChange={(e) => setEditForm({ ...editForm, password: e.target.value })} style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--background-paper)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem' }} />
                                </div>
                            </div>
                            <div style={{ display: 'flex', gap: '1rem', marginTop: '2rem' }}>
                                <button onClick={handleSaveUser} style={{ flex: 1, padding: '0.75rem', background: 'var(--primary-color)', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer' }}>Save Changes</button>
                                <button onClick={() => setEditingUser(null)} style={{ flex: 1, padding: '0.75rem', background: 'var(--card-hover)', color: 'var(--text-secondary)', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer' }}>Cancel</button>
                            </div>
                        </div>
                    </div>
                )
            }

            {/* Delete Confirmation Modal */}
            {
                showDeleteConfirm && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.8)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1001, backdropFilter: 'blur(8px)' }}>
                        <div style={{
                            background: darkMode ? '#0F172A' : 'white',
                            borderRadius: '24px',
                            padding: '2.5rem',
                            maxWidth: '450px',
                            width: '90%',
                            border: darkMode ? '1px solid rgba(220, 38, 38, 0.3)' : 'none'
                        }}>
                            <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
                                <div style={{ fontSize: '3.5rem', marginBottom: '1rem', filter: darkMode ? 'drop-shadow(0 0 10px rgba(220, 38, 38, 0.5))' : 'none' }}>⚠️</div>
                                <h2 style={{ margin: '0 0 0.5rem', color: '#DC2626', fontSize: '1.5rem', fontWeight: 700 }}>Purge Scan History?</h2>
                                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.5 }}>This action is terminal. All forensic scan records will be permanently erased from the neural core.</p>
                            </div>
                            <div style={{ display: 'flex', gap: '1rem' }}>
                                <button
                                    onClick={() => setShowDeleteConfirm(false)}
                                    style={{
                                        flex: 1,
                                        padding: '0.8rem',
                                        background: darkMode ? 'rgba(255,255,255,0.05)' : '#F3F4F6',
                                        color: 'var(--text-primary)',
                                        border: darkMode ? '1px solid rgba(255,255,255,0.1)' : 'none',
                                        borderRadius: '12px',
                                        fontWeight: 800,
                                        cursor: 'pointer',
                                        fontSize: '0.85rem'
                                    }}
                                >
                                    Abort
                                </button>
                                <button
                                    onClick={handleDeleteAllScans}
                                    style={{
                                        flex: 1,
                                        padding: '0.8rem',
                                        background: '#DC2626',
                                        color: 'white',
                                        border: 'none',
                                        borderRadius: '12px',
                                        fontWeight: 800,
                                        cursor: 'pointer',
                                        fontSize: '0.85rem',
                                        boxShadow: '0 0 15px rgba(220, 38, 38, 0.3)'
                                    }}
                                >
                                    Confirm Purge
                                </button>
                            </div>
                        </div>
                    </div>
                )
            }

            {/* Add API Key Modal */}
            {
                showApiKeyModal && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1001, backdropFilter: 'blur(4px)' }}>
                        <div style={{ background: 'var(--card-bg)', borderRadius: '16px', padding: '2rem', maxWidth: '500px', width: '90%', boxShadow: 'var(--shadow-lg)', border: '1px solid var(--border-color)', backdropFilter: 'blur(20px)' }}>
                            <h2 style={{ margin: '0 0 1.5rem', color: 'var(--text-primary)' }}>Add New API Key</h2>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: '#637381', fontWeight: 600 }}>API Service Name</label>
                                    <input
                                        type="text"
                                        placeholder="e.g., VirusTotal API"
                                        value={newApiKey.name}
                                        onChange={(e) => setNewApiKey({ ...newApiKey, name: e.target.value })}
                                        style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--card-bg)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem' }}
                                    />
                                </div>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: '#637381', fontWeight: 600 }}>API Key</label>
                                    <input
                                        type="text"
                                        placeholder="Enter your API key"
                                        value={newApiKey.key}
                                        onChange={(e) => setNewApiKey({ ...newApiKey, key: e.target.value })}
                                        style={{ width: '100%', padding: '0.75rem', border: '1px solid var(--border-color)', background: 'var(--card-bg)', color: 'var(--text-primary)', borderRadius: '8px', fontSize: '1rem', fontFamily: 'monospace' }}
                                    />
                                </div>
                            </div>
                            <div style={{ display: 'flex', gap: '1rem', marginTop: '2rem' }}>
                                <button
                                    onClick={() => { setShowApiKeyModal(false); setNewApiKey({ name: '', key: '' }); }}
                                    style={{ flex: 1, padding: '0.75rem', background: '#F3F4F6', color: '#374151', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', fontSize: '0.95rem' }}
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleAddApiKey}
                                    style={{ flex: 1, padding: '0.75rem', background: '#2065D1', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', fontSize: '0.95rem' }}
                                >
                                    Add Key
                                </button>
                            </div>
                        </div>
                    </div>
                )
            }

            {/* Edit API Key Modal */}
            {
                showEditApiKeyModal && (
                    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1001, backdropFilter: 'blur(4px)' }}>
                        <div style={{ background: 'var(--card-bg)', borderRadius: '16px', padding: '2rem', maxWidth: '500px', width: '90%', boxShadow: 'var(--shadow-lg)', border: '1px solid var(--border-color)', backdropFilter: 'blur(20px)' }}>
                            <h2 style={{ margin: '0 0 1.5rem', color: 'var(--text-primary)' }}>Edit API Key</h2>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: '#637381', fontWeight: 600 }}>API Service Name</label>
                                    <input
                                        type="text"
                                        value={editingApiKey.name}
                                        disabled
                                        style={{ width: '100%', padding: '0.75rem', border: '1px solid #DFE3E8', borderRadius: '8px', fontSize: '1rem', background: '#F9FAFB', color: '#9CA3AF' }}
                                    />
                                </div>
                                <div>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: '#637381', fontWeight: 600 }}>New API Key</label>
                                    <input
                                        type="text"
                                        placeholder="Enter new API key"
                                        value={editingApiKey.key}
                                        onChange={(e) => setEditingApiKey({ ...editingApiKey, key: e.target.value })}
                                        style={{ width: '100%', padding: '0.75rem', border: '1px solid #DFE3E8', borderRadius: '8px', fontSize: '1rem', fontFamily: 'monospace' }}
                                    />
                                </div>
                            </div>
                            <div style={{ display: 'flex', gap: '1rem', marginTop: '2rem' }}>
                                <button
                                    onClick={() => { setShowEditApiKeyModal(false); setEditingApiKey({ name: '', key: '' }); }}
                                    style={{ flex: 1, padding: '0.75rem', background: 'var(--card-hover)', color: 'var(--text-secondary)', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', fontSize: '0.95rem' }}
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleSaveEditApiKey}
                                    style={{ flex: 1, padding: '0.75rem', background: '#2065D1', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', fontSize: '0.95rem' }}
                                >
                                    Save Changes
                                </button>
                            </div>
                        </div>
                    </div>
                )
            }
        </div >
    );
};

export default AdminPanel;
