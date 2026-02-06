import React, { useState, useEffect, useContext, useCallback } from 'react';
import { useLocation, useNavigate } from "react-router-dom";
import { getReports, getReport, getCases, attachEvidenceToCase, getMyScans, generateReportFromScan, getTakedownDraft } from "../services/api";
import { Description, GetApp, Visibility, Schedule, Person, Share, Public, Link as LinkIcon, Save, LocationOn, Shield, Print } from '@mui/icons-material';
import ReportsSkeleton from "../components/skeletons/ReportsSkeleton";
import { toast } from "react-toastify";
import EmptyState from "../components/EmptyState";
import { ThemeContext } from "../context/ThemeContext";
import { motion } from "framer-motion";
import { getDecryptedFile } from "../services/api";
import api from '../services/api';
import MetadataTable from "../components/scan/MetadataTable";
import { TableChart, Info } from '@mui/icons-material';
import "../styles/pages/reports.css";
import GPSMapView from "../components/GPSMapView";


const Reports = () => {
  // Secure Image Loader for Encrypted Evidence
  const SecureImage = ({ scanId, alt, style }) => {
    const [imgSrc, setImgSrc] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
      let url = null;
      const loadSecureImage = async () => {
        try {
          const response = await getDecryptedFile(scanId);
          url = URL.createObjectURL(response.data);
          setImgSrc(url);
        } catch (err) {
          console.error("Failed to load secure image:", err);
        } finally {
          setLoading(false);
        }
      };
      loadSecureImage();
      return () => { if (url) URL.revokeObjectURL(url); };
    }, [scanId]);

    if (loading) return <div style={{ ...style, background: 'rgba(255,255,255,0.05)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><div className="shimmer" style={{ width: '40px', height: '40px' }} /></div>;
    if (!imgSrc) return <div style={{ ...style, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Visibility style={{ opacity: 0.1 }} /></div>;

    return <img src={imgSrc} alt={alt} style={style} />;
  };



  // Recursive component to render OSINT/Metadata objects nicely
  const RenderForensicData = ({ data, level = 0 }) => {
    if (!data || typeof data !== 'object') return <span>{String(data)}</span>;

    // Check for GPS coordinates at top level of data
    const lat = data.GPSLatitude || data.gps_latitude;
    const lng = data.GPSLongitude || data.gps_longitude;

    return (
      <div style={{ marginLeft: level * 12, borderLeft: level > 0 ? '1px solid rgba(6, 182, 212, 0.2)' : 'none', paddingLeft: level > 0 ? '8px' : 0 }}>
        {lat && lng && level === 0 && <GPSMapView lat={parseFloat(lat)} lng={parseFloat(lng)} darkMode={darkMode} borderColor={borderColor} />}


        {Object.entries(data).map(([key, value]) => (
          <div key={key} style={{ marginBottom: '8px' }}>
            <span style={{ fontSize: '0.65rem', fontWeight: 900, color: key.toLowerCase().includes('gps') ? 'var(--error)' : 'var(--primary-color)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              {key.replace(/_/g, ' ')}
            </span>
            {typeof value === 'object' && value !== null ? (
              <div style={{ marginTop: '4px' }}><RenderForensicData data={value} level={level + 1} /></div>
            ) : (
              <div style={{
                fontSize: '0.9rem',
                color: key.toLowerCase().includes('gps') ? 'var(--error)' : 'var(--text-primary)',
                fontWeight: 600,
                fontFamily: 'monospace',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}>
                {key.toLowerCase().includes('gps') && <LocationOn style={{ fontSize: '14px' }} />}
                {String(value)}
              </div>
            )}
          </div>
        ))}
      </div>
    );
  };

  const [reports, setReports] = useState([]);
  const [scans, setScans] = useState([]);
  const [selectedReport, setSelectedReport] = useState(null);
  const [filter, setFilter] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [availableCases, setAvailableCases] = useState([]);
  const [showLinkModal, setShowLinkModal] = useState(false);
  const [linking, setLinking] = useState(false);
  const [generatingReport, setGeneratingReport] = useState(null);
  const [mapParams, setMapParams] = useState({ isVisible: false, lat: null, lng: null, title: '' });
  const [showTakedownModal, setShowTakedownModal] = useState(false);
  const [takedownDraft, setTakedownDraft] = useState('');
  const [fetchingTakedown, setFetchingTakedown] = useState(false);
  const { darkMode } = useContext(ThemeContext);
  const location = useLocation();
  const navigate = useNavigate();

  // Reports Page Color Palette - Indigo/Violet Theme (Documentation & Evidence)
  const reportPageColors = {
    primary: '#6366F1',      // Indigo
    secondary: '#8B5CF6',    // Violet
    accent: '#A855F7',       // Purple
    highlight: '#3B82F6',    // Blue
    border: '#6366F1',       // Indigo border
    bg: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.05))',
    cardBorder: '2px solid #6366F1',
    success: '#10B981',
    error: '#EF4444',
    warning: '#F59E0B'
  };

  // Modern Theme Variables
  const glassBg = 'var(--card-bg)';
  const borderColor = 'var(--border-color)';
  const textColor = 'var(--text-primary)';
  const mutedColor = 'var(--text-secondary)';
  const accentColor = reportPageColors.primary; // Use Reports theme color

  const backgroundStyle = {
    position: 'fixed',
    top: 0, left: 0, right: 0, bottom: 0,
    zIndex: -1,
    background: 'var(--bg-body)',
  };

  const fetchInitialData = useCallback(async () => {
    try {
      setLoading(true);
      const [reportsRes, scansRes] = await Promise.all([
        getReports(),
        getMyScans({ include_archived: true })
      ]);

      const reportsData = reportsRes.data;
      if (Array.isArray(reportsData)) {
        setReports(reportsData);
      } else if (reportsData && typeof reportsData === 'object') {
        setReports(Array.isArray(reportsData.results) ? reportsData.results : []);
      }

      const scansData = scansRes.data;
      if (Array.isArray(scansData)) {
        setScans(scansData);
      } else if (scansData && typeof scansData === 'object') {
        setScans(Array.isArray(scansData.results) ? scansData.results : []);
      }
    } catch (err) {
      console.error("Error fetching archival data:", err);
      if (err.response?.status === 401) {
        toast.error("Session expired. Please login again.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchInitialData();
    fetchCases();
    const interval = setInterval(() => {
      if (document.visibilityState === 'visible') {
        fetchInitialData();
      }
    }, 60000);
    return () => clearInterval(interval);
  }, [fetchInitialData]);

  // Deep-linking: Auto-open Map Modal if ?viewMap=true exists
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const id = params.get('id');
    const viewMap = params.get('viewMap');

    if (id && viewMap === 'true' && scans.length > 0) {
      const scan = scans.find(s => s.id.toString() === id);
      const report = reports.find(r => r.scan_id?.toString() === id || r.id.toString() === id);

      const target = scan || report;
      if (target) {
        const lat = target.metadata?.GPSLatitude || target.metadata?.gps_latitude ||
          (target.forensic_data?.GPSLatitude) || (target.forensic_data?.gps_latitude);
        const lng = target.metadata?.GPSLongitude || target.metadata?.gps_longitude ||
          (target.forensic_data?.GPSLongitude) || (target.forensic_data?.gps_longitude);

        if (lat && lng) {
          setMapParams({
            isVisible: true,
            lat: parseFloat(lat),
            lng: parseFloat(lng),
            title: target.scanTitle || target.fileName || target.name || `Archive #${id}`
          });
        }
      }
    }
  }, [location.search, scans, reports]);

  const fetchCases = async () => {
    try {
      const res = await getCases();
      setAvailableCases(res.data || []);
    } catch (err) {
      console.error("Error fetching cases:", err);
    }
  };

  const handleAttachToCase = async (caseId) => {
    try {
      setLinking(true);
      // We need the scan ID from the selected report
      const scanId = selectedReport.scan_id || selectedReport.scan;
      if (!scanId) {
        toast.error("No valid scan ID found for this report.");
        return;
      }
      await attachEvidenceToCase(caseId, scanId);
      toast.success("Evidence anchored successfully to case cluster.");
      setShowLinkModal(false);
    } catch (err) {
      toast.error("Failed to anchor evidence.");
    } finally {
      setLinking(false);
    }
  };

  const handleCreateReport = async (scanId) => {
    try {
      setGeneratingReport(scanId);
      const res = await generateReportFromScan(scanId);
      toast.success("Intelligence Report generated successfully!");
      // Refresh to get the new report linked
      fetchInitialData();
      // Open the modal for the new report
      setSelectedReport(res.data);
    } catch (err) {
      console.error("Report generation failed:", err);
      toast.error("Cloud processing failed. Try again later.");
    } finally {
      setGeneratingReport(null);
    }
  };

  const handleGenerateTakedown = async (scanId) => {
    try {
      setFetchingTakedown(true);
      const res = await getTakedownDraft(scanId);
      setTakedownDraft(res.data.draft);
      setShowTakedownModal(true);
    } catch (err) {
      toast.error("Failed to generate takedown request.");
    } finally {
      setFetchingTakedown(false);
    }
  };

  const handleExportForensicReport = async (reportId) => {
    try {
      toast.info("Generating forensic evidence block...");
      const response = await api.get(`v1/reports/${reportId}/export-forensic-report/`, {
        responseType: 'blob'
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `Forensic_Evidence_${reportId}.txt`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      toast.success("Forensic evidence exported successfully.");
    } catch (err) {
      console.error("Export failed:", err);
      toast.error("Forensic export failed. Backend error.");
    }
  };

  // Handle Deep Linking
  useEffect(() => {
    // Only attempt deep linking if reports are loaded OR if we have an ID to fetch
    const searchParams = new URLSearchParams(location.search);
    const reportId = searchParams.get('id');

    if (reportId) {
      // First try to find in existing list
      const report = reports.find(r =>
        r.id.toString() === reportId ||
        (r.scan_id && r.scan_id.toString() === reportId)
      );

      if (report) {
        setSelectedReport(report);
        setTimeout(() => {
          const element = document.getElementById(`report-${report.id}`);
          if (element) {
            element.scrollIntoView({ behavior: 'smooth', block: 'center' });
          }
        }, 500);
      } else if (!loading) {
        // Fallback: If not found in list and loading is done, try to fetch single report
        // This handles cases where new reports aren't in the initial page/list yet
        const fetchSingle = async () => {
          try {
            const res = await getReport(reportId);
            if (res.data) {
              const singleReport = res.data;
              // Add to list if not present (optional, but good for UI consistency)
              setReports(prev => {
                const remains = prev.filter(p => p.id !== singleReport.id);
                return [singleReport, ...remains];
              });
              setSelectedReport(singleReport);
            }
          } catch (err) {
            console.error("Failed to fetch deep-linked report:", err);
            // If fetch by ID fails, it might be a Scan ID that we can't easily fetch directly
            // In that case, we just stay on the list view.
          }
        };
        fetchSingle();
      }
    }
  }, [reports, location.search, loading]);

  const getStatusColor = (status) => {
    const statusLower = (status || '').toLowerCase();

    // PPO-2.0 Binary verdict system: Only AUTHENTIC gets green, everything else is red
    if (statusLower === 'authentic') {
      return { bg: '#ECFDF5', text: '#059669', border: '#A7F3D0' };
    }

    // PPO-2.0: Default to AI_GENERATED (red) for all other cases
    return { bg: '#FEE2E2', text: '#DC2626', border: '#FCA5A5' };
  };

  // Consolidate Archive logic
  const safeReports = Array.isArray(reports) ? reports : [];
  const safeScans = Array.isArray(scans) ? scans : [];

  const filteredArchives = safeScans.filter(scan => {
    const status = (scan.status || '').toLowerCase();
    const isArchived = scan.is_archived;

    // Filter logic
    let matchesFilter = true;
    if (filter === 'archive') {
      matchesFilter = isArchived === true;
    } else if (filter === 'ai_generated') {
      matchesFilter = status === 'ai_generated';
    } else if (filter === 'authentic') {
      matchesFilter = status === 'authentic';
    }

    const matchesSearch =
      (scan.scan_title || scan.file_name)?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      scan.id.toString().includes(searchTerm);

    return matchesFilter && matchesSearch;
  });

  const recentScansCount = safeScans.filter(s => {
    const d = new Date(s.created_at || s.timestamp);
    const now = new Date();
    return (now - d) < (24 * 60 * 60 * 1000);
  }).length;

  const handleExportJSON = (report) => {
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${report.name.replace(/[^a-z0-9]/gi, '_')}_data.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    toast.success("Raw data exported effectively as JSON");
  };

  const handleExportAll = () => {
    if (filteredArchives.length === 0) return toast.warning("No archives to export.");
    const blob = new Blob([JSON.stringify(filteredArchives, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `DCATS_All_Archives_Backup.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    toast.success(`Exported ${filteredArchives.length} archives to JSON`);
  };

  const handleExportCSV = (report) => {
    // Flatten the report object
    const rows = [];
    rows.push(['Key', 'Value']);
    rows.push(['Report Name', report.name || report.title]);
    rows.push(['Date', report.date]);
    rows.push(['Investigator', report.investigator]);
    rows.push(['Status', report.status || 'Final']);
    rows.push(['Neural Artifact Confidence', ((report.aiResults?.score || 0)).toFixed(1) + '%']);

    // Recursive flatten helper
    const flatten = (obj, prefix = '') => {
      for (const [key, value] of Object.entries(obj)) {
        if (typeof value === 'object' && value !== null) {
          flatten(value, `${prefix}${key} > `);
        } else {
          rows.push([`${prefix}${key}`, String(value)]);
        }
      }
    };

    if (report.metadata) {
      rows.push(['--- METADATA ---', '']);
      flatten(report.metadata);
    }

    if (report.osint) {
      rows.push(['--- OSINT ---', '']);
      flatten(report.osint);
    }

    const csvContent = "data:text/csv;charset=utf-8,"
      + rows.map(e => e.join(",")).join("\n");

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `${(report.name || 'report').replace(/[^a-z0-9]/gi, '_')}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    toast.success("Report exported as CSV");
  };

  const handlePrintReport = (report) => {
    // We can use a print-specific style or a new window
    const printWindow = window.open('', '_blank');
    const content = `
      <html>
        <head>
          <title>DCATS Forensic Report - ${report.name || report.title}</title>
          <style>
            body { font-family: 'Inter', system-ui, sans-serif; padding: 40px; color: #1e293b; line-height: 1.6; }
            .header { border-bottom: 2px solid #06b6d4; padding-bottom: 20px; margin-bottom: 30px; display: flex; justify-content: space-between; align-items: flex-end; }
            .logo { font-size: 24px; font-weight: 800; color: #06b6d4; }
            .meta-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px; }
            .section { margin-bottom: 30px; }
            .section-title { font-size: 18px; font-weight: 700; color: #06b6d4; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 15px; }
            .data-box { background: #f8fafc; padding: 15px; border-radius: 8px; font-family: monospace; white-space: pre-wrap; word-break: break-all; font-size: 13px; }
            .footer { margin-top: 50px; padding-top: 20px; border-top: 1px solid #e2e8f0; font-size: 12px; color: #64748b; text-align: center; }
            @media print { .no-print { display: none; } }
          </style>
        </head>
        <body>
          <div class="header">
            <div>
              <div class="logo">DCATS FORENSICS</div>
              <div style="font-size: 12px; opacity: 0.7;">Digital Content Authenticity & Tracking System</div>
            </div>
            <div style="text-align: right;">
              <div style="font-weight: 700;">OFFICIAL REPORT</div>
              <div style="font-size: 12px;">Ref: ${report.id || 'N/A'}</div>
            </div>
          </div>
          
          <div class="meta-grid">
            <div>
              <strong>Report Name:</strong> ${report.name || report.title}<br/>
              <strong>Date Generated:</strong> ${new Date(report.date).toLocaleString()}
            </div>
            <div>
              <strong>Investigator:</strong> ${report.investigator}<br/>
              <strong>Security Status:</strong> VERIFIED ARCHIVE
            </div>
          </div>

          <div class="section">
            <div class="section-title">Forensic Analysis Results</div>
            <p><strong>Overall Verdict:</strong> <span style="color: ${report.status === 'AI_GENERATED' ? '#DC2626' : '#059669'}; font-weight: 800;">${report.status || 'AUTHENTIC'}</span></p>
            <p><strong>Neural Artifact Confidence:</strong> ${((report.aiResults?.score || 0)).toFixed(1)}% (Strength of detectable AI patterns in image)</p>
          </div>

          <div class="section">
            <div class="section-title">Technical Metadata (EXIF)</div>
            <div class="data-box">${JSON.stringify(report.metadata || {}, null, 2)}</div>
          </div>

          <div class="section">
            <div class="section-title">OSINT Intelligence & Tracing</div>
            <div class="data-box">${JSON.stringify(report.osint || {}, null, 2)}</div>
          </div>

          <div class="section">
            <div class="section-title">Investigator Conclusions</div>
            <p>${report.conclusions || 'No manual conclusions provided. Automated forensic markers verify the authenticity status based on ELA and metadata signatures.'}</p>
          </div>

          <div class="footer">
            This document is a certified forensic output from the DCATS platform. 
            All evidence markers are anchored to the digital provenance and verification workflow.
          </div>
          
          <script>window.print();</script>
        </body>
      </html>
    `;
    printWindow.document.write(content);
    printWindow.document.close();
  };

  const handleShareReport = async (report) => {
    // ... (rest of share logic remains same)
    const reportUrl = `${window.location.origin}/reports/${report.id}`;
    const shareData = {
      title: `DCATS Forensic Report: ${report.name}`,
      text: `Check out this forensic report generated by DCATS for ${report.name}. Investigator: ${report.investigator}.`,
      url: reportUrl
    };

    if (navigator.share) {
      try {
        await navigator.share(shareData);
        toast.success("Report shared successfully");
      } catch (err) {
        console.error("Error sharing:", err);
      }
    } else {
      try {
        await navigator.clipboard.writeText(reportUrl);
        toast.success("Report link copied to clipboard!");
      } catch (err) {
        toast.error("Failed to copy link");
      }
    }
  };

  // Google Live Map Modal Component
  const MapModal = () => {
    if (!mapParams.isVisible) return null;

    // For now, using a standard search embed which is more lenient and doesn't require a restricted API key.
    const searchMapUrl = `https://www.google.com/maps?q=${mapParams.lat},${mapParams.lng}&output=embed`;

    return (
      <div style={{
        position: 'fixed',
        top: 0, left: 0, right: 0, bottom: 0,
        zIndex: 10000,
        background: 'rgba(0,0,0,0.85)',
        backdropFilter: 'blur(10px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '2rem'
      }}>
        <motion.div
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          style={{
            width: '90%',
            maxWidth: '1200px',
            height: '80vh',
            background: 'var(--card-bg)',
            borderRadius: '32px',
            border: '1px solid var(--border-color)',
            overflow: 'hidden',
            display: 'flex',
            flexDirection: 'column',
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)'
          }}
        >
          <div style={{ padding: '1.5rem 2rem', borderBottom: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h2 style={{ margin: 0, fontSize: '1.5rem', color: 'var(--text-primary)' }}>GEO-FORENSIC LOCATOR</h2>
              <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Live Intelligence Mapping: {mapParams.title}</p>
            </div>
            <button
              onClick={() => setMapParams({ ...mapParams, isVisible: false })}
              style={{
                background: 'var(--error)',
                color: 'white',
                border: 'none',
                borderRadius: '12px',
                padding: '8px 16px',
                fontWeight: 800,
                cursor: 'pointer'
              }}
            >
              CLOSE SIGNAL
            </button>
          </div>
          <div style={{ flex: 1, background: '#000' }}>
            <iframe
              title="Forensic Location Map"
              width="100%"
              height="100%"
              style={{ border: 0, filter: darkMode ? 'invert(90%) hue-rotate(180deg) contrast(1.2)' : 'none' }}
              loading="lazy"
              allowFullScreen
              referrerPolicy="no-referrer-when-downgrade"
              src={searchMapUrl}
            ></iframe>
          </div>
          <div style={{ padding: '1rem 2rem', background: 'var(--card-hover)', fontSize: '0.8rem', fontWeight: 700, display: 'flex', gap: '2rem' }}>
            <span style={{ color: 'var(--primary-color)' }}>LATITUDE: {mapParams.lat}</span>
            <span style={{ color: 'var(--primary-color)' }}>LONGITUDE: {mapParams.lng}</span>
            <span style={{ color: 'var(--success)' }}>STATUS: LIVE LINK SECURED</span>
          </div>
        </motion.div>
      </div>
    );
  };

  return (
    <div style={{ minHeight: '100vh', padding: '2rem', position: 'relative', color: textColor }}>
      {/* Animated Background */}
      <div style={backgroundStyle} />
      <style>
        {`
           @keyframes floatDots {
               0% { background-position: 0 0; }
               100% { background-position: 1000px 1000px; }
           }
           .report-card-modern:hover {
             border-color: ${accentColor} !important;
             box-shadow: 0 0 20px ${darkMode ? 'rgba(6, 182, 212, 0.2)' : 'rgba(6, 182, 212, 0.1)'} !important;
           }
        `}
      </style>

      {/* Forensic Archive Header */}
      <motion.div
        initial={{ opacity: 0, y: -30 }}
        animate={{ opacity: 1, y: 0 }}
        style={{ maxWidth: '1400px', margin: '0 auto 3rem' }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2.5rem' }}>
          <div>
            <h1 style={{
              fontSize: '3.5rem',
              fontWeight: 900,
              color: textColor,
              marginBottom: '0.75rem',
              letterSpacing: '-0.02em',
              textShadow: darkMode ? '0 0 40px rgba(6, 182, 212, 0.3)' : 'none'
            }}>
              FORENSIC <span style={{ background: 'linear-gradient(135deg, #06B6D4 0%, #6366F1 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>ARCHIVE</span>
            </h1>
            <p style={{ color: mutedColor, fontSize: '1.25rem', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '12px', opacity: 0.8 }}>
              <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#10B981', boxShadow: '0 0 15px #10B981' }}></div>
              Secure intelligence repository for authorized digital provenance tracking
            </p>
          </div>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <div
              onClick={handleExportAll}
              style={{
                padding: '1.25rem 2rem',
                background: 'rgba(6, 182, 212, 0.1)',
                borderRadius: '24px',
                border: `1px solid rgba(6, 182, 212, 0.2)`,
                backdropFilter: 'blur(10px)',
                textAlign: 'right',
                cursor: 'pointer',
                transition: 'all 0.3s'
              }}
              className="hover-highlight"
            >
              <p style={{ margin: 0, fontSize: '0.7rem', fontWeight: 800, color: 'var(--primary-color)', textTransform: 'uppercase', letterSpacing: '0.1em' }}>Data Integrity</p>
              <p style={{ margin: 0, fontSize: '1.3rem', fontWeight: 800, color: textColor }}>JSON BULK EXPORT</p>
            </div>
          </div>
        </div>

        {/* Global Intelligence Stats */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '1.5rem',
          marginBottom: '3rem'
        }}>
          {[
            { label: 'TOTAL_REPORTS', value: safeReports.length, color: '#6366F1', icon: <Description /> },
            { label: 'TOTAL_SCANS', value: safeScans.length, color: '#06B6D4', icon: <Visibility /> },
            { label: 'FORENSIC_ARCHIVE', value: safeScans.filter(s => (s.status || '').toUpperCase().includes('AUTHENTIC') || (s.status || '').toUpperCase().includes('ARCHIVE')).length, color: '#10B981', icon: <Shield /> },
            { label: 'RECENT_SCANS', value: recentScansCount, color: '#F59E0B', icon: <Schedule /> }
          ].map((stat, i) => (
            <motion.div
              key={i}
              whileHover={{ y: -5 }}
              style={{
                background: darkMode ? 'rgba(255,255,255,0.03)' : '#FFFFFF',
                borderRadius: '24px',
                padding: '1.75rem',
                border: `1px solid ${borderColor}`,
                boxShadow: 'var(--shadow-sm)',
                display: 'flex',
                alignItems: 'center',
                gap: '1.5rem',
                position: 'relative',
                overflow: 'hidden'
              }}
            >
              <div style={{
                background: `${stat.color}15`,
                color: stat.color,
                padding: '1rem',
                borderRadius: '16px',
                display: 'flex'
              }}>
                {React.cloneElement(stat.icon, { style: { fontSize: '1.75rem' } })}
              </div>
              <div>
                <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 800, color: mutedColor, textTransform: 'uppercase', letterSpacing: '0.05em' }}>{stat.label}</p>
                <p style={{ margin: 0, fontSize: '2rem', fontWeight: 900, color: textColor }}>{stat.value}</p>
              </div>
              <div style={{
                position: 'absolute',
                right: '-10px',
                bottom: '-10px',
                fontSize: '4rem',
                opacity: 0.05,
                color: stat.color,
                fontWeight: 900
              }}>
                {stat.label.charAt(0)}
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Search & Intelligence Filters */}
      <div style={{
        maxWidth: '1400px',
        margin: '0 auto 3rem',
        display: 'flex',
        gap: '1.5rem',
        flexWrap: 'wrap',
        alignItems: 'center',
        background: darkMode ? 'rgba(255,255,255,0.02)' : 'rgba(0,0,0,0.02)',
        padding: '1.5rem',
        borderRadius: '28px',
        border: `1px solid ${borderColor}`,
        backdropFilter: 'blur(20px)'
      }}>
        <div style={{ flex: 1, minWidth: '350px', position: 'relative' }}>
          <input
            type="text"
            placeholder="Search Intelligence Archives (Name, Investigator, ID)..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              padding: '1.1rem 1.5rem 1.1rem 3.5rem',
              border: `1px solid ${borderColor}`,
              borderRadius: '18px',
              fontSize: '1rem',
              background: darkMode ? 'rgba(0,0,0,0.3)' : '#FFFFFF',
              color: textColor,
              outline: 'none',
              boxSizing: 'border-box',
              fontWeight: 600,
              boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.05)',
              transition: 'all 0.3s'
            }}
          />
          <Visibility style={{ position: 'absolute', left: '1.25rem', top: '50%', transform: 'translateY(-50%)', opacity: 0.5, color: accentColor }} />
        </div>
        <div style={{ display: 'flex', gap: '0.75rem', background: darkMode ? 'rgba(0,0,0,0.2)' : 'rgba(255,255,255,0.5)', padding: '0.5rem', borderRadius: '20px', border: `1px solid ${borderColor}` }}>
          {/* Binary verdict system: AI_GENERATED or AUTHENTIC */}
          {['all', 'archive', 'ai_generated', 'authentic'].map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              style={{
                padding: '0.75rem 2rem',
                border: 'none',
                borderRadius: '14px',
                background: filter === f ? accentColor : 'transparent',
                color: filter === f ? 'white' : mutedColor,
                fontWeight: 800,
                cursor: 'pointer',
                textTransform: 'uppercase',
                fontSize: '0.85rem',
                letterSpacing: '0.05em',
                transition: 'all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275)'
              }}
            >
              {f === 'ai_generated' ? 'AI Generated' : f === 'authentic' ? 'Authentic' : f}
            </button>
          ))}
        </div>
      </div>

      {/* Reports Grid */}
      <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
        {loading ? (
          <ReportsSkeleton />
        ) : filteredArchives.length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '1.5rem' }}>
            {filteredArchives.map((scan) => {
              const report = safeReports.find(r => r.scan_id === scan.id || r.scan === scan.id);
              const hasReport = !!report;
              const statusColors = getStatusColor(scan.status);

              // Normalize display data
              const title = scan.scan_title || scan.file_name || `Archive #${scan.id}`;
              const date = new Date(scan.created_at || scan.timestamp).toLocaleString();
              const investigator = report ? report.investigator : "Automated System";

              const handleCardClick = () => {
                if (hasReport) {
                  setSelectedReport(report);
                } else {
                  handleCreateReport(scan.id);
                }
              };

              return (
                <motion.div
                  key={scan.id}
                  id={`archive-${scan.id}`}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  style={{
                    background: glassBg,
                    borderRadius: '24px',
                    padding: '2rem',
                    boxShadow: darkMode ? '0 4px 20px rgba(0,0,0,0.2)' : '0 10px 30px rgba(0,0,0,0.05)',
                    cursor: 'pointer',
                    transition: 'all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
                    border: `1px solid ${hasReport ? 'rgba(6, 182, 212, 0.3)' : borderColor}`,
                    backdropFilter: 'blur(15px)',
                    display: 'flex',
                    flexDirection: 'column',
                    position: 'relative',
                    overflow: 'hidden'
                  }}
                  onClick={handleCardClick}
                >
                  {/* Status Indicator Bar */}
                  <div style={{
                    position: 'absolute',
                    top: 0, left: 0, right: 0,
                    height: '4px',
                    background: statusColors.text,
                    opacity: 0.6
                  }} />

                  {/* Card Content Preview Overlay */}
                  <div style={{
                    position: 'relative',
                    height: '200px',
                    borderRadius: '20px',
                    overflow: 'hidden',
                    marginBottom: '1.5rem',
                    background: darkMode ? 'rgba(0,0,0,0.4)' : '#F1F5F9',
                    border: `1px solid ${borderColor}`
                  }}>
                    {scan.file ? (
                      scan.file_type?.includes('image') ? (
                        <SecureImage
                          scanId={scan.id}
                          alt={title}
                          style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: 0.8 }}
                        />
                      ) : (
                        <div style={{
                          width: '100%',
                          height: '100%',
                          display: 'flex',
                          flexDirection: 'column',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '12px'
                        }}>
                          {scan.file_type?.includes('video') ? <Visibility style={{ fontSize: '3rem', opacity: 0.3 }} /> :
                            scan.file_type?.includes('audio') ? <Description style={{ fontSize: '3rem', opacity: 0.3 }} /> :
                              <Public style={{ fontSize: '3rem', opacity: 0.3 }} />}
                          <span style={{ fontSize: '0.75rem', fontWeight: 800, color: mutedColor }}>{scan.file_type?.toUpperCase()}</span>
                        </div>
                      )
                    ) : (
                      <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: '10px' }}>
                        <LinkIcon style={{ fontSize: '3rem', opacity: 0.2 }} />
                        <span style={{ fontSize: '0.6rem', fontWeight: 800, color: mutedColor, opacity: 0.5 }}>URL INTELLIGENCE</span>
                      </div>
                    )}

                    {/* Status Badge Over Thumbnail */}
                    <div style={{
                      position: 'absolute',
                      top: '12px',
                      right: '12px',
                      padding: '6px 14px',
                      borderRadius: '10px',
                      fontSize: '0.65rem',
                      fontWeight: 900,
                      background: statusColors.text,
                      color: 'white',
                      boxShadow: `0 4px 12px ${statusColors.text}40`
                    }}>
                      <Shield style={{ fontSize: '0.8rem' }} /> {scan.status || 'AUTHENTIC'}
                    </div>
                  </div>

                  {!hasReport && (
                    <div style={{
                      position: 'absolute',
                      top: '12px',
                      left: '12px',
                      padding: '6px 14px',
                      borderRadius: '10px',
                      fontSize: '0.6rem',
                      fontWeight: 900,
                      background: 'rgba(0,0,0,0.6)',
                      color: 'white',
                      backdropFilter: 'blur(5px)',
                      textTransform: 'uppercase'
                    }}>
                      Pending Report
                    </div>
                  )}

                  {/* Title & Info */}
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '10px' }}>
                      <h3 style={{
                        fontSize: '1.25rem',
                        fontWeight: 800,
                        color: textColor,
                        marginBottom: '0.75rem',
                        lineHeight: 1.2,
                        display: '-webkit-box',
                        WebkitLineClamp: 2,
                        WebkitBoxOrient: 'vertical',
                        overflow: 'hidden'
                      }}>
                        {title}
                      </h3>
                      <div style={{
                        fontSize: '0.6rem',
                        fontWeight: 900,
                        color: accentColor,
                        opacity: 0.6,
                        background: 'rgba(6, 182, 212, 0.1)',
                        padding: '2px 8px',
                        borderRadius: '6px',
                        border: '1px solid rgba(6, 182, 212, 0.2)'
                      }}>
                        ID: {scan.id}
                      </div>
                    </div>

                    <div style={{ display: 'flex', gap: '1.25rem', marginBottom: '1.5rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: mutedColor, fontSize: '0.8rem' }}>
                        <Schedule style={{ fontSize: '1rem', color: accentColor }} />
                        <span>{date}</span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: mutedColor, fontSize: '0.8rem' }}>
                        <Person style={{ fontSize: '1rem', color: accentColor }} />
                        <span>{investigator}</span>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div style={{ marginTop: 'auto' }}>
                    {/* Map Signal Link - Check both new GPS fields and legacy metadata */}
                    {(scan.gps_latitude || scan.gps_longitude ||
                      scan.metadata?.GPSLatitude || scan.metadata?.gps_latitude ||
                      report?.metadata?.GPSLatitude || report?.metadata?.gps_latitude) && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            // Priority 1: New GPS fields from database
                            let lat = scan.gps_latitude || report?.gps_latitude;
                            let lng = scan.gps_longitude || report?.gps_longitude;

                            // Priority 2: Legacy metadata GPS
                            if (!lat || !lng) {
                              lat = scan.metadata?.GPSLatitude || scan.metadata?.gps_latitude ||
                                (report?.metadata?.GPSLatitude) || (report?.metadata?.gps_latitude);
                              lng = scan.metadata?.GPSLongitude || scan.metadata?.gps_longitude ||
                                (report?.metadata?.GPSLongitude) || (report?.metadata?.gps_longitude);
                            }

                            // Priority 3: IP Geolocation
                            if (!lat || !lng) {
                              const ipGeo = scan.ip_geolocation || report?.ip_geolocation;
                              if (ipGeo && typeof ipGeo === 'object') {
                                lat = ipGeo.latitude;
                                lng = ipGeo.longitude;
                              }
                            }

                            if (lat && lng) {
                              const locationInfo = scan.location_address || report?.location_address || title;
                              setMapParams({
                                isVisible: true,
                                lat: parseFloat(lat),
                                lng: parseFloat(lng),
                                title: `${title} - ${locationInfo}`
                              });
                            }
                          }}
                          style={{
                            width: '100%',
                            padding: '1rem',
                            background: 'rgba(6, 182, 212, 0.1)',
                            color: 'var(--primary-color)',
                            border: '1px solid rgba(6, 182, 212, 0.4)',
                            borderRadius: '16px',
                            fontWeight: 900,
                            fontSize: '0.85rem',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '10px',
                            marginBottom: '1rem',
                            transition: 'all 0.3s',
                            letterSpacing: '0.1em'
                          }}
                          className="glow-on-hover"
                        >
                          <LocationOn /> VIEW LOCATION
                          {scan.location_city && <span style={{ fontSize: '0.7rem', opacity: 0.7 }}>• {scan.location_city}, {scan.location_country}</span>}
                        </button>
                      )}

                    {/* Primary Action: View or Generate */}
                    <button
                      disabled={generatingReport === scan.id}
                      onClick={(e) => {
                        e.stopPropagation();
                        if (hasReport) setSelectedReport(report);
                        else handleCreateReport(scan.id);
                      }}
                      style={{
                        width: '100%',
                        padding: '1.1rem',
                        background: hasReport ? 'var(--primary-color)' : 'linear-gradient(135deg, #06B6D4 0%, #6366F1 100%)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '16px',
                        fontWeight: 800,
                        fontSize: '0.9rem',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '10px',
                        marginBottom: '1rem',
                        boxShadow: `0 10px 20px ${hasReport ? accentColor : '#06B6D4'}30`,
                        transition: 'all 0.3s',
                        filter: generatingReport === scan.id ? 'grayscale(0.5)' : 'none'
                      }}
                    >
                      {generatingReport === scan.id ? (
                        <>GENERAING_REPORT...</>
                      ) : hasReport ? (
                        <><Shield /> FORENSIC ARCHIVE</>
                      ) : (
                        <><Save /> CREATE_FORENSIC_REPORT</>
                      )}
                    </button>

                    {/* Secondary Export Actions - Only if report exists */}
                    <div style={{
                      display: 'grid',
                      gridTemplateColumns: '1fr 1fr 1fr',
                      gap: '0.75rem',
                      opacity: hasReport ? 1 : 0.3,
                      pointerEvents: hasReport ? 'auto' : 'none'
                    }}>
                      <button
                        onClick={(e) => { e.stopPropagation(); handlePrintReport(report); }}
                        style={{
                          padding: '0.75rem',
                          background: darkMode ? 'rgba(239, 68, 68, 0.1)' : '#FEF2F2',
                          color: '#EF4444',
                          border: '1px solid rgba(239, 68, 68, 0.2)',
                          borderRadius: '12px',
                          fontWeight: 700,
                          fontSize: '0.75rem',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '6px'
                        }}
                      >
                        <GetApp style={{ fontSize: '1rem' }} /> PDF
                      </button>

                      <button
                        onClick={(e) => { e.stopPropagation(); handleExportCSV(report); }}
                        style={{
                          padding: '0.75rem',
                          background: darkMode ? 'rgba(16, 185, 129, 0.1)' : '#ECFDF5',
                          color: '#10B981',
                          border: '1px solid rgba(16, 185, 129, 0.2)',
                          borderRadius: '12px',
                          fontWeight: 700,
                          fontSize: '0.75rem',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '6px'
                        }}
                      >
                        <GetApp style={{ fontSize: '1rem' }} /> CSV
                      </button>

                      <button
                        onClick={(e) => { e.stopPropagation(); handleExportJSON(report || scan); }}
                        style={{
                          padding: '0.75rem',
                          background: darkMode ? 'rgba(59, 130, 246, 0.1)' : '#EFF6FF',
                          color: '#3B82F6',
                          border: '1px solid rgba(59, 130, 246, 0.2)',
                          borderRadius: '12px',
                          fontWeight: 700,
                          fontSize: '0.75rem',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '6px'
                        }}
                      >
                        <GetApp style={{ fontSize: '1rem' }} /> JSON
                      </button>
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        ) : (
          <EmptyState
            title="Archives Empty"
            description="The intelligence vault is currently empty. Run a content scan to start building your forensic repository."
            actionText="Initiate New Scan"
            onAction={() => { navigate('/scan'); }}
          />
        )}
      </div>

      {/* Modal */}
      {
        selectedReport && (
          <div
            style={{
              position: 'fixed',
              top: 0, left: 0, right: 0, bottom: 0,
              background: 'rgba(0,0,0,0.7)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              zIndex: 2000,
              padding: '2rem',
              backdropFilter: 'blur(8px)'
            }}
            onClick={() => setSelectedReport(null)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              style={{
                background: darkMode ? '#0F172A' : 'white',
                borderRadius: '32px',
                padding: '3rem',
                maxWidth: '800px',
                width: '100%',
                maxHeight: '85vh',
                overflowY: 'auto',
                boxShadow: '0 25px 50px rgba(0,0,0,0.5)',
                border: `1px solid ${borderColor}`,
                position: 'relative'
              }}
              onClick={(e) => e.stopPropagation()}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2.5rem' }}>
                <div>
                  <h2 style={{ fontSize: '2rem', fontWeight: 800, color: textColor, margin: 0 }}>{selectedReport.name}</h2>
                  <p style={{ color: 'var(--primary-color)', fontWeight: 700, margin: '0.5rem 0 0', fontSize: '0.85rem' }}>Authorized Forensic Certificate</p>
                </div>
                <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <button
                    onClick={() => handleShareReport(selectedReport)}
                    style={{
                      background: `var(--primary-faded)`,
                      border: 'none',
                      borderRadius: '50%',
                      width: '44px',
                      height: '44px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'var(--primary-color)'
                    }}
                    title="Share Report"
                  >
                    <Share style={{ fontSize: '1.3rem' }} />
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setShowLinkModal(true);
                    }}
                    style={{
                      background: darkMode ? 'rgba(56, 189, 248, 0.1)' : '#EFF6FF',
                      border: 'none',
                      borderRadius: '50%',
                      width: '44px',
                      height: '44px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#38BDF8',
                      transition: 'all 0.2s'
                    }}
                    title="Anchor to Case"
                  >
                    <LinkIcon style={{ fontSize: '1.3rem' }} />
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handlePrintReport(selectedReport);
                    }}
                    style={{
                      background: darkMode ? 'rgba(255, 255, 255, 0.1)' : '#F1F5F9',
                      border: 'none',
                      borderRadius: '50%',
                      width: '44px',
                      height: '44px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: textColor,
                      transition: 'all 0.2s'
                    }}
                    title="Print Report"
                  >
                    <Print style={{ fontSize: '1.3rem' }} />
                  </button>
                  <div style={{ width: '1px', height: '24px', background: borderColor, margin: '0 8px' }}></div>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleExportJSON(selectedReport); }}
                    style={{
                      background: darkMode ? 'rgba(56, 189, 248, 0.1)' : '#EFF6FF',
                      color: '#38BDF8',
                      border: 'none',
                      borderRadius: '8px',
                      padding: '6px 12px',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    JSON
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleExportCSV(selectedReport); }}
                    style={{
                      background: darkMode ? 'rgba(16, 185, 129, 0.1)' : '#ECFDF5',
                      color: '#10B981',
                      border: 'none',
                      borderRadius: '8px',
                      padding: '6px 12px',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    CSV
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handlePrintReport(selectedReport); }}
                    style={{
                      background: darkMode ? 'rgba(249, 115, 22, 0.1)' : '#FFF7ED',
                      color: '#F97316',
                      border: 'none',
                      borderRadius: '8px',
                      padding: '6px 12px',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    DOWNLOAD REPORT OF THIS CONTENT
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleGenerateTakedown(selectedReport.scan_id || selectedReport.scan); }}
                    disabled={fetchingTakedown}
                    style={{
                      background: darkMode ? 'rgba(239, 68, 68, 0.1)' : '#FEF2F2',
                      color: '#EF4444',
                      border: 'none',
                      borderRadius: '8px',
                      padding: '6px 12px',
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      cursor: 'pointer',
                      whiteSpace: 'nowrap',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px'
                    }}
                  >
                    {fetchingTakedown ? 'PROCESSING...' : 'MITIGATE (TAKEDOWN)'}
                  </button>
                  <button
                    onClick={() => {
                      setSelectedReport(null);
                      navigate('/reports', { replace: true });
                    }}
                    style={{
                      background: darkMode ? 'rgba(255,255,255,0.05)' : '#F3F4F6',
                      border: 'none',
                      borderRadius: '50%',
                      width: '44px',
                      height: '44px',
                      cursor: 'pointer',
                      fontSize: '1.5rem',
                      color: mutedColor,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}
                  >
                    ×
                  </button>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '2rem', marginBottom: '2.5rem' }}>
                <div style={{ background: darkMode ? 'rgba(255,255,255,0.02)' : '#F8FAFC', padding: '1.5rem', borderRadius: '16px' }}>
                  <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', fontWeight: 800, color: mutedColor, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Timeline Index</p>
                  <p style={{ margin: 0, color: textColor, fontSize: '1.1rem', fontWeight: 600 }}>{selectedReport.date}</p>
                </div>
                <div style={{ background: darkMode ? 'rgba(255,255,255,0.02)' : '#F8FAFC', padding: '1.5rem', borderRadius: '16px' }}>
                  <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', fontWeight: 700, color: mutedColor }}>Lead Investigator</p>
                  <p style={{ margin: 0, color: textColor, fontSize: '1.1rem', fontWeight: 600 }}>{selectedReport.investigator}</p>
                </div>
                <div style={{ background: darkMode ? 'rgba(255,255,255,0.02)' : '#F8FAFC', padding: '1.5rem', borderRadius: '16px' }}>
                  <p style={{ margin: '0 0 0.5rem', fontSize: '0.75rem', fontWeight: 800, color: '#38BDF8', textTransform: 'uppercase' }}>Dossier ID</p>
                  <p style={{ margin: 0, color: textColor, fontSize: '1.1rem', fontWeight: 700 }}>{selectedReport.dossier?.dossier_id || 'N/A'}</p>
                </div>
              </div>

              {/* Forensic Doctrine Guardrail */}
              <div style={{
                margin: '0 0 2rem',
                padding: '12px 20px',
                background: 'rgba(59, 130, 246, 0.05)',
                borderRadius: '16px',
                border: '1px dashed rgba(59, 130, 246, 0.3)',
                fontSize: '0.8rem',
                color: mutedColor,
                fontStyle: 'italic',
                display: 'flex',
                alignItems: 'center',
                gap: '12px'
              }}>
                <Shield style={{ fontSize: '18px', color: '#3B82F6' }} />
                <span>DCATS DOCTRINE: User knowledge or capture intent is explicitly excluded from forensic evaluation.</span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '3rem' }}>

                {/* OSINT / Metadata View */}
                <div style={{ borderLeft: `3px solid var(--primary-color)`, paddingLeft: '1.5rem' }}>
                  <h3 style={{ margin: '0 0 1rem', fontSize: '1.1rem', fontWeight: 700, color: textColor, display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Public sx={{ fontSize: 20 }} /> Intelligence Traces
                  </h3>
                  <div style={{
                    background: darkMode ? 'rgba(56, 189, 248, 0.05)' : '#F0F9FF',
                    padding: '1.2rem',
                    borderRadius: '12px',
                    border: '1px solid rgba(56, 189, 248, 0.2)',
                    marginBottom: '1rem'
                  }}>
                    <p style={{ margin: '0 0 4px', fontSize: '0.7rem', fontWeight: 800, color: '#38BDF8', textTransform: 'uppercase' }}>Identified Source Origin</p>
                    <p style={{ margin: 0, fontSize: '1rem', fontWeight: 700, color: textColor }}>
                      {selectedReport.tracing?.origin || 'Unknown Repository'}
                    </p>
                  </div>

                  {/* Subject Attribution (Sharer Identity) */}
                  {selectedReport.dossier?.subject_attribution && (
                    <div style={{
                      background: darkMode ? 'rgba(16, 185, 129, 0.05)' : '#ECFDF5',
                      padding: '1.2rem',
                      borderRadius: '12px',
                      border: '1px solid rgba(16, 185, 129, 0.2)',
                      marginBottom: '1rem'
                    }}>
                      <p style={{ margin: '0 0 4px', fontSize: '0.7rem', fontWeight: 800, color: '#10B981', textTransform: 'uppercase' }}>Subject Attribution (Sharer Identity)</p>
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '8px' }}>
                        <div>
                          <p style={{ margin: 0, fontSize: '0.65rem', fontWeight: 700, opacity: 0.6 }}>Identity / Name</p>
                          <p style={{ margin: 0, fontSize: '0.9rem', fontWeight: 700, color: textColor }}>{selectedReport.dossier.subject_attribution.name}</p>
                        </div>
                        <div>
                          <p style={{ margin: 0, fontSize: '0.65rem', fontWeight: 700, opacity: 0.6 }}>Reported Address / Locale</p>
                          <p style={{ margin: 0, fontSize: '0.9rem', fontWeight: 700, color: textColor }}>{selectedReport.dossier.subject_attribution.address}</p>
                        </div>
                      </div>
                      <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid rgba(16, 185, 129, 0.1)' }}>
                        <p style={{ margin: 0, fontSize: '0.65rem', fontWeight: 700, opacity: 0.6 }}>Transit Node (Sharer Info)</p>
                        <p style={{ margin: 0, fontSize: '0.85rem', fontWeight: 600, color: textColor }}>{selectedReport.dossier.subject_attribution.source_node}</p>
                      </div>
                    </div>
                  )}

                  <div style={{
                    background: darkMode ? 'rgba(0,0,0,0.2)' : '#F8FAFC',
                    padding: '1.2rem',
                    borderRadius: '12px',
                    border: `1px solid ${borderColor}`,
                    maxHeight: '400px',
                    overflowY: 'auto'
                  }}>
                    {/* Interactive GPS Map Integration */}
                    {(() => {
                      const lat = selectedReport.metadata?.GPS?.GPSLatitude || selectedReport.metadata?.exif?.gps_latitude;
                      const lng = selectedReport.metadata?.GPS?.GPSLongitude || selectedReport.metadata?.exif?.gps_longitude;
                      if (lat && lng) {
                        return <GPSMapView lat={lat} lng={lng} />;
                      }
                      return null;
                    })()}

                    {/* Wayback Snapshots Gallery */}
                    {selectedReport.osint?.wayback_snapshots && (
                      <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(56, 189, 248, 0.05)', borderRadius: '12px', border: '1px solid rgba(56, 189, 248, 0.2)' }}>
                        <p style={{ margin: '0 0 10px', fontSize: '0.75rem', fontWeight: 800, color: '#38BDF8', textTransform: 'uppercase' }}>Historical Snapshots (Wayback Machine)</p>
                        <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '8px' }}>
                          {selectedReport.osint.wayback_snapshots.map((snap, i) => (
                            <a key={i} href={snap.url} target="_blank" rel="noopener noreferrer" style={{ padding: '6px 12px', background: darkMode ? 'rgba(255,255,255,0.05)' : '#FFFFFF', borderRadius: '8px', fontSize: '0.7rem', color: textColor, textDecoration: 'none', border: `1px solid ${borderColor}`, whiteSpace: 'nowrap' }}>
                              {new Date(snap.timestamp).toLocaleDateString()}
                            </a>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* SSL and Writing Style Details */}
                    {((selectedReport.osint && Object.keys(selectedReport.osint).length > 0) || (selectedReport.metadata && Object.keys(selectedReport.metadata).length > 0) || (selectedReport.scan_metadata && Object.keys(selectedReport.scan_metadata).length > 0)) ? (
                      <div style={{ marginTop: '1rem' }}>
                        {/* COMPREHENSIVE FILE METADATA SECTION */}
                        <div style={{
                          background: darkMode ? 'rgba(255,255,255,0.02)' : '#F8FAFC',
                          borderRadius: '24px',
                          padding: '2rem',
                          marginBottom: '2rem',
                          border: `1px solid ${borderColor}`,
                        }}>
                          <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: accentColor, marginTop: 0, marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Info sx={{ fontSize: '1.5rem' }} /> File METADATA
                          </h3>

                          <MetadataTable
                            metadata={selectedReport.scan_metadata || selectedReport.metadata || selectedReport.osint}
                            title="COMPREHENSIVE_FORENSIC_METADATA"
                            icon={<TableChart />}
                            color={accentColor}
                          />
                        </div>

                        {!selectedReport.scan_metadata && <RenderForensicData data={selectedReport.osint || selectedReport.metadata} />}
                      </div>
                    ) : selectedReport.tracing?.origin_platform ? (
                      <div style={{ background: 'rgba(6, 182, 212, 0.05)', padding: '1rem', borderRadius: '12px', border: '1px solid rgba(6, 182, 212, 0.2)' }}>
                        <p style={{ margin: 0, fontSize: '0.85rem', fontWeight: 800, color: '#06B6D4' }}>CORE_PLATFORM_ARTIFACT_DETECTED</p>
                        <p style={{ margin: '8px 0 0', fontSize: '0.8rem', color: textColor, lineHeight: 1.5 }}>
                          No embedded EXIF metadata found. Intelligence markers indicate origin via <strong>{selectedReport.tracing.origin_platform}</strong>.
                          Forensic markers suggest this is a typical platform-compressed asset.
                        </p>
                      </div>
                    ) : (
                      <div style={{ textAlign: 'center', padding: '2rem', opacity: 0.5 }}>
                        <p style={{ fontSize: '0.8rem', margin: 0 }}>No forensic traces detected for this archive.</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* AI Results View */}
                <div style={{ borderLeft: `3px solid #8B5CF6`, paddingLeft: '1.5rem' }}>
                  <h3 style={{ margin: '0 0 1rem', fontSize: '1.1rem', fontWeight: 700, color: textColor, display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Shield sx={{ fontSize: 20 }} /> Neural Analysis
                  </h3>
                  <div style={{
                    background: darkMode ? 'rgba(139, 92, 246, 0.05)' : '#F5F3FF',
                    padding: '1.2rem',
                    borderRadius: '12px',
                    border: '1px solid rgba(139, 92, 246, 0.1)'
                  }}>
                    <div style={{ marginBottom: '1.5rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                        <span style={{ fontSize: '0.75rem', fontWeight: 700, opacity: 0.6 }}>AI Confidence</span>
                        <span style={{ fontSize: '1rem', fontWeight: 800, color: '#8B5CF6' }}>{((selectedReport.aiResults?.score || 0)).toFixed(1)}%</span>
                      </div>
                      <div style={{ height: '6px', background: 'rgba(0,0,0,0.1)', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{
                          width: `${(selectedReport.aiResults?.score || 0)}%`,
                          height: '100%',
                          background: '#8B5CF6',
                          boxShadow: '0 0 10px rgba(139, 92, 246, 0.5)'
                        }}></div>
                      </div>
                    </div>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#EF4444', marginBottom: '8px' }}>Identified Indicators:</div>

                    {/* Contextual Assessment Note */}
                    {selectedReport.aiResults?.contextual_assessment?.note && (
                      <div style={{
                        marginBottom: '1rem',
                        padding: '0.75rem',
                        background: 'rgba(56, 189, 248, 0.1)',
                        borderRadius: '8px',
                        border: '1px solid rgba(56, 189, 248, 0.2)',
                        fontSize: '0.75rem',
                        color: textColor,
                        fontStyle: 'italic'
                      }}>
                        <span style={{ fontWeight: 800, color: '#38BDF8', display: 'block', marginBottom: '4px', textTransform: 'uppercase' }}>
                          Forensic Context: {selectedReport.aiResults.contextual_assessment.likely_capture_type}
                        </span>
                        {selectedReport.aiResults.contextual_assessment.note}
                      </div>
                    )}

                    {/* Specialized External API results display */}
                    {selectedReport.aiResults?.external_data && (
                      <div style={{
                        marginBottom: '1rem',
                        padding: '1rem',
                        background: darkMode ? 'rgba(255,255,255,0.03)' : 'white',
                        borderRadius: '12px',
                        border: `1px solid ${borderColor}`
                      }}>
                        <div style={{ marginBottom: '8px' }}>
                          <div style={{ fontSize: '0.8rem', fontWeight: 800, color: textColor }}>GenAI (Ai detection)</div>
                          <div style={{ fontSize: '1.2rem', fontWeight: 900, color: '#8B5CF6' }}>
                            {Math.round(selectedReport.aiResults.external_data.genai * 100)}%
                          </div>
                        </div>
                        {selectedReport.aiResults.external_data.deepfake !== undefined && (
                          <div>
                            <div style={{ fontSize: '0.8rem', fontWeight: 800, color: textColor }}>Face manipulation</div>
                            <div style={{ fontSize: '1.2rem', fontWeight: 900, color: '#EF4444' }}>
                              {Math.round(selectedReport.aiResults.external_data.deepfake * 100)}%
                            </div>
                          </div>
                        )}
                        {selectedReport.aiResults.external_data.voice_ai !== undefined && (
                          <div>
                            <div style={{ fontSize: '0.8rem', fontWeight: 800, color: textColor }}>GenAI Music/Voice</div>
                            <div style={{ fontSize: '1.2rem', fontWeight: 900, color: '#10B981' }}>
                              {Math.round(selectedReport.aiResults.external_data.voice_ai * 100)}%
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    <ul style={{ paddingLeft: '1.2rem', margin: 0, fontSize: '0.85rem' }}>
                      {(selectedReport.aiResults?.indicators || [])
                        .filter(ind => !['GenAI (Ai detection)', 'Face manipulation'].some(x => ind.includes(x) || /^\d+%$/.test(ind)))
                        .map((ind, i) => (
                          <li key={i} style={{ marginBottom: '4px', color: 'var(--text-primary)' }}>{ind}</li>
                        ))
                      }
                      {(!selectedReport.aiResults?.indicators || selectedReport.aiResults.indicators.length === 0) && !selectedReport.aiResults?.external_data && (
                        <li style={{ color: '#10B981' }}>No manipulation indicators detected based on forensic signature analysis.</li>
                      )}
                    </ul>

                    {/* ELA Metric Display */}
                    {selectedReport.aiResults?.ela_metrics && (
                      <div style={{ marginTop: '1.5rem', paddingTop: '1rem', borderTop: '1px dashed rgba(139, 92, 246, 0.3)' }}>
                        <p style={{ fontSize: '0.75rem', fontWeight: 800, color: '#8B5CF6', marginBottom: '8px', textTransform: 'uppercase' }}>ELA Forensic Analysis (Noise Levels)</p>
                        <div style={{ display: 'flex', gap: '2rem' }}>
                          <div>
                            <span style={{ fontSize: '0.7rem', color: mutedColor }}>Average Diff: </span>
                            <span style={{ fontWeight: 700, fontFamily: 'monospace', color: textColor }}>{selectedReport.aiResults.ela_metrics.average_difference}</span>
                          </div>
                          <div>
                            <span style={{ fontSize: '0.7rem', color: mutedColor }}>Max Diff: </span>
                            <span style={{ fontWeight: 700, fontFamily: 'monospace', color: textColor }}>{selectedReport.aiResults.ela_metrics.max_difference}</span>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Signal Analysis Display */}
                    {selectedReport.aiResults?.signal_analysis && (
                      <div style={{ marginTop: '1.5rem', paddingTop: '1rem', borderTop: '1px dashed rgba(139, 92, 246, 0.3)' }}>
                        <p style={{ fontSize: '0.75rem', fontWeight: 800, color: '#8B5CF6', marginBottom: '8px', textTransform: 'uppercase' }}>AI Signal Analysis (Artifacts & Noise)</p>

                        {selectedReport.aiResults.signal_analysis.noise_details && (
                          <div style={{ marginBottom: '0.8rem' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: mutedColor }}>
                              <span>Signal Entropy:</span>
                              <span style={{ color: selectedReport.aiResults.signal_analysis.noise_details.entropy < 7 ? '#EF4444' : '#10B981', fontWeight: 700 }}>{selectedReport.aiResults.signal_analysis.noise_details.entropy}</span>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: mutedColor }}>
                              <span>Noise Estimation:</span>
                              <span style={{ fontWeight: 700 }}>{selectedReport.aiResults.signal_analysis.noise_details.noise_estimate}</span>
                            </div>
                          </div>
                        )}

                        {selectedReport.aiResults.signal_analysis.artifact_details && (
                          <div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: mutedColor }}>
                              <span>Edge Artifact Score:</span>
                              <span style={{ color: selectedReport.aiResults.signal_analysis.artifact_details.edge_artifact_score < 10 ? '#EF4444' : '#10B981', fontWeight: 700 }}>{selectedReport.aiResults.signal_analysis.artifact_details.edge_artifact_score}</span>
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>

                {/* Forensic Transparency (PPO-1.0 Compliance) */}
                {(selectedReport.evidence_basis || selectedReport.authenticity_blockers) && (
                  <div style={{
                    marginTop: '1.5rem',
                    padding: '1.2rem',
                    background: 'rgba(15, 23, 42, 0.3)',
                    borderRadius: '16px',
                    border: '1px solid rgba(6, 182, 212, 0.2)'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                      <span style={{ fontSize: '0.75rem', fontWeight: 900, color: '#06B6D4' }}>FORENSIC BASIS</span>
                      <span style={{ fontSize: '0.6rem', opacity: 0.6 }}>DOCTRINE: {selectedReport.evidence_basis?.forensic_doctrine || 'PPO-1.0'}</span>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                      {/* Positive Evidence */}
                      <div>
                        <p style={{ margin: '0 0 6px', fontSize: '0.65rem', fontWeight: 800, color: 'var(--text-secondary)' }}>POSITIVE PROOF</p>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                          {selectedReport.evidence_basis?.positive_signals?.length > 0 ? (
                            selectedReport.evidence_basis.positive_signals.map((sig, i) => (
                              <span key={i} style={{ padding: '2px 8px', borderRadius: '4px', background: 'rgba(6, 182, 212, 0.1)', border: '1px solid rgba(6, 182, 212, 0.2)', fontSize: '0.65rem', fontWeight: 700, color: '#06B6D4' }}>{sig}</span>
                            ))
                          ) : <span style={{ fontSize: '0.7rem', opacity: 0.5, fontStyle: 'italic' }}>None detected.</span>}
                        </div>
                      </div>

                      {/* Blockers */}
                      <div>
                        <p style={{ margin: '0 0 6px', fontSize: '0.65rem', fontWeight: 800, color: '#F472B6' }}>AUTHENTICITY BLOCKERS</p>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                          {(selectedReport.evidence_basis?.authenticity_blockers || selectedReport.authenticity_blockers)?.length > 0 ? (
                            (selectedReport.evidence_basis?.authenticity_blockers || selectedReport.authenticity_blockers).map((blocker, i) => (
                              <span key={i} style={{ padding: '2px 8px', borderRadius: '4px', background: 'rgba(244, 114, 182, 0.1)', border: '1px solid rgba(244, 114, 182, 0.2)', fontSize: '0.65rem', fontWeight: 700, color: '#F472B6' }}>{blocker}</span>
                            ))
                          ) : <span style={{ fontSize: '0.7rem', color: '#10B981', fontWeight: 700 }}>NONE</span>}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Social Intelligence View */}
                {selectedReport.propagation_data && (
                  <div style={{ gridColumn: '1 / -1', borderLeft: `3px solid #F59E0B`, paddingLeft: '1.5rem', marginTop: '1rem' }}>
                    <h3 style={{ margin: '0 0 1rem', fontSize: '1.1rem', fontWeight: 700, color: textColor, display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <Share sx={{ fontSize: 20 }} /> Social Intelligence & Amplification
                    </h3>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem' }}>
                      <div style={{ background: darkMode ? 'rgba(0,0,0,0.2)' : '#FFFBEB', padding: '1.2rem', borderRadius: '12px', border: '1px solid rgba(245, 158, 11, 0.2)' }}>
                        <p style={{ fontSize: '0.75rem', fontWeight: 800, color: '#D97706', marginBottom: '1rem', textTransform: 'uppercase' }}>Coordinated Amplification Analysis</p>
                        {selectedReport.propagation_data.amplification_analysis && (
                          <>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                              <span style={{ fontSize: '0.85rem', color: textColor }}>CIB Probability:</span>
                              <span style={{ fontWeight: 900, color: selectedReport.propagation_data.amplification_analysis.cib_score > 0.5 ? '#EF4444' : '#10B981' }}>
                                {(selectedReport.propagation_data.amplification_analysis.cib_score * 100).toFixed(0)}%
                              </span>
                            </div>
                            <ul style={{ paddingLeft: '1.2rem', margin: 0, fontSize: '0.75rem', opacity: 0.8 }}>
                              {(selectedReport.propagation_data.amplification_analysis.markers || []).map((m, i) => (
                                <li key={i} style={{ marginBottom: '4px' }}>{m}</li>
                              ))}
                              {selectedReport.propagation_data.amplification_analysis.markers.length === 0 && (
                                <li>No coordinated patterns detected.</li>
                              )}
                            </ul>
                          </>
                        )}
                      </div>

                      <div style={{ background: darkMode ? 'rgba(0,0,0,0.2)' : '#F8FAFC', padding: '1.2rem', borderRadius: '12px', border: `1px solid ${borderColor}` }}>
                        <p style={{ fontSize: '0.75rem', fontWeight: 800, color: mutedColor, marginBottom: '1rem', textTransform: 'uppercase' }}>Influential Amplifiers</p>
                        <div style={{ maxHeight: '150px', overflowY: 'auto' }}>
                          {(selectedReport.propagation_data.influential_amplifiers || []).map((inf, i) => (
                            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px', padding: '6px 10px', background: darkMode ? 'rgba(255,255,255,0.03)' : '#FFFFFF', borderRadius: '6px' }}>
                              <div>
                                <p style={{ margin: 0, fontSize: '0.8rem', fontWeight: 700 }}>@{inf.account}</p>
                                <p style={{ margin: 0, fontSize: '0.65rem', color: mutedColor }}>{inf.role}</p>
                              </div>
                              <span style={{ fontSize: '0.6rem', padding: '2px 6px', borderRadius: '4px', background: 'var(--primary-faded)', color: 'var(--primary-color)', fontWeight: 700 }}>{inf.platform}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                )}


              </div>



              <div style={{ marginTop: '3rem', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                <button
                  onClick={() => handleExportForensicReport(selectedReport.id)}
                  style={{ flex: 2, padding: '1.2rem', background: 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)', color: 'white', border: 'none', borderRadius: '16px', fontWeight: 800, cursor: 'pointer', letterSpacing: '0.05em', textAlign: 'center', boxShadow: '0 4px 15px rgba(6, 182, 212, 0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px' }}
                >
                  <Shield sx={{ fontSize: 20 }} /> EXPORT FORENSIC EVIDENCE (.TXT)
                </button>
                <button
                  onClick={() => handleExportCSV(selectedReport)}
                  style={{ flex: 1, padding: '1.2rem', background: 'transparent', color: '#10B981', border: `2px solid #10B981`, borderRadius: '16px', fontWeight: 800, cursor: 'pointer', letterSpacing: '0.05em', whiteSpace: 'nowrap' }}
                >
                  EXPORT CSV
                </button>
                <button
                  onClick={() => handleExportJSON(selectedReport)}
                  style={{ flex: 1, padding: '1.2rem', background: 'transparent', color: '#38BDF8', border: `2px solid #38BDF8`, borderRadius: '16px', fontWeight: 800, cursor: 'pointer', letterSpacing: '0.05em', whiteSpace: 'nowrap' }}
                >
                  EXPORT JSON
                </button>
              </div>
            </motion.div>
          </div >
        )
      }

      {/* Link to Case Modal */}
      {
        showLinkModal && (
          <div style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.8)', display: 'flex', alignItems: 'center', justifyContent: 'center',
            zIndex: 3000, backdropFilter: 'blur(10px)'
          }}>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              style={{
                background: darkMode ? '#0F172A' : 'white', borderRadius: '24px', padding: '2rem',
                maxWidth: '450px', width: '90%', border: `1px solid ${borderColor}`, color: textColor
              }}
            >
              <h3 style={{ margin: '0 0 1.5rem', fontSize: '1.25rem', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '10px' }}>
                <LinkIcon color="primary" /> Anchor Evidence
              </h3>
              <p style={{ fontSize: '0.9rem', color: mutedColor, marginBottom: '2rem' }}>
                Linking this forensic scan to an investigation cluster allows for entity correlation across evidence nodes.
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '300px', overflowY: 'auto' }}>
                {availableCases.length > 0 ? availableCases.map(c => (
                  <button
                    key={c.id}
                    onClick={() => handleAttachToCase(c.id)}
                    disabled={linking}
                    style={{
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                      padding: '1rem', borderRadius: '12px', background: darkMode ? 'rgba(255,255,255,0.03)' : '#F8FAFC',
                      border: `1px solid ${darkMode ? 'rgba(255,255,255,0.05)' : '#E2E8F0'}`,
                      cursor: 'pointer', transition: 'all 0.2s', textAlign: 'left',
                      color: textColor
                    }}
                    className="hover-highlight"
                  >
                    <div style={{ maxWidth: '80%' }}>
                      <div style={{ fontWeight: 700, fontSize: '0.9rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{c.title}</div>
                      <div style={{ fontSize: '0.75rem', color: mutedColor }}>ID: {c.id} • {c.status}</div>
                    </div>
                    <Save sx={{ fontSize: 18, opacity: 0.5 }} />
                  </button>
                )) : (
                  <div style={{ textAlign: 'center', padding: '1rem', color: mutedColor }}>
                    No active cases found. Create a case in Case Management first.
                  </div>
                )}
              </div>

              <button
                onClick={() => setShowLinkModal(false)}
                style={{
                  width: '100%', marginTop: '2rem', padding: '12px', borderRadius: '12px',
                  background: 'transparent', border: `1px solid ${borderColor}`, color: textColor,
                  fontWeight: 600, cursor: 'pointer'
                }}
              >
                Cancel
              </button>
            </motion.div>
          </div>
        )
      }
      {/* Takedown Assistant Modal */}
      {
        showTakedownModal && (
          <div style={{
            position: 'fixed',
            top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.85)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 3000,
            backdropFilter: 'blur(10px)',
            padding: '2rem'
          }}>
            <motion.div
              initial={{ y: 50, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              style={{
                background: darkMode ? 'var(--card-bg)' : 'white',
                borderRadius: '24px',
                padding: '2.5rem',
                maxWidth: '900px',
                width: '100%',
                maxHeight: '85vh',
                display: 'flex',
                flexDirection: 'column',
                border: `1px solid ${borderColor}`,
                boxShadow: '0 50px 100px -20px rgba(0,0,0,0.5)'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.5rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <Shield style={{ color: '#EF4444' }} /> TAKEDOWN ASSISTANT
                  </h2>
                  <p style={{ margin: 0, fontSize: '0.85rem', color: mutedColor }}>Automated Forensic Enforcement Draft</p>
                </div>
                <button
                  onClick={() => setShowTakedownModal(false)}
                  style={{ background: 'transparent', border: 'none', fontSize: '1.5rem', color: mutedColor, cursor: 'pointer' }}
                >
                  ×
                </button>
              </div>

              <div style={{
                flex: 1,
                overflowY: 'auto',
                background: darkMode ? 'rgba(0,0,0,0.3)' : '#F8FAFC',
                padding: '1.5rem',
                borderRadius: '16px',
                border: `1px solid ${borderColor}`,
                fontFamily: 'monospace',
                fontSize: '0.9rem',
                whiteSpace: 'pre-wrap',
                lineHeight: 1.6,
                color: textColor
              }}>
                {takedownDraft}
              </div>

              <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(takedownDraft);
                    toast.success("Draft copied to clipboard. Ready for enforcement.");
                  }}
                  style={{
                    padding: '0.75rem 1.5rem',
                    background: 'var(--primary-color)',
                    color: 'white',
                    border: 'none',
                    borderRadius: '12px',
                    fontWeight: 700,
                    cursor: 'pointer'
                  }}
                >
                  COPY DRAFT
                </button>
                <button
                  onClick={() => setShowTakedownModal(false)}
                  style={{
                    padding: '0.75rem 1.5rem',
                    background: 'transparent',
                    color: mutedColor,
                    border: `1px solid ${borderColor}`,
                    borderRadius: '12px',
                    fontWeight: 700,
                    cursor: 'pointer'
                  }}
                >
                  DISMISS
                </button>
              </div>
            </motion.div>
          </div>
        )
      }

      {/* Map Modal */}
      <MapModal />
    </div >
  );
};

export default Reports;
