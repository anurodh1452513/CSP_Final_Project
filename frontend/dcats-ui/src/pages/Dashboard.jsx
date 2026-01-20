import React, { useEffect, useState, useContext, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { ThemeContext } from '../context/ThemeContext';
import { getDashboard } from '../services/api';
import { AuthContext } from '../context/AuthContext';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import {
  AreaChart, Area, XAxis, YAxis, Tooltip as RechartsTooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell, Legend
} from 'recharts';
import { Shield, BugReport, GppGood, Warning, Public, AccessTime, Memory, Description, LocationOn, Psychology } from '@mui/icons-material';
import '../styles/pages/dashboard.css'; // We'll update this or use inline for speed
import { motion } from 'framer-motion';
import L from 'leaflet';

// Fix Leaflet Marker
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';
let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41]
});
L.Marker.prototype.options.icon = DefaultIcon;

const Dashboard = () => {
  const navigate = useNavigate();
  const { user } = useContext(AuthContext);
  const { darkMode } = useContext(ThemeContext);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [data, setData] = useState({
    metrics: { totalScans: '...', aiDetected: '...', verifiedAuthentic: '...', activeCases: '...', totalCases: '...' },
    scanTrends: { labels: [], authentic: [], suspicious: [] },
    platformAnalysis: { labels: [], data: [] },
    detectionTypes: { labels: [], data: [] },
    contentTypes: { labels: [], data: [] },
    geoData: [],
    recentScans: [],
    threatDistribution: { high: 0, medium: 0, low: 0 },
    intelFeed: [],
    manipulationVectors: [],
    propagationTimeline: [],
    systemStatus: { health: 'LOADING', uptime: '...', memory: '...' }
  });
  const [threatLevel, setThreatLevel] = useState('LOW');
  const [currentTime, setCurrentTime] = useState(new Date());
  const [lastUpdate, setLastUpdate] = useState(new Date());
  const [showMapInterface, setShowMapInterface] = useState(false);
  const [showHeavyCharts, setShowHeavyCharts] = useState(false);
  const intelStreamRef = useRef(null);

  const fetchData = useCallback(async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);

      const res = await getDashboard();
      setData(res.data);
      setLastUpdate(new Date());

      // Calculate Threat Level based on recent data
      const malicious = res.data.threatDistribution?.high || 0;
      const total = res.data.metrics.totalScans || 1;
      const ratio = malicious / total;
      if (ratio > 0.1) setThreatLevel('CRITICAL');
      else if (ratio > 0.05) setThreatLevel('HIGH');
      else if (ratio > 0.02) setThreatLevel('ELEVATED');
      else setThreatLevel('LOW');

    } catch (err) {
      // Background silent fail for dashboard analytics
      // Set minimal default data to prevent crash on initial load failure
      if (!isRefresh) {
        setData({
          metrics: {
            totalScans: 0,
            aiDetected: 0,
            verifiedAuthentic: 0,
            activeCases: 0,
            totalCases: 0
          },
          scanTrends: { labels: [], authentic: [], suspicious: [] },
          platformAnalysis: { labels: [], data: [] },
          detectionTypes: { labels: [], data: [] },
          contentTypes: { labels: [], data: [] },
          geoData: [],
          riskPlatformData: { labels: [], fake: [], authentic: [] },
          recentScans: [],
          threatDistribution: { high: 0, medium: 0, low: 0 },
          intelFeed: [],
          threatOrigins: [],
          networkTelemetry: { latency: '0ms', packetLoss: '0%', encryption: 'NONE', firewall: 'INACTIVE' },
          neuralMatrix: [],
          manipulationVectors: [],
          propagationTimeline: [],
          systemStatus: { health: 'UNKNOWN', uptime: '0h', memory: '0GB' }
        });
      }
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []); // Removed 'data' dependency to prevent infinite loop

  useEffect(() => {
    fetchData();

    // Stagger heavy charts mounting for smoother navigation transition
    const staggerTimer = setTimeout(() => setShowHeavyCharts(true), 300);

    // Auto-refresh every 30 seconds - only if tab is visible
    const refreshInterval = setInterval(() => {
      if (document.visibilityState === 'visible') {
        fetchData(true);
      }
    }, 30000);

    // Update clock every second - but ONLY if visible
    const timer = setInterval(() => {
      if (document.visibilityState === 'visible') {
        setCurrentTime(new Date());
      }
    }, 1000);

    return () => {
      clearInterval(refreshInterval);
      clearInterval(timer);
      clearTimeout(staggerTimer);
    };
  }, [fetchData]);

  // Auto-scroll to bottom of intelligence feed
  useEffect(() => {
    if (intelStreamRef.current) {
      intelStreamRef.current.scrollTop = intelStreamRef.current.scrollHeight;
    }
  }, [data?.intelFeed]);

  const cardStyle = {
    background: 'var(--card-bg)',
    backdropFilter: 'var(--glass-blur)',
    border: `1px solid var(--border-color)`,
    borderRadius: '24px',
    padding: '2rem',
    boxShadow: 'var(--shadow-lg)',
    transition: 'var(--transition-medium)',
    position: 'relative',
    overflow: 'hidden'
  };

  const isInitialLoad = loading && (!data || data.metrics.totalScans === '...');

  const StatValue = ({ value, color }) => {
    if (isInitialLoad) return <div className="skeleton" style={{ width: '100px', height: '3rem', marginTop: '5px' }}></div>;
    return <h2 style={{ margin: '5px 0 0', fontSize: '2.5rem', fontWeight: 700, color }}>{value}</h2>;
  };

  return (
    <div className="dashboard-container" style={{
      padding: '2rem',
      minHeight: '100vh',
      background: 'var(--bg-body)',
      color: 'var(--text-primary)',
      fontFamily: "'Inter', sans-serif"
    }}>

      <style>
        {`
           @keyframes pulse {
               0% { transform: scale(1); opacity: 1; box-shadow: 0 0 10px rgba(16, 185, 129, 0.8); }
               50% { transform: scale(1.2); opacity: 0.8; box-shadow: 0 0 15px rgba(16, 185, 129, 0.4); }
               100% { transform: scale(1); opacity: 1; box-shadow: 0 0 10px rgba(16, 185, 129, 0.8); }
           }
           @keyframes skeleton-loading {
               0% { background-position: 100% 50%; }
               100% { background-position: 0 50%; }
           }
           .skeleton {
               background: linear-gradient(90deg, rgba(255,255,255,0.05) 25%, rgba(255,255,255,0.1) 50%, rgba(255,255,255,0.05) 75%);
               background-size: 200% 100%;
               animation: skeleton-loading 1.5s infinite;
               border-radius: 4px;
               display: inline-block;
           }
        `}
      </style>

      {/* SECURITY ALERT BANNER */}
      {user && !user.two_factor_enabled && user.role === 'ADMIN' && (
        <motion.div
          initial={{ height: 0, opacity: 0 }}
          animate={{ height: 'auto', opacity: 1 }}
          style={{
            background: 'var(--warning-bg)',
            borderLeft: '4px solid var(--warning)',
            borderRadius: '12px',
            padding: '1rem 1.5rem',
            marginBottom: '2rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <Warning sx={{ color: 'var(--warning)' }} />
            <div>
              <p style={{ margin: 0, fontWeight: 700, fontSize: '0.95rem', color: 'var(--text-primary)' }}>
                Account Security Risk
              </p>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.8, color: 'var(--text-secondary)' }}>
                Two-Factor Authentication is currently disabled. Please enable it to protect your forensic data.
              </p>
            </div>
          </div>
          <button
            onClick={() => navigate('/security')}
            style={{
              padding: '8px 16px',
              background: 'var(--warning)',
              color: 'var(--background-default)',
              border: 'none',
              borderRadius: '8px',
              fontWeight: 700,
              fontSize: '0.85rem',
              cursor: 'pointer',
              whiteSpace: 'nowrap'
            }}
          >
            Setup 2FA Now
          </button>
        </motion.div>
      )}

      {/* HEADER BAR */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', borderBottom: `1px solid var(--divider)`, paddingBottom: '1rem' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '1.8rem', fontWeight: 700, color: 'var(--primary-color)' }}>
            <Shield sx={{ verticalAlign: 'middle', mr: 1, color: 'var(--primary-color)' }} />
            Dashboard
          </h1>
          <p style={{ margin: '5px 0 0', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            Content Authentication & Threat Surveillance
          </p>
        </div>
        <div style={{ textAlign: 'right', display: 'flex', gap: '2rem', alignItems: 'center' }}>
          {/* Live Indicator */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 12px', background: 'var(--card-hover)', borderRadius: '8px', border: `1px solid var(--border-color)` }}>
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--success)', boxShadow: '0 0 10px var(--success)', animation: 'pulse 2s infinite' }}></div>
            <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--success)', letterSpacing: '0.5px' }}>Live</span>
            {refreshing && <span style={{ fontSize: '0.65rem', color: 'var(--success)', marginLeft: '4px' }}>Updating</span>}
          </div>

          {/* Manual Refresh Button */}
          <button
            onClick={() => fetchData(true)}
            disabled={refreshing}
            style={{
              padding: '6px 12px',
              background: 'var(--background-paper)',
              border: `1px solid var(--border-color)`,
              borderRadius: '6px',
              color: 'var(--primary-color)',
              fontSize: '0.75rem',
              fontWeight: 700,
              cursor: refreshing ? 'not-allowed' : 'pointer',
              opacity: refreshing ? 0.5 : 1,
              transition: 'all 0.2s',
              boxShadow: 'var(--shadow-sm)'
            }}
          >
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </button>

          {/* Last Update Time */}
          <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>
            Updated: {lastUpdate.toLocaleTimeString()}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <AccessTime sx={{ color: 'var(--accent-blue)', mr: 1 }} />
            <div style={{ fontFamily: 'monospace', fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              {currentTime.toLocaleTimeString([], { hour12: false })} <span style={{ fontSize: '0.7rem' }}>UTC</span>
            </div>
          </div>
          <div style={{
            padding: '8px 16px',
            background: threatLevel === 'CRITICAL' ? 'var(--error)' : (threatLevel === 'HIGH' ? 'var(--warning)' : 'var(--success)'),
            color: 'white',
            borderRadius: '8px',
            fontWeight: 800,
            fontSize: '0.75rem',
            textTransform: 'uppercase',
            letterSpacing: '1px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
          }}>
            SYSTEM THREAT: {threatLevel}
          </div>
        </div>
      </header>

      {/* MAIN GRID */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(12, 1fr)',
        gridTemplateRows: 'minmax(150px, auto) minmax(300px, auto) minmax(300px, auto)',
        gap: '1.5rem'
      }}>

        {/* 1. STATS ROW (Top) */}
        <div style={{ gridColumn: 'span 3', ...cardStyle }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7 }}>Total Scans</p>
              <StatValue value={data?.metrics?.totalScans} color="var(--primary-color)" />
            </div>
            <Shield sx={{ fontSize: 50, opacity: 0.2, color: 'var(--primary-color)' }} />
          </div>
          <div style={{ marginTop: '1rem', height: '4px', background: 'var(--divider)', borderRadius: '2px' }}>
            <div style={{ width: '100%', height: '100%', background: 'var(--primary-color)' }}></div>
          </div>
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7 }}>AI Detected</p>
              <StatValue value={data?.metrics?.aiDetected} color="var(--error)" />
            </div>
            <BugReport sx={{ fontSize: 50, opacity: 0.2, color: 'var(--error)' }} />
          </div>
          <p style={{ fontSize: '0.75rem', marginTop: '1rem', color: 'var(--error)', fontWeight: 600 }}>
            {isInitialLoad ? <span className="skeleton" style={{ width: '120px', height: '1rem' }}></span> : `${((data.metrics?.aiDetected || 0) / (data.metrics?.totalScans || 1) * 100).toFixed(1)}% Forensic Divergence`}
          </p>
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7 }}>Forensic Archive</p>
              <StatValue value={data?.metrics?.verifiedAuthentic} color="var(--success)" />
            </div>
            <GppGood sx={{ fontSize: 50, opacity: 0.2, color: 'var(--success)' }} />
          </div>
        </div>

        {data?.metrics?.activeCases > 0 && (
          <div style={{ gridColumn: 'span 3', ...cardStyle }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7 }}>Active Cases</p>
                <StatValue value={data?.metrics?.activeCases} color="var(--warning)" />
              </div>
              <Warning sx={{ fontSize: 50, opacity: 0.2, color: 'var(--warning)' }} />
            </div>
          </div>
        )}

        {/* 2. MIDDLE ROW (Intelligence Feed & Network Analytics) */}
        <div
          ref={intelStreamRef}
          className="custom-scrollbar"
          style={{
            gridColumn: 'span 5',
            ...cardStyle,
            display: 'flex',
            flexDirection: 'column',
            height: '520px',
            overflowY: 'scroll',
            overscrollBehavior: 'contain',
            scrollBehavior: 'smooth',
            paddingRight: '4px'
          }}>
          <h3 style={{ margin: '0 0 1rem', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1.5px', color: 'var(--primary-color)', fontWeight: 800 }}>
            <Public sx={{ mr: 1, verticalAlign: 'text-bottom', fontSize: '1.1rem' }} /> Live Intelligence Stream
          </h3>
          <div
            style={{
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
              gap: '0.8rem',
            }}
          >
            {/* STABILITY: Cap feed to latest 10 to prevent DOM bloat */}
            {(data.intelFeed || []).slice(0, 10).length > 0 ? (data.intelFeed || []).slice(0, 10).map(item => {
              const timeAgo = (dateStr) => {
                const seconds = Math.floor((new Date() - new Date(dateStr)) / 1000);
                if (seconds < 60) return 'Just now';
                const minutes = Math.floor(seconds / 60);
                if (minutes < 60) return `${minutes}m ago`;
                const hours = Math.floor(minutes / 60);
                if (hours < 24) return `${hours}h ago`;
                return new Date(dateStr).toLocaleDateString();
              };
              return (
                <div key={item.id} style={{
                  padding: '12px 16px',
                  background: 'var(--card-hover)',
                  borderRadius: '12px',
                  borderLeft: `4px solid ${item.severity === 'CRITICAL' ? 'var(--error)' : (item.severity === 'HIGH' ? 'var(--warning)' : 'var(--primary-color)')}`,
                  border: '1px solid var(--border-color)',
                  position: 'relative',
                  overflow: 'hidden',
                  transition: 'transform 0.2s',
                  cursor: 'default'
                }}
                  className="intel-card"
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{
                        width: '8px', height: '8px',
                        background: item.severity === 'CRITICAL' ? 'var(--error)' : (item.severity === 'HIGH' ? 'var(--warning)' : 'var(--success)'),
                        borderRadius: '50%',
                        boxShadow: `0 0 8px ${item.severity === 'CRITICAL' ? 'var(--error)' : 'var(--success)'}`
                      }} />
                      <span style={{ fontSize: '0.65rem', fontWeight: 900, color: item.severity === 'CRITICAL' ? 'var(--error)' : 'var(--primary-color)', letterSpacing: '1px', textTransform: 'uppercase' }}>
                        {item.type}
                      </span>
                    </div>
                    <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: 600 }}>{timeAgo(item.timestamp)}</span>
                  </div>
                  <p style={{ margin: 0, fontSize: '0.85rem', fontWeight: 600, lineHeight: 1.5, color: 'var(--text-primary)' }}>{item.msg}</p>
                </div>
              );
            }) : (
              <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: 0.5 }}>
                <p style={{ fontSize: '0.8rem' }}>Waiting for global intel packets...</p>
              </div>
            )}
          </div>
        </div>

        <div style={{ gridColumn: 'span 4', ...cardStyle, borderTop: '2px solid var(--primary-color)', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem' }}>Detection Trends</h3>
          {showHeavyCharts ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={(data?.scanTrends?.labels || []).map((l, i) => ({
                name: l || `Point ${i}`,
                authentic: (data?.scanTrends?.authentic && data.scanTrends.authentic[i]) || 0,
                suspicious: (data?.scanTrends?.suspicious && data.scanTrends.suspicious[i]) || 0
              }))}>
                <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 10 }} axisLine={false} tickLine={false} />
                <YAxis hide />
                <RechartsTooltip
                  contentStyle={{
                    background: 'var(--background-paper)',
                    border: `1px solid var(--border-color)`,
                    borderRadius: '12px',
                    color: 'var(--text-primary)',
                    backdropFilter: 'var(--glass-blur)',
                    boxShadow: 'var(--shadow-lg)'
                  }}
                  itemStyle={{ color: 'var(--text-primary)', fontSize: '11px', fontWeight: 700 }}
                />
                <Legend verticalAlign="top" height={36} iconType="circle" wrapperStyle={{ fontSize: '10px', fontWeight: 700, textTransform: 'uppercase' }} />
                <Bar name="Forensic Archive" dataKey="authentic" fill="var(--success)" radius={[4, 4, 0, 0]} />
                <Bar name="Suspicious Content" dataKey="suspicious" fill="var(--error)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="skeleton" style={{ width: '100%', height: '250px' }}></div>
          )}
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle, borderRight: `2px solid var(--success)` }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--text-primary)' }}>
            <Memory sx={{ mr: 1, verticalAlign: 'text-bottom' }} /> System Status
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>System Uptime</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 900, color: 'var(--success)' }}>{data.systemStatus?.uptime || '99.9%'}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Memory (Used/Total)</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 900, color: 'var(--primary-color)' }}>{data.systemStatus?.memory || 'OPTIMAL'}</span>
            </div>
            <div style={{ marginTop: '0.5rem', padding: '10px', background: data.systemStatus?.health === 'OPTIMAL' ? 'var(--success-bg)' : 'var(--error-bg)', borderRadius: '8px', border: `1px solid ${data.systemStatus?.health === 'OPTIMAL' ? 'var(--success)' : 'var(--error)'}` }}>
              <p style={{ margin: 0, fontSize: '0.7rem', fontWeight: 800, color: data.systemStatus?.health === 'OPTIMAL' ? 'var(--success)' : 'var(--error)', textTransform: 'uppercase' }}>ENGINE STATUS: {data.systemStatus?.health || 'ACTIVE'}</p>
              <p style={{ margin: '4px 0 0', fontSize: '0.75rem', color: 'var(--text-primary)', fontWeight: 600 }}>{data.systemStatus?.health === 'OPTIMAL' ? 'System Integrity Verified' : 'Latency Detected'}</p>
            </div>
          </div>
        </div>



        <div style={{ gridColumn: 'span 4', ...cardStyle, display: 'flex', flexDirection: 'column', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1rem', fontSize: '1rem' }}>Risk Attribution</h3>
          <div style={{ flex: 1 }}>
            {showHeavyCharts ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={(data.riskPlatformData?.labels || []).map((l, i) => ({
                  name: l,
                  fake: data.riskPlatformData?.fake?.[i] || 0,
                  authentic: data.riskPlatformData?.authentic?.[i] || 0
                }))}>
                  <defs>
                    <linearGradient id="colorPlatformFake" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#EF4444" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#EF4444" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorPlatformAuthentic" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10B981" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 10, fontWeight: 700 }} axisLine={false} tickLine={false} />
                  <YAxis hide />
                  <RechartsTooltip
                    contentStyle={{ background: 'var(--background-paper)', border: `1px solid var(--border-color)`, borderRadius: '12px', color: 'var(--text-primary)', backdropFilter: 'var(--glass-blur)' }}
                    itemStyle={{ fontSize: '11px', fontWeight: 800 }}
                  />
                  <Legend iconType="circle" wrapperStyle={{ fontSize: '10px', fontWeight: 700, paddingTop: '10px' }} />
                  <Area type="monotone" dataKey="fake" stroke="#EF4444" fillOpacity={1} fill="url(#colorPlatformFake)" strokeWidth={3} name="Artificial Signal" />
                  <Area type="monotone" dataKey="authentic" stroke="#10B981" fillOpacity={1} fill="url(#colorPlatformAuthentic)" strokeWidth={3} name="Verified Human" />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="skeleton" style={{ width: '100%', height: '220px' }}></div>
            )}
          </div>
        </div>

        <div style={{ gridColumn: 'span 4', ...cardStyle, display: 'flex', flexDirection: 'column', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1rem', fontSize: '1rem' }}>Content Distribution</h3>
          <div style={{ flex: 1, minHeight: '200px' }}>
            {showHeavyCharts ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data?.contentTypes?.data?.length > 0 ? data.contentTypes.labels.map((l, i) => ({ name: l || 'Unknown', value: data.contentTypes.data[i] || 0 })) : []}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={80}
                    paddingAngle={8}
                    dataKey="value"
                    nameKey="name"
                  >
                    <Cell fill="var(--accent-cyan)" />
                    <Cell fill="var(--accent-violet)" />
                    <Cell fill="var(--success)" />
                    <Cell fill="var(--text-muted)" />
                  </Pie>
                  <RechartsTooltip
                    contentStyle={{
                      background: 'var(--background-paper)',
                      border: `1px solid var(--border-color)`,
                      borderRadius: '12px',
                      backdropFilter: 'var(--glass-blur)',
                      color: 'var(--text-primary)',
                      boxShadow: 'var(--shadow-lg)'
                    }}
                    itemStyle={{ fontWeight: 800, fontSize: '13px', textTransform: 'uppercase' }}
                    labelStyle={{ display: 'none' }}
                    formatter={(value, name) => [value, name]}
                  />
                  <Legend iconType="circle" layout="vertical" verticalAlign="middle" align="right" wrapperStyle={{ fontSize: '11px', fontWeight: 700, color: 'var(--text-primary)' }} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="skeleton" style={{ width: '100%', height: '220px' }}></div>
            )}
          </div>
        </div>

        {/* NEW FEATURES: Manipulation Vector Analysis & Active Investigations */}
        <div style={{ gridColumn: 'span 4', ...cardStyle }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem' }}>Manipulation Vector Analysis</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={data.manipulationVectors || []} layout="vertical">
              <XAxis type="number" hide />
              <YAxis dataKey="name" type="category" width={90} tick={{ fill: 'var(--text-secondary)', fontSize: 10 }} />
              <RechartsTooltip
                contentStyle={{ background: 'var(--background-paper)', border: `1px solid var(--border-color)`, borderRadius: '12px', color: 'var(--text-primary)' }}
                itemStyle={{ color: 'var(--text-primary)' }}
              />
              <Bar dataKey="value" fill="#06B6D4" radius={[0, 4, 4, 0]} barSize={15} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={{ gridColumn: 'span 8', ...cardStyle, borderLeft: '4px solid #6366F1' }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem' }}>Forensic Propagation Timeline</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {(data.propagationTimeline || []).map((event, i) => (
              <div key={i} style={{ display: 'flex', gap: '15px' }}>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                  <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--primary-color)' }}></div>
                  {i < data.propagationTimeline.length - 1 && <div style={{ width: '2px', flex: 1, background: 'var(--border-color)', margin: '4px 0' }}></div>}
                </div>
                <div style={{ paddingBottom: '10px' }}>
                  <p style={{ margin: 0, fontSize: '0.8rem', fontWeight: 800, color: 'var(--text-primary)' }}>{event.event}</p>
                  <p style={{ margin: 0, fontSize: '0.65rem', opacity: 0.6 }}>{new Date(event.timestamp).toLocaleString()} | Node: {event.node}</p>
                </div>
              </div>
            ))}
            {(!data.propagationTimeline || data.propagationTimeline.length === 0) && (
              <p style={{ fontSize: '0.75rem', opacity: 0.6, textAlign: 'center', padding: '2rem' }}>No propagation events recorded yet.</p>
            )}
          </div>
        </div>

        {/* THREAT ORIGIN ANALYSIS */}
        <div style={{ gridColumn: 'span 4', ...cardStyle, borderLeft: '4px solid #F59E0B' }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', textTransform: 'uppercase', color: '#F59E0B', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Public sx={{ fontSize: 20 }} /> Threat Origin Analysis
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {(data.threatOrigins || []).map((origin, idx) => (
              <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{origin.country}</span>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flex: 1, margin: '0 20px' }}>
                  <div style={{ flex: 1, height: '6px', background: 'rgba(255,255,255,0.1)', borderRadius: '3px', overflow: 'hidden' }}>
                    <div style={{ width: `${(origin.count / (data.metrics?.totalScans || 1) * 100).toFixed(0)}%`, height: '100%', background: origin.level === 'CRITICAL' ? 'var(--error)' : (origin.level === 'HIGH' ? 'var(--warning)' : 'var(--success)') }}></div>
                  </div>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', width: '30px' }}>{origin.count}</span>
                </div>
                <span style={{ fontSize: '0.65rem', fontWeight: 900, color: origin.level === 'CRITICAL' ? 'var(--error)' : (origin.level === 'HIGH' ? 'var(--warning)' : 'var(--success)') }}>
                  {origin.level}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* CYBER MITIGATION ACTIONS */}
        <div style={{ gridColumn: 'span 6', ...cardStyle, borderRight: '4px solid var(--primary-color)' }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', textTransform: 'uppercase', color: 'var(--primary-color)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Shield sx={{ fontSize: 20 }} /> Cyber Mitigation
          </h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
            <button style={{ padding: '12px', background: 'rgba(239, 68, 68, 0.1)', color: '#EF4444', border: '1px solid rgba(239, 68, 68, 0.2)', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 700, cursor: 'pointer', transition: '0.2s' }}>
              Quarantine Asset
            </button>
            <button style={{ padding: '12px', background: 'rgba(245, 158, 11, 0.1)', color: '#F59E0B', border: '1px solid rgba(245, 158, 11, 0.2)', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 700, cursor: 'pointer', transition: '0.2s' }}>
              Generate Alert
            </button>
            <button style={{ padding: '12px', background: 'rgba(16, 185, 129, 0.1)', color: '#10B981', border: '1px solid rgba(16, 185, 129, 0.2)', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 700, cursor: 'pointer', transition: '0.2s' }}>
              Export Evidence
            </button>
            <button style={{ padding: '12px', background: 'rgba(99, 102, 241, 0.1)', color: '#6366F1', border: '1px solid rgba(99, 102, 241, 0.2)', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 700, cursor: 'pointer', transition: '0.2s' }}>
              Neural Sync
            </button>
          </div>
          <div style={{ marginTop: '1.5rem', padding: '10px', background: 'var(--card-hover)', borderRadius: '10px', border: '1px solid var(--border-color)' }}>
            <p style={{ margin: 0, fontSize: '0.7rem', color: 'var(--text-muted)' }}>NETWORK TELEMETRY</p>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '5px' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 700 }}>LATENCY: {data.networkTelemetry?.latency || '24ms'}</span>
              <span style={{ fontSize: '0.75rem', fontWeight: 700 }}>LOSS: {data.networkTelemetry?.packetLoss || '0%'}</span>
            </div>
          </div>
        </div>

        <div style={{ gridColumn: 'span 6', ...cardStyle, position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: '4px', background: 'linear-gradient(90deg, #06B6D4, #6366F1)' }}></div>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Psychology sx={{ color: '#06B6D4' }} /> Intelligence Matrix
          </h3>

          <div style={{ display: 'flex', height: '180px', gap: '10px' }}>
            {/* Y-Axis Labels (Platforms) */}
            <div style={{ width: '60px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '5px 0', fontSize: '9px', fontWeight: 800, opacity: 0.6 }}>
              {['Insta', 'Twitter', 'FaceB', 'TikTok'].map(p => <div key={p}>{p}</div>)}
            </div>

            {/* The Matrix Grid */}
            <div style={{ flex: 1, display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '4px', position: 'relative' }}>
              {showHeavyCharts ? (data.neuralMatrix || []).map((cell, idx) => (
                <div
                  key={idx}
                  style={{
                    background: `rgba(6, 182, 212, ${cell.v / 100})`,
                    borderRadius: '4px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    cursor: 'crosshair',
                    transition: 'all 0.2s',
                    border: cell.v > 50 ? '1px solid rgba(255,255,255,0.2)' : 'none'
                  }}
                  title={`${cell.x} vs ${cell.y}: ${cell.v}% Confidence`}
                >
                  {cell.v > 60 && <span style={{ fontSize: '8px', color: 'white', fontWeight: 900 }}>{cell.v}%</span>}
                </div>
              )) : <div className="skeleton" style={{ gridColumn: 'span 4', gridRow: 'span 4', height: '180px', width: '100%' }}></div>}

              {/* X-Axis Labels (Vectors) */}
              <div style={{ position: 'absolute', bottom: '-22px', left: 0, right: 0, display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', textAlign: 'center', fontSize: '9px', fontWeight: 800, opacity: 0.6 }}>
                {['Visual', 'Struct', 'Text', 'Net'].map(v => <div key={v}>{v}</div>)}
              </div>
            </div>
          </div>
          <p style={{ marginTop: '2.5rem', fontSize: '0.65rem', opacity: 0.5, fontStyle: 'italic' }}>
            * Heatmap weights reflect real-time cross-vector forensic correlation.
          </p>
        </div>

        {/* 4. GLOBAL THREAT MAP (Moved to Bottom) */}
        <div style={{ gridColumn: 'span 12', ...cardStyle, padding: 0, display: 'flex', flexDirection: 'column' }}>
          <div style={{ padding: '1rem 1.5rem', borderBottom: darkMode ? '1px solid rgba(255,255,255,0.05)' : '1px solid #E2E8F0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h3 style={{ margin: 0, fontSize: '1rem' }}><Public sx={{ mr: 1, verticalAlign: 'text-bottom' }} />Live Geo-Forensics</h3>
            <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="checkbox" checked={showMapInterface} onChange={(e) => setShowMapInterface(e.target.checked)} style={{ accentColor: 'var(--primary-color)' }} />
                <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-secondary)' }}>Show Map Interface</span>
              </label>
              <span style={{ fontSize: '0.7rem', opacity: 0.5 }}>Live Geo-IP Tracking</span>
            </div>
          </div>
          {showMapInterface ? (
            <div style={{ flex: 1, minHeight: '400px', background: '#0F172A', position: 'relative' }}>
              <MapContainer center={[20, 0]} zoom={2} style={{ height: '400px', width: '100%', background: '#0F172A' }}>
                <TileLayer
                  url={darkMode
                    ? "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                    : "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"}
                />
                {(data.geoData || []).map(geo => (
                  <Marker key={geo.id} position={[geo.lat, geo.lng]}>
                    <Popup className="cyber-popup">
                      <div style={{ padding: '5px' }}>
                        <strong style={{ color: 'var(--primary-color)', fontSize: '1rem' }}>{geo.scanTitle || geo.fileName}</strong>
                        <p style={{ margin: '5px 0', fontSize: '0.8rem', color: '#64748B' }}>
                          <span style={{ fontWeight: 800 }}>Status:</span> <span style={{ color: geo.status === 'FAKE' ? '#EF4444' : '#10B981' }}>{geo.status}</span>
                        </p>
                        <button
                          onClick={() => navigate(`/reports?id=${geo.id}`)}
                          style={{ width: '100%', padding: '6px', background: 'var(--primary-color)', color: 'white', border: 'none', borderRadius: '8px', fontSize: '0.7rem', fontWeight: 800, cursor: 'pointer', marginTop: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '4px' }}
                        >
                          <Description sx={{ fontSize: 14 }} /> Open Report
                        </button>
                        <button
                          onClick={() => navigate(`/reports?id=${geo.id}&viewMap=true`)}
                          style={{ width: '100%', padding: '6px', background: 'rgba(6, 182, 212, 0.1)', color: 'var(--primary-color)', border: '1px solid rgba(6, 182, 212, 0.4)', borderRadius: '8px', fontSize: '0.7rem', fontWeight: 800, cursor: 'pointer', marginTop: '5px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '4px' }}
                        >
                          <LocationOn sx={{ fontSize: 14 }} /> View Map
                        </button>
                      </div>
                    </Popup>
                  </Marker>
                ))}
              </MapContainer>
            </div>
          ) : (
            <div style={{ height: '100px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--card-hover)', opacity: 0.5 }}>
              <p style={{ margin: 0, fontSize: '0.8rem', fontWeight: 700 }}>Geo-Forensic Interface Offline</p>
            </div>
          )}
        </div>

      </div>

    </div>
  );
};

export default Dashboard;
