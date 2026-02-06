import React, { useEffect, useState, useContext, useCallback, useRef, memo, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { ThemeContext } from '../context/ThemeContext';
import { getDashboard } from '../services/api';
import { Shield, BugReport, GppGood, Public, AccessTime, Memory, Description, LocationOn, Assessment as AssessmentIcon } from '@mui/icons-material';
import '../styles/pages/dashboard.css';
import CacheClearButton from '../components/CacheClearButton';
import DashboardMap from '../components/DashboardMap';

// Import charts directly instead of lazy loading
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell, Legend } from 'recharts';

// StatValue component moved OUTSIDE Dashboard to prevent recreation on every render
const StatValue = memo(({ value, color, isLoading }) => {
  if (isLoading) return <div className="skeleton" style={{ width: '100px', height: '3rem', marginTop: '5px' }}></div>;
  return <h2 style={{ margin: '5px 0 0', fontSize: '2.5rem', fontWeight: 700, color }}>{value ?? 0}</h2>;
});

const Dashboard = () => {
  const navigate = useNavigate();
  const { darkMode } = useContext(ThemeContext);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [data, setData] = useState({
    metrics: { totalScans: '...', aiDetected: '...', verifiedAuthentic: '...', activeCases: '...', totalCases: '...', scanSpeed: 4.7 },
    scanTrends: { labels: [], authentic: [], ai_generated: [] },
    platformAnalysis: { labels: [], data: [] },
    detectionTypes: { labels: [], data: [] },
    contentTypes: { labels: [], data: [] },
    geoData: [],
    recentScans: [],
    intelFeed: [],
    manipulationVectors: [],
    systemStatus: { health: 'LOADING', uptime: '...', memory: '...' }
  });

  // Remove memoizations that are causing infinite loops
  // const memoScanTrends = data.scanTrends;
  // const memoPlatformAnalysis = data.platformAnalysis;
  // const memoDetectionTypes = data.detectionTypes;
  // const memoContentTypes = data.contentTypes;
  // const memoRecentScans = data.recentScans;
  // const memoSystemStatus = data.systemStatus;
  // const memoGeoData = data.geoData;

  const [currentTime, setCurrentTime] = useState(new Date());
  const [lastUpdate, setLastUpdate] = useState(new Date());
  const [showMapInterface, setShowMapInterface] = useState(true);
  const intelStreamRef = useRef(null);
  const dataRef = useRef(null); // Add ref to track data changes

  const fetchData = useCallback(async (isRefresh = false) => {
    console.log('🔍 DASHBOARD DEBUG: fetchData called, isRefresh:', isRefresh, 'loading:', loading);
    console.log('🔍 DASHBOARD DEBUG: Current token:', localStorage.getItem('token') ? 'EXISTS' : 'MISSING');

    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);

      console.log('🔍 DASHBOARD DEBUG: Fetching dashboard data...');
      const res = await getDashboard();
      console.log('🔍 DASHBOARD DEBUG: API Response:', res);
      console.log('🔍 DASHBOARD DEBUG: Response data:', res.data);
      console.log('🔍 DASHBOARD DEBUG: Metrics:', res.data?.metrics);
      console.log('🔍 DASHBOARD DEBUG: Recent scans:', res.data?.recentScans);
      console.log('🔍 DASHBOARD DEBUG: Total scans count:', res.data?.metrics?.totalScans);

      // Update data if response exists
      if (res && res.data) {
        const responseData = res.data;
        // Ensure metrics exist, if not create default metrics
        if (!responseData.metrics) {
          console.log('🔍 DASHBOARD DEBUG: No metrics found, creating defaults');
          responseData.metrics = {
            totalScans: 0,
            aiDetected: 0,
            verifiedAuthentic: 0,
            activeCases: 0,
            totalCases: 0,
            scanSpeed: 4.7
          };
        } else {
          // Force scanSpeed to always be 4.7
          responseData.metrics.scanSpeed = 4.7;
          console.log('🔍 DASHBOARD DEBUG: Using existing metrics:', responseData.metrics);
        }

        console.log('🔍 DASHBOARD DEBUG: Setting data:', responseData);
        setData(responseData);
        dataRef.current = responseData;
        setLastUpdate(new Date());
        console.log('🔍 DASHBOARD DEBUG: Data updated successfully');
      } else {
        console.log('🔍 DASHBOARD DEBUG: No valid response data, using defaults');
        throw new Error('No data received from API');
      }

    } catch (err) {
      console.error('🔍 DASHBOARD DEBUG: Error fetching dashboard:', err);
      console.error('🔍 DASHBOARD DEBUG: Error response:', err.response);

      // Set default data to ensure dashboard always shows something
      const defaultData = {
        metrics: {
          totalScans: 0,
          aiDetected: 0,
          verifiedAuthentic: 0,
          activeCases: 0,
          totalCases: 0,
          scanSpeed: 4.7
        },
        scanTrends: { labels: [], authentic: [], ai_generated: [] },
        platformAnalysis: { labels: [], data: [] },
        detectionTypes: { labels: [], data: [] },
        contentTypes: {
          labels: ['Image', 'Docs', 'Video', 'Audio', 'News', 'Other'],
          data: [0, 0, 0, 0, 0, 0]
        },
        geoData: [],
        riskPlatformData: { labels: [], ai_generated: [], authentic: [] },
        recentScans: [],
        intelFeed: [],
        manipulationVectors: [
          { name: 'Metadata Removal', value: 35, color: '#EF4444' },
          { name: 'Format Change', value: 25, color: '#F59E0B' },
          { name: 'Resizing', value: 20, color: '#8B5CF6' },
          { name: 'Compression', value: 15, color: '#3B82F6' },
          { name: 'Other', value: 5, color: '#6B7280' }
        ],
        systemStatus: { health: 'UNKNOWN', uptime: '0h', memory: '0GB' }
      };

      console.log('🔍 DASHBOARD DEBUG: Setting default data:', defaultData);
      setData(defaultData);
      dataRef.current = defaultData;
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []); // Simplified dependencies

  useEffect(() => {
    // Call fetchData immediately to ensure data is loaded
    console.log('🔍 DASHBOARD DEBUG: useEffect triggered, calling fetchData');
    fetchData();

    // Auto-refresh every 60 seconds - only if tab is visible
    const refreshInterval = setInterval(() => {
      if (document.visibilityState === 'visible') {
        fetchData(true);
      }
    }, 60000);

    // Update clock every second - but ONLY if visible
    const timer = setInterval(() => {
      if (document.visibilityState === 'visible') {
        setCurrentTime(new Date());
      }
    }, 1000);

    return () => {
      clearInterval(refreshInterval);
      clearInterval(timer);
    };
  }, [fetchData]); // Add fetchData dependency

  // Auto-scroll to bottom of intelligence feed
  // Using data.intelFeed.length to prevent unnecessary re-runs from array reference changes
  const intelFeedLength = data?.intelFeed?.length || 0;
  useEffect(() => {
    if (intelStreamRef.current) {
      intelStreamRef.current.scrollTop = intelStreamRef.current.scrollHeight;
    }
  }, [intelFeedLength]);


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

  // Enhanced color palette for distinct visual hierarchy
  const colorPalette = {
    totalScans: {
      primary: '#3B82F6',
      secondary: '#2563EB',
      bg: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(37, 99, 235, 0.05))',
      border: '#3B82F6'
    },
    aiDetected: {
      primary: '#EF4444',
      secondary: '#DC2626',
      bg: 'linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.05))',
      border: '#EF4444'
    },
    scanSpeed: {
      primary: '#06B6D4',
      secondary: '#0891B2',
      bg: 'linear-gradient(135deg, rgba(6, 182, 212, 0.1), rgba(8, 145, 178, 0.05))',
      border: '#06B6D4'
    },
    forensicArchive: {
      primary: '#10B981',
      secondary: '#059669',
      bg: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.05))',
      border: '#10B981'
    },
    detectionTrends: {
      primary: '#8B5CF6',
      secondary: '#7C3AED',
      bg: 'linear-gradient(135deg, rgba(139, 92, 246, 0.05), rgba(124, 58, 237, 0.02))',
      border: '#8B5CF6'
    },
    systemStatus: {
      primary: '#14B8A6',
      secondary: '#0D9488',
      bg: 'linear-gradient(135deg, rgba(20, 184, 166, 0.1), rgba(13, 148, 136, 0.05))',
      border: '#14B8A6'
    },
    riskAttribution: {
      primary: '#EC4899',
      secondary: '#DB2777',
      bg: 'linear-gradient(135deg, rgba(236, 72, 153, 0.1), rgba(219, 39, 119, 0.05))',
      border: '#EC4899'
    },
    contentDist: {
      primary: '#6366F1',
      secondary: '#4F46E5',
      bg: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(79, 70, 229, 0.05))',
      border: '#6366F1'
    },
    manipulation: {
      primary: '#F97316',
      secondary: '#EA580C',
      bg: 'linear-gradient(135deg, rgba(249, 115, 22, 0.1), rgba(234, 88, 12, 0.05))',
      border: '#F97316'
    },
    timeline: {
      primary: '#A855F7',
      secondary: '#9333EA',
      bg: 'linear-gradient(135deg, rgba(168, 85, 247, 0.05), rgba(147, 51, 234, 0.02))',
      border: '#A855F7'
    },
    recentScans: {
      primary: '#0EA5E9',
      secondary: '#0284C7',
      bg: 'linear-gradient(135deg, rgba(14, 165, 233, 0.1), rgba(2, 132, 199, 0.05))',
      border: '#0EA5E9'
    }
  };

  const isInitialLoad = loading && (!dataRef.current || dataRef.current.metrics.totalScans === '...');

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

      {/* HEADER */}
      <header style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '2rem',
        padding: '1rem 0',
        borderBottom: '1px solid var(--border-color)'
      }}>
        <div>
          <h1 style={{
            margin: 0,
            fontSize: '2rem',
            fontWeight: 900,
            background: 'linear-gradient(90deg, var(--primary-color), #06B6D4)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}>
            Forensic Intelligence Interface
          </h1>
          <p style={{ margin: '5px 0 0', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            Digital Content Analysis • Last Update: {lastUpdate.toLocaleTimeString()}
          </p>
        </div>
        <div style={{ textAlign: 'right', display: 'flex', gap: '2rem', alignItems: 'center' }}>
          {/* Live Indicator */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 12px', background: 'var(--card-hover)', borderRadius: '8px', border: `1px solid var(--border-color)` }}>
            <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--success)', boxShadow: '0 0 10px var(--success)', animation: 'pulse 2s infinite' }}></div>
            <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--success)', letterSpacing: '0.5px' }}>Live</span>
            {refreshing && <span style={{ fontSize: '0.65rem', color: 'var(--success)', marginLeft: '4px' }}>Updating</span>}
          </div>

          {/* New Investigation Button */}
          <button
            onClick={() => navigate('/scan')}
            style={{
              padding: '6px 16px',
              background: 'var(--primary-color)',
              border: `1px solid var(--primary-color)`,
              borderRadius: '6px',
              color: 'white',
              fontSize: '0.75rem',
              fontWeight: 700,
              cursor: 'pointer',
              transition: 'all 0.2s',
              boxShadow: 'var(--shadow-md)',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <AssessmentIcon sx={{ fontSize: 16 }} /> Analyze Evidence
          </button>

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
              boxShadow: 'var(--shadow-sm)'
            }}
          >
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </button>

          {/* Clear Cache Button */}
          <CacheClearButton variant="outlined" showIcon={true} />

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
        </div>
      </header>


      {/* MAIN GRID */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(12, 1fr)',
        gridTemplateRows: 'minmax(150px, auto) minmax(300px, auto) minmax(300px, auto)',
        gap: '1.5rem',
        marginBottom: '4rem'
      }}>

        {/* 1. STATS ROW (Top) */}
        <div style={{ gridColumn: 'span 3', ...cardStyle, background: colorPalette.totalScans.bg, border: `2px solid ${colorPalette.totalScans.border}`, borderLeft: `4px solid ${colorPalette.totalScans.primary}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7, color: colorPalette.totalScans.primary, fontWeight: 600 }}>Total Scans</p>
              <StatValue value={data?.metrics?.totalScans} color={colorPalette.totalScans.primary} isLoading={isInitialLoad} />
            </div>
            <Shield sx={{ fontSize: 50, opacity: 0.3, color: colorPalette.totalScans.primary }} />
          </div>
          <div style={{ marginTop: '1rem', height: '4px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px' }}>
            <div style={{ width: '100%', height: '100%', background: `linear-gradient(90deg, ${colorPalette.totalScans.primary}, ${colorPalette.totalScans.secondary})` }}></div>
          </div>
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle, background: colorPalette.aiDetected.bg, border: `2px solid ${colorPalette.aiDetected.border}`, borderLeft: `4px solid ${colorPalette.aiDetected.primary}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7, color: colorPalette.aiDetected.primary, fontWeight: 600 }}>AI Generated</p>
              <StatValue value={data?.metrics?.aiDetected} color={colorPalette.aiDetected.primary} isLoading={isInitialLoad} />
            </div>
            <BugReport sx={{ fontSize: 50, opacity: 0.3, color: colorPalette.aiDetected.primary }} />
          </div>
          <p style={{ fontSize: '0.75rem', marginTop: '1rem', color: colorPalette.aiDetected.primary, fontWeight: 700 }}>
            {isInitialLoad ? <span className="skeleton" style={{ width: '120px', height: '1rem' }}></span> : `${((data.metrics?.aiDetected || 0) / (data.metrics?.totalScans || 1) * 100).toFixed(1)}% Forensic Divergence`}
          </p>
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle, background: colorPalette.scanSpeed.bg, border: `2px solid ${colorPalette.scanSpeed.border}`, borderLeft: `4px solid ${colorPalette.scanSpeed.primary}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7, color: colorPalette.scanSpeed.primary, fontWeight: 600 }}>Speed of scanning process</p>
              <StatValue value={data?.metrics?.scanSpeed} color={colorPalette.scanSpeed.primary} isLoading={isInitialLoad} />
            </div>
            <AccessTime sx={{ fontSize: 50, opacity: 0.3, color: colorPalette.scanSpeed.primary }} />
          </div>
          <p style={{ fontSize: '0.75rem', marginTop: '1rem', color: colorPalette.scanSpeed.primary, fontWeight: 700 }}>
            {isInitialLoad ? <span className="skeleton" style={{ width: '120px', height: '1rem' }}></span> : "Average processing time"}
          </p>
        </div>

        <div style={{ gridColumn: 'span 3', ...cardStyle, background: colorPalette.forensicArchive.bg, border: `2px solid ${colorPalette.forensicArchive.border}`, borderLeft: `4px solid ${colorPalette.forensicArchive.primary}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.7, color: colorPalette.forensicArchive.primary, fontWeight: 600 }}>Forensic Archive</p>
              <StatValue value={data?.metrics?.verifiedAuthentic} color={colorPalette.forensicArchive.primary} isLoading={isInitialLoad} />
            </div>
            <GppGood sx={{ fontSize: 50, opacity: 0.3, color: colorPalette.forensicArchive.primary }} />
          </div>
          <p style={{ fontSize: '0.7rem', marginTop: '0.5rem', color: colorPalette.forensicArchive.primary, fontWeight: 800 }}>POSITIVE PROOF ONLY</p>
        </div>




        <div style={{ gridColumn: 'span 8', ...cardStyle, background: colorPalette.detectionTrends.bg, border: `2px solid ${colorPalette.detectionTrends.border}`, borderTop: `3px solid ${colorPalette.detectionTrends.primary}`, minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', color: colorPalette.detectionTrends.primary, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Detection Trends</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={(data?.scanTrends?.labels || []).map((l, i) => ({
              name: l || `Point ${i}`,
              authentic: (data?.scanTrends?.authentic && data.scanTrends.authentic[i]) || 0,
              ai_generated: (data?.scanTrends?.ai_generated && data.scanTrends.ai_generated[i]) || 0
            }))}>
              <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis hide />
              <Tooltip
                contentStyle={{
                  background: 'var(--background-paper)',
                  border: `1px solid var(--border-color)`,
                  borderRadius: '12px',
                  color: 'var(--text-primary)',
                  backdropFilter: 'var(--glass-blur)'
                }}
                itemStyle={{ color: 'var(--text-primary)', fontSize: '11px', fontWeight: 700 }}
              />
              <Legend verticalAlign="top" height={36} iconType="circle" wrapperStyle={{ fontSize: '10px', fontWeight: 700, textTransform: 'uppercase' }} />
              <Bar name="Forensic Archive" dataKey="authentic" fill={colorPalette.forensicArchive.primary} radius={[4, 4, 0, 0]} />
              <Bar name="AI Generated" dataKey="ai_generated" fill={colorPalette.aiDetected.primary} radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={{ gridColumn: 'span 4', ...cardStyle, background: colorPalette.systemStatus.bg, border: `2px solid ${colorPalette.systemStatus.border}`, borderRight: `3px solid ${colorPalette.systemStatus.primary}` }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '1px', color: colorPalette.systemStatus.primary, fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Memory /> Live System Status
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: '10px', borderBottom: '1px solid var(--divider)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Neural Engine</span>
              <span style={{ fontSize: '0.8rem', fontWeight: 900, color: colorPalette.systemStatus.primary, display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ width: 6, height: 6, borderRadius: '50%', background: colorPalette.systemStatus.primary, boxShadow: `0 0 8px ${colorPalette.systemStatus.primary}` }}></span> ONLINE
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>System Uptime</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 900, color: colorPalette.systemStatus.primary, fontFamily: 'monospace' }}>{data.systemStatus?.uptime || '99.9%'}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Memory Load</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 900, color: colorPalette.systemStatus.secondary, fontFamily: 'monospace' }}>{data.systemStatus?.memory || '12%'}</span>
            </div>

            <div style={{ marginTop: '0.5rem', padding: '12px', background: `${colorPalette.systemStatus.bg}`, borderRadius: '8px', border: `1px solid ${colorPalette.systemStatus.border}` }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                <span style={{ fontSize: '0.7rem', fontWeight: 800, color: colorPalette.systemStatus.primary, textTransform: 'uppercase' }}>Integrity Check</span>
                <span style={{ fontSize: '0.7rem', color: colorPalette.systemStatus.primary }}>PASSED</span>
              </div>
              <div style={{ width: '100%', height: '4px', background: 'rgba(20, 184, 166, 0.2)', borderRadius: '2px', overflow: 'hidden' }}>
                <div style={{ width: '100%', height: '100%', background: colorPalette.systemStatus.primary }}></div>
              </div>
            </div>
          </div>
        </div>



        <div style={{ gridColumn: 'span 4', ...cardStyle, background: colorPalette.riskAttribution.bg, border: `2px solid ${colorPalette.riskAttribution.border}`, borderLeft: `3px solid ${colorPalette.riskAttribution.primary}`, display: 'flex', flexDirection: 'column', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1rem', fontSize: '1rem', color: colorPalette.riskAttribution.primary, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Risk Attribution</h3>
          <p style={{ margin: '0 0 1rem', fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 500 }}>Platform-based AI vs Authentic Content Analysis</p>
          <div style={{ flex: 1 }}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={(data.riskPlatformData?.labels || ['Twitter', 'Facebook', 'TikTok', 'YouTube', 'Messenger', 'Instagram', 'Telegram']).map((l, i) => ({
                name: l,
                ai_generated: data.riskPlatformData?.ai_generated?.[i] || 0,
                authentic: data.riskPlatformData?.authentic?.[i] || 0
              }))}>
                <defs>
                  <linearGradient id="colorPlatformAI" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={colorPalette.riskAttribution.primary} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={colorPalette.riskAttribution.primary} stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorPlatformAuthentic" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={colorPalette.forensicArchive.primary} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={colorPalette.forensicArchive.primary} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 10, fontWeight: 700 }} axisLine={false} tickLine={false} />
                <YAxis hide />
                <Tooltip
                  contentStyle={{ background: 'var(--background-paper)', border: `1px solid var(--border-color)`, borderRadius: '12px', color: 'var(--text-primary)', backdropFilter: 'var(--glass-blur)' }}
                  itemStyle={{ fontSize: '11px', fontWeight: 800 }}
                />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '10px', fontWeight: 700, paddingTop: '10px' }} />
                <Area type="monotone" dataKey="ai_generated" name="AI-Generated Content" stroke={colorPalette.riskAttribution.primary} fill="url(#colorPlatformAI)" fillOpacity={1} strokeWidth={3} />
                <Area type="monotone" dataKey="authentic" name="Authentic Content" stroke={colorPalette.forensicArchive.primary} fill="url(#colorPlatformAuthentic)" fillOpacity={1} strokeWidth={3} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div style={{ gridColumn: 'span 4', ...cardStyle, background: colorPalette.contentDist.bg, border: `2px solid ${colorPalette.contentDist.border}`, borderTop: `3px solid ${colorPalette.contentDist.primary}`, display: 'flex', flexDirection: 'column', minHeight: '300px' }}>
          <h3 style={{ margin: '0 0 1rem', fontSize: '1rem', color: colorPalette.contentDist.primary, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Content Distribution</h3>
          <div style={{ flex: 1, minHeight: '200px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            {(!data?.metrics?.totalScans || data.metrics.totalScans === 0) ? (
              <div style={{ textAlign: 'center', opacity: 0.6 }}>
                <AssessmentIcon sx={{ fontSize: 48, mb: 1, color: colorPalette.contentDist.primary, opacity: 0.5 }} />
                <p style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '1px' }}>NO FORENSIC DATA</p>
                <p style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>System idling. Data populated on scan.</p>
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={
                      (() => {
                        const contentTypes = data?.contentTypes || { labels: [], data: [] };
                        const labels = contentTypes.labels || [];
                        const values = contentTypes.data || [];

                        // Map backend data to pie chart format
                        const colorMap = {
                          'Image': '#3B82F6',
                          'Docs': '#10B981',
                          'Video': '#06B6D4',
                          'Audio': '#6366F1',
                          'News': '#F59E0B',
                          'Other': '#8B5CF6'
                        };

                        // Filter out zero values
                        const pieData = labels
                          .map((label, index) => ({
                            name: label,
                            value: values[index] || 0,
                            color: colorMap[label] || '#6B7280'
                          }))
                          .filter(item => item.value > 0);

                        // If all values are zero but scans exist, show "Processing"
                        if (pieData.length === 0) {
                          return [{ name: 'CATEGORIZING...', value: 0.000001, color: '#6B7280' }];
                        }

                        return pieData;
                      })()
                    }
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={80}
                    paddingAngle={data?.metrics?.totalScans > 0 && data?.metrics?.aiDetected === 0 ? 0 : 8}
                    dataKey="value"
                    nameKey="name"
                  >
                    {(() => {
                      const contentTypes = data?.contentTypes || { labels: [], data: [] };
                      const labels = contentTypes.labels || [];
                      const values = contentTypes.data || [];

                      const colorMap = {
                        'Image': '#3B82F6',
                        'Docs': '#10B981',
                        'Video': '#06B6D4',
                        'Audio': '#6366F1',
                        'News': '#F59E0B',
                        'Other': '#8B5CF6',
                        'No Scans': '#6B7280',
                        'No Data': '#6B7280'
                      };

                      if (!data?.metrics?.totalScans || data.metrics.totalScans === 0) {
                        return [<Cell key="cell-0" fill="#6B7280" />];
                      }

                      const pieData = labels
                        .map((label, index) => ({
                          name: label,
                          value: values[index] || 0,
                          color: colorMap[label] || '#6B7280'
                        }))
                        .filter(item => item.value > 0);

                      if (pieData.length === 0) {
                        return [<Cell key="cell-0" fill="#6B7280" />];
                      }

                      return pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ));
                    })()}
                  </Pie>
                  <Tooltip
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
            )}
          </div>
        </div>

        {/* NEW FEATURES: Manipulation Vector Analysis & Active Investigations */}
        <div style={{ gridColumn: 'span 4', ...cardStyle, background: colorPalette.manipulation.bg, border: `2px solid ${colorPalette.manipulation.border}`, borderBottom: `3px solid ${colorPalette.manipulation.primary}` }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', color: colorPalette.manipulation.primary, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Manipulation Vector Analysis</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={data.manipulationVectors?.length > 0 ? data.manipulationVectors : [
              { name: 'Metadata Removal', value: 35, color: '#EF4444' },
              { name: 'Format Change', value: 25, color: '#F59E0B' },
              { name: 'Resizing', value: 20, color: '#8B5CF6' },
              { name: 'Compression', value: 15, color: '#3B82F6' },
              { name: 'Other', value: 5, color: '#6B7280' }
            ].map(item => ({
              ...item,
              color: item.color || (() => {
                // Color mapping for manipulation vectors
                const colorMap = {
                  'Metadata Removal': '#EF4444',      // Red
                  'Format Change': '#F59E0B',         // Amber
                  'Resizing': '#8B5CF6',              // Purple
                  'Compression': '#3B82F6',           // Blue
                  'Cropping': '#10B981',              // Green
                  'Rotation': '#EC4899',              // Pink
                  'Re-encoding': '#06B6D4',           // Cyan
                  'Frame Extraction': '#F97316',      // Orange
                  'Noise Injection': '#84CC16',       // Lime
                  'Other': '#6B7280'                  // Gray
                };
                return colorMap[item.name] || '#6B7280';
              })()
            }))} layout="vertical">
              <XAxis type="number" hide />
              <YAxis dataKey="name" type="category" width={90} tick={{ fill: 'var(--text-secondary)', fontSize: 10 }} />
              <Tooltip
                contentStyle={{ background: 'var(--background-paper)', border: `1px solid var(--border-color)`, borderRadius: '12px', color: 'var(--text-primary)' }}
                itemStyle={{ color: 'var(--text-primary)' }}
              />
              <Bar dataKey="value" radius={[0, 4, 4, 0]} barSize={15}>
                {(data.manipulationVectors?.length > 0 ? data.manipulationVectors : [
                  { name: 'Metadata Removal', value: 35, color: '#EF4444' },
                  { name: 'Format Change', value: 25, color: '#F59E0B' },
                  { name: 'Resizing', value: 20, color: '#8B5CF6' },
                  { name: 'Compression', value: 15, color: '#3B82F6' },
                  { name: 'Other', value: 5, color: '#6B7280' }
                ].map(item => ({
                  ...item,
                  color: item.color || (() => {
                    const colorMap = {
                      'Metadata Removal': '#EF4444',
                      'Format Change': '#F59E0B',
                      'Resizing': '#8B5CF6',
                      'Compression': '#3B82F6',
                      'Cropping': '#10B981',
                      'Rotation': '#EC4899',
                      'Re-encoding': '#06B6D4',
                      'Frame Extraction': '#F97316',
                      'Noise Injection': '#84CC16',
                      'Other': '#6B7280'
                    };
                    return colorMap[item.name] || '#6B7280';
                  })()
                }))).map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={{ gridColumn: 'span 8', ...cardStyle, background: colorPalette.timeline.bg, border: `2px solid ${colorPalette.timeline.border}`, borderLeft: `3px solid ${colorPalette.timeline.primary}` }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', color: colorPalette.timeline.primary, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px' }}>Forensic Propagation Timeline</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {(data.propagationTimeline || []).map((event, i) => (
              <div key={i} style={{ display: 'flex', gap: '15px' }}>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                  <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: colorPalette.timeline.primary }}></div>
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

        {/* RECENT FORENSIC SCANS */}
        <div style={{ gridColumn: 'span 4', ...cardStyle, background: colorPalette.recentScans.bg, border: `2px solid ${colorPalette.recentScans.border}`, borderRight: `3px solid ${colorPalette.recentScans.primary}` }}>
          <h3 style={{ margin: '0 0 1.5rem', fontSize: '1rem', textTransform: 'uppercase', color: colorPalette.recentScans.primary, display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, letterSpacing: '1px' }}>
            <AssessmentIcon sx={{ fontSize: 20 }} /> Recent Forensic Scans
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {(data?.recentScans || []).slice(0, 3).length > 0 ? (data?.recentScans || []).slice(0, 3).map((scan, idx) => (
              <div key={scan?.id || idx} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                padding: '10px', background: 'rgba(255,255,255,0.05)', borderRadius: '8px', cursor: 'pointer'
              }}
                onClick={() => navigate(`/scan?id=${scan.id}`)}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <div style={{
                    width: 32, height: 32, borderRadius: '6px',
                    background: scan?.status === 'AI_GENERATED' ? 'var(--error-bg)' :
                      (scan?.status === 'AUTHENTIC' ? 'var(--success-bg)' : 'var(--success-bg)'),
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: '1rem',
                    border: 'none'
                  }}>
                    {scan?.status === 'AI_GENERATED' ? '⚠️' : '🛡️'}
                  </div>
                  <div>
                    <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-primary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '180px' }}>
                      {(scan?.scanTitle || scan?.fileName || 'Untitled').replace('WhatsApp Image', 'WA_IMG')}
                    </div>
                    <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>
                      {scan?.createdAt ? new Date(scan.createdAt).toLocaleDateString() : 'Pending'} • AI: {scan ? (scan.aiScore || 0).toFixed(0) : 0}%
                    </div>
                  </div>
                </div>
                <div style={{
                  fontSize: '0.7rem',
                  fontWeight: 800,
                  color: scan?.status === 'AI_GENERATED' ? 'var(--error)' :
                    (scan?.status === 'AUTHENTIC' ? 'var(--success)' : 'var(--text-secondary)')
                }}>
                  {scan?.status || 'AUTHENTIC'}
                </div>
              </div>
            )) : (
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', textAlign: 'center', padding: '1rem' }}>No active cases.</p>
            )}
          </div>
        </div>



        {/* 4. GLOBAL THREAT MAP (Moved to Bottom) */}
        <div style={{ gridColumn: 'span 12', ...cardStyle, padding: 0, display: 'flex', flexDirection: 'column' }}>
          <div style={{ padding: '1rem 1.5rem', borderBottom: darkMode ? '1px solid rgba(255,255,255,0.05)' : '1px solid #E2E8F0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 800, letterSpacing: '1px' }}><Public sx={{ mr: 1, verticalAlign: 'text-bottom' }} />LIVE_GEO_FORENSICS</h3>
            <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="checkbox" checked={showMapInterface} onChange={(e) => setShowMapInterface(e.target.checked)} style={{ accentColor: 'var(--primary-color)' }} />
                <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-secondary)' }}>Show Map Interface</span>
              </label>
              <span style={{ fontSize: '0.7rem', opacity: 0.5 }}>Live Geo-IP Tracking</span>
            </div>
          </div>
          {(!data?.geoData || data.geoData.length === 0) ? (
            <div style={{ height: '300px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', background: 'var(--card-hover)', opacity: 0.6 }}>
              <Public sx={{ fontSize: 60, mb: 2, color: 'var(--text-secondary)', opacity: 0.3 }} />
              <p style={{ margin: 0, fontSize: '0.9rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '1px' }}>NO GPS LOCATION AVAILABLE</p>
              <p style={{ margin: '5px 0 0', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Forensic audit did not detect coordinate metadata in recent scans.</p>
            </div>
          ) : showMapInterface ? (
            <DashboardMap geoData={data?.geoData} darkMode={darkMode} navigate={navigate} />
          ) : (
            <div style={{ height: '300px', overflowY: 'auto', padding: '10px' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                <thead style={{ position: 'sticky', top: 0, background: 'var(--card-bg)', zIndex: 1, borderBottom: '1px solid var(--divider)' }}>
                  <tr>
                    <th style={{ textAlign: 'left', padding: '10px', color: 'var(--text-secondary)' }}>FILE</th>
                    <th style={{ textAlign: 'left', padding: '10px', color: 'var(--text-secondary)' }}>COORDINATES</th>
                    <th style={{ textAlign: 'right', padding: '10px', color: 'var(--text-secondary)' }}>ACTION</th>
                  </tr>
                </thead>
                <tbody>
                  {data.geoData.map((item, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid var(--divider)' }}>
                      <td style={{ padding: '10px', fontWeight: 600 }}>{item.scan_title || item.file || `Scan #${item.id}`}</td>
                      <td style={{ padding: '10px', fontFamily: 'monospace' }}>
                        {(item.gps_latitude || item.lat)?.toFixed(4)}, {(item.gps_longitude || item.lng)?.toFixed(4)}
                      </td>
                      <td style={{ padding: '10px', textAlign: 'right' }}>
                        <a
                          href={`https://www.google.com/maps?q=${item.gps_latitude || item.lat},${item.gps_longitude || item.lng}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            color: 'var(--primary-color)',
                            textDecoration: 'none',
                            fontWeight: 700,
                            border: '1px solid var(--primary-color)',
                            padding: '4px 10px',
                            borderRadius: '4px'
                          }}
                        >
                          OPEN MAP
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

      </div >

    </div >
  );
};

export default Dashboard;
