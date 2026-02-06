import React, { useState, useRef, useEffect, useContext, useCallback, useMemo } from "react";
import { toast } from "react-toastify";
import { useNavigate } from "react-router-dom";
import {
  scanFileAI, scanUrlAI, getScan, updateScan, archiveScan,
  deleteScan, getMyScans, getCases, attachEvidenceToCase,
  generateReportFromScan, lookupOSINT
} from "../services/api";
import { ThemeContext } from "../context/ThemeContext";

import "../styles/pages/scan.css";
import { RotatingShield } from "../components/AnimatedIcons";
import DetailedVerdictDisplay from "../components/DetailedVerdictDisplay";
import VerdictBanner from "../components/VerdictBanner";
import { CloudUpload, Delete, PictureAsPdf, Assessment as AssessmentIcon, Link as LinkIcon, Save, Shield, AdminPanelSettings, Search, Psychology as PsychologyIcon, Info, TableChart, LocationOn } from '@mui/icons-material';


// Components
import MetadataTable from '../components/scan/MetadataTable';
import GPSMapView from '../components/GPSMapView';


// Function to refresh dashboard data
const refreshDashboardData = async () => {
  try {
    // Trigger dashboard refresh by calling its API
    const { getDashboard } = await import('../services/api');
    await getDashboard();
    console.log('🔄 Dashboard data refreshed after scan completion');
  } catch (error) {
    console.log('⚠️ Could not refresh dashboard data:', error);
  }
};


// Simplified function - trust backend AI score completely
// No frontend calculation based on filename, status, or heuristics
const calculateAIScore = (scanData) => {
  // Always use backend-provided score
  // Backend uses real forensic signals, not filename or status
  if (scanData.ai_score !== undefined && scanData.ai_score !== null) {
    return scanData.ai_score;
  }

  // If backend didn't provide a score, default to 0 (AUTHENTIC)
  // This follows PPO-2.0: absence of AI evidence = AUTHENTIC
  return 0;
};

// OptionCard Component
const OptionCard = ({ checked, onChange, title, desc, icon, color }) => (
  <div
    onClick={onChange}
    style={{
      padding: '1.5rem',
      borderRadius: '16px',
      background: checked ? `linear-gradient(135deg, ${color}15 0%, ${color}25 100%)` : 'rgba(255,255,255,0.02)',
      border: `1px solid ${checked ? color : 'var(--border-color)'}`,
      cursor: 'pointer',
      transition: 'all 0.3s',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      gap: '12px',
      textAlign: 'center'
    }}
  >
    <div style={{ fontSize: '2rem' }}>{icon}</div>
    <div>
      <p style={{ margin: 0, fontSize: '0.9rem', fontWeight: 700, color: checked ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{title}</p>
      <p style={{ margin: '4px 0 0', fontSize: '0.7rem', color: 'var(--text-secondary)' }}>{desc}</p>
    </div>
    <div style={{
      width: '14px', height: '14px', borderRadius: '50%',
      background: checked ? '#14B8A6' : 'transparent',
      border: `2px solid ${checked ? '#14B8A6' : 'var(--border-color)'}`,
      boxShadow: checked ? '0 0 10px #14B8A6' : 'none'
    }} />
  </div>

);

const UrlTypeCard = ({ type, icon, label, selected, onClick }) => (
  <div onClick={() => onClick(type)} style={{
    padding: '1rem',
    borderRadius: '12px',
    background: selected ? 'rgba(20, 184, 166, 0.2)' : 'rgba(255,255,255,0.02)',
    border: selected ? '1px solid #14B8A6' : '1px solid var(--border-color)',
    cursor: 'pointer',
    textAlign: 'center',
    transition: 'all 0.2s',
    flex: '1 1 100px',
    maxWidth: '120px'
  }}>
    <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>{icon}</div>
    <div style={{ fontSize: '0.8rem', fontWeight: 600, color: selected ? '#14B8A6' : 'var(--text-secondary)' }}>{label}</div>
  </div>
);


const Scan = () => {
  const navigate = useNavigate();
  const { darkMode } = useContext(ThemeContext);
  const accentColor = 'var(--primary-color)';

  // Scan Page Color Palette - Teal/Emerald Theme (Analysis & Investigation)
  const scanPageColors = {
    primary: '#14B8A6',      // Teal
    secondary: '#10B981',    // Emerald
    accent: '#06B6D4',       // Cyan
    highlight: '#0EA5E9',    // Sky Blue
    border: '#14B8A6',       // Teal border
    bg: 'linear-gradient(135deg, rgba(20, 184, 166, 0.1), rgba(16, 185, 129, 0.05))',
    cardBorder: '2px solid #14B8A6',
    success: '#10B981',
    error: '#EF4444',
    warning: '#F59E0B'
  };

  const [files, setFiles] = useState([]);
  const [url, setUrl] = useState("https://example.com/asset-to-scan");
  const [textContent, setTextContent] = useState("");
  const [urlScanType, setUrlScanType] = useState("auto"); // auto, image, video, audio, document, news, other
  const [scanMode, setScanMode] = useState("file");
  const [scanResult, setScanResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [batchProgress, setBatchProgress] = useState({ total: 0, current: 0 });

  const [recentScans, setRecentScans] = useState([]);
  const [generatingReport, setGeneratingReport] = useState(false);
  const [sharerName, setSharerName] = useState("");
  const [sharerLocation, setSharerLocation] = useState("");

  // Case Linking State
  const [availableCases, setAvailableCases] = useState([]);
  const [showLinkModal, setShowLinkModal] = useState(false);
  const [linking, setLinking] = useState(false);



  const [rapidInput, setRapidInput] = useState("");
  const [rapidTool, setRapidTool] = useState("whois");
  const [rapidLoading, setRapidLoading] = useState(false);
  const [rapidResult, setRapidResult] = useState(null);
  const [showFullRaw, setShowFullRaw] = useState(false);

  // Forensic Module Selection State - Enhanced with granular controls
  const [scanOptions, setScanOptions] = useState({
    metadata: true,
    aiDetection: true,
    osint: true,
    originTrace: true
  });

  // Advanced forensic controls
  const [advancedOptions, setAdvancedOptions] = useState({
    deepAnalysis: false,
    compressionDetection: true,
    noiseAnalysis: false,
    colorProfile: true,
    blockArtifacts: false,
    edgeDetection: false,
    confidenceThreshold: 0.7,
    maxScanDepth: 3
  });

  const [showAdvanced, setShowAdvanced] = useState(false);

  const dropRef = useRef(null);
  const fileInputRef = useRef(null);

  // Load Recent Scans
  const loadRecentScans = useCallback(async () => {
    try {
      const res = await getMyScans();
      setRecentScans(Array.isArray(res.data) ? res.data : (res.data?.results || []));
    } catch (err) {
      setRecentScans([]);
    }
  }, []);

  const fetchCases = useCallback(async () => {
    try {
      const res = await getCases();
      setAvailableCases(res.data || []);
    } catch (err) {
      console.error("Error fetching cases:", err);
    }
  }, []);

  useEffect(() => {
    loadRecentScans();
    fetchCases();
  }, [loadRecentScans, fetchCases]);

  const handleAnchorToCase = async (caseId) => {
    try {
      setLinking(true);
      await attachEvidenceToCase(caseId, scanResult.id);
      toast.success("Evidence anchored effectively to case cluster.");
      setShowLinkModal(false);
    } catch (err) {
      toast.error("Failed to anchor evidence.");
    } finally {
      setLinking(false);
    }
  };

  // ROBUST AUTO-SCROLL: Listens for scanResult changes
  useEffect(() => {
    if (scanResult && !loading) {
      // Use a small timeout to ensure DOM update is complete
      const timer = setTimeout(() => {
        const resultsElement = document.getElementById('scan-results');
        if (resultsElement) {
          resultsElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }, 150);
      return () => clearTimeout(timer);
    }
  }, [scanResult, loading]);


  // Helpers
  const handleDragOver = (e) => { e.preventDefault(); if (dropRef.current) dropRef.current.classList.add("drag-over"); };
  const handleDragLeave = () => { if (dropRef.current) dropRef.current.classList.remove("drag-over"); };
  const handleDrop = (e) => {
    e.preventDefault();
    if (dropRef.current) dropRef.current.classList.remove("drag-over");
    const droppedFiles = Array.from(e.dataTransfer.files);
    if (droppedFiles.length > 0) setFiles(prev => [...prev, ...droppedFiles]);
  };
  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    if (selectedFiles.length > 0) setFiles(prev => [...prev, ...selectedFiles]);
    e.target.value = null; // Reset input to allow re-selection of same file
  };
  const removeFile = (index) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };


  const toggleOption = (opt) => setScanOptions(prev => ({ ...prev, [opt]: !prev[opt] }));

  const handleSelectScan = async (id) => {
    try {
      setLoading(true);
      const res = await getScan(id);
      const data = res.data;
      // DEBUG: Log API response for metadata
      console.log("🔍 DEBUG: API Response scan_metadata:", data.scan_metadata);
      console.log("🔍 DEBUG: scan_metadata keys:", data.scan_metadata ? Object.keys(data.scan_metadata) : "null/undefined");
      setScanResult({
        id: data.id,
        name: data.scan_title || data.file_name || 'Scan ' + id,
        status: data.status,
        scan_metadata: data.scan_metadata || {},
        ai_score: data.ai_score,
        neural_confidence: data.neural_confidence || data.ai_score,
        manipulation_indicators: data.manipulation_indicators || [],
        source_attribution: data.source_attribution || {},
        sharer_name: data.sharer_name,
        sharer_location: data.sharer_location,
        result: data.result || {},
        signals: data.signals || [],
        indicators: data.indicators || [],
        classification: data.classification || null,
        forensic_indicators: data.forensic_indicators || [],
        forensic_verdict: data.forensic_verdict || null,
        contextual_attribution: data.contextual_attribution || null,
        // 🔴 FORENSIC-GRADE VERDICT FRAMEWORK - NO FRONTEND DEFAULTS
        verdict: data.tutor_verdict || data.verdict || data.status,
        color: data.tutor_color || data.verdict_color,
        reason: data.tutor_reason || data.reason,
        scenario: data.tutor_scenario || '',
        confidence: data.tutor_confidence || 0,
        platformDetected: data.detected_ai_platform,
        forensicMarkers: {
          has_bayer_pattern: data.has_bayer_pattern || false,
          has_sensor_noise: data.has_sensor_noise || false,
          has_camera_pipeline: data.has_camera_pipeline || false,
          has_diffusion_artifacts: data.has_diffusion_artifacts || false
        }
      });
      setSharerName(data.sharer_name || "");
      setSharerLocation(data.sharer_location || "");



    } catch (err) {
      toast.error("Failed to load forensic data for scan " + id);
    } finally {
      setLoading(false);
    }
  };

  const handleArchive = async (id) => {
    try {
      await archiveScan(id);
      toast.success("Dossier archived effectively in forensic repository.");
      // Refresh scan list or go back to start
      loadRecentScans();
      setScanResult(null);
    } catch (err) {
      toast.error("Failed to archive dossier.");
    }
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const id = params.get('id');
    if (id) {
      handleSelectScan(id);
      // Clean URL without refresh
      window.history.replaceState({}, '', window.location.pathname);
    }
  }, []); // Run once on mount

  // Helper function to determine if a result section should be shown
  const shouldShowSection = (sectionType) => {
    if (!scanResult) return false;
    switch (sectionType) {
      case 'metadata': return true; // Show metadata immediately when scan result is available
      case 'aiDetection': return true; // Always show AI detection analysis
      case 'osint': return !!scanResult.scan_metadata?.osint_tools_summary;
      case 'originTrace': return !!scanResult.source_attribution;
      default: return false;
    }
  };

  // Check if at least one option is selected
  const hasSelectedOptions = () => {
    return Object.values(scanOptions).some(value => value === true);
  };


  // Helper function to get metadata value from different key formats
  const getMetadataValue = (metadata, possibleKeys, defaultValue = null) => {
    if (!metadata) return defaultValue;

    // 1. Exact match (fast path)
    for (const key of possibleKeys) {
      if (metadata[key] !== undefined && metadata[key] !== null) {
        return metadata[key];
      }
    }

    // 2. Normalized Fuzzy Search (handles casing, underscores, and prefixes like "Exif.Photo.")
    const lowerPossible = possibleKeys.map(k => k.toLowerCase().replace(/[^a-z0-9]/g, ''));

    // Create a normalized map of metadata keys once for performance
    const metadataEntries = Object.entries(metadata);

    // For each possible key we are looking for...
    for (let i = 0; i < possibleKeys.length; i++) {
      const target = lowerPossible[i];

      // ...search through all metadata keys
      for (const [key, value] of metadataEntries) {
        if (value === undefined || value === null) continue;

        const normalizedKey = key.toLowerCase().replace(/[^a-z0-9]/g, '');

        // Match if normalized keys are identical OR if metadata key ends with target (prefix handling)
        // e.g. "exifphotoiso" ends with "iso" -> Match
        if (normalizedKey === target || normalizedKey.endsWith(target)) {
          return value;
        }
      }
    }

    return defaultValue;
  };

  // Helper function to safe parse JSON
  const safeJsonParse = (str, fallback = {}) => {
    if (!str) return fallback;
    if (typeof str === 'object') return str;
    try {
      return JSON.parse(str);
    } catch (e) {
      return fallback;
    }
  };

  // Helper function to get boolean metadata value
  const getBooleanMetadataValue = (metadata, possibleKeys, defaultValue = false) => {
    const val = getMetadataValue(metadata, possibleKeys, null);
    if (val === null) return defaultValue;
    return val === true || val === 'true' || val === 1 || val === '1' || String(val).toLowerCase() === 'yes';
  };

  // Memoize metadata entries to prevent infinite re-renders
  // Only recompute when scan ID changes, not when scanResult object reference changes
  // Memoize metadata entries to prevent infinite re-renders
  // Only recompute when scan ID changes, not when scanResult object reference changes
  const parsedMetadata = useMemo(() => {
    if (!scanResult?.scan_metadata) return {};
    if (typeof scanResult.scan_metadata === 'string') {
      return safeJsonParse(scanResult.scan_metadata);
    }
    return scanResult.scan_metadata;
  }, [scanResult?.scan_metadata]);

  const metadataEntries = useMemo(() => {
    try {
      return Object.entries(parsedMetadata);
    } catch (e) {
      console.error('Error processing metadata:', e);
      return [];
    }
  }, [parsedMetadata]);

  // Memoize VirusTotal attributes for hash unification
  const vtAttributes = useMemo(() => {
    return safeJsonParse(parsedMetadata?.osint_tools_data)?.virustotal?.data?.data?.attributes;
  }, [parsedMetadata]);

  const handleNextScan = () => {
    handleReset();
    toast.info("Cleared for new forensic acquisition.");
  };

  const handleViewReport = (id) => {
    navigate(`/reports?id=${id}`);
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this scan?")) return;
    try {
      await deleteScan(id);
      loadRecentScans();
      if (scanResult && scanResult.id === id) setScanResult(null);
      toast.success("Scan deleted successfully");
    } catch (err) {
      toast.error("Failed to delete scan");
    }
  };



  const handleGenerateReport = async () => {
    if (!scanResult?.id) {
      toast.warning("No scan result available to generate report");
      return;
    }

    try {
      setGeneratingReport(true);
      const response = await generateReportFromScan(scanResult.id);
      toast.success('Forensic report generated successfully!');
      // Navigate to reports page with the new report
      navigate('/reports?id=' + response.data.id);
    } catch (error) {
      if (error.response?.status === 200) {
        // Report already exists
        toast.info('Report already exists for this scan');
        navigate('/reports?id=' + scanResult.id);
      } else {
        console.error('Report generation error:', error);
        toast.error('Failed to generate report');
      }
    } finally {
      setGeneratingReport(false);
    }
  };

  const handleRapidLookup = async () => {
    if (!rapidInput) return toast.warning("Please enter a domain or IP.");
    setRapidLoading(true);
    setRapidResult(null);
    try {
      const response = await lookupOSINT(rapidTool, rapidInput);
      setRapidResult(response.data);
      if (response.data.error) {
        toast.error("Lookup finished with warnings/errors");
      } else {
        toast.success(rapidTool.toUpperCase() + ' analysis complete');
      }
    } catch (err) {
      console.error(err);
      const errMsg = err.response?.data?.error || "Forensic lookup failed";
      setRapidResult({ error: errMsg, status: "FAILED" });
      toast.error(errMsg);
    } finally {
      setRapidLoading(false);
    }
  };

  const handleScan = async () => {
    try {
      if (scanMode === 'file' && files.length === 0) {
        return toast.warning("Please select at least one file to scan.");
      }
      if (scanMode === 'url' && !url) {
        return toast.warning("Please enter a URL to scan.");
      }

      // Validate that at least one option is selected
      if (!hasSelectedOptions()) {
        return toast.warning("Please select at least one scan option before starting the analysis.");
      }

      if (scanMode === 'file' && (!files || files.length === 0)) {
        return toast.warning("Please select at least one file to upload for forensic analysis.");
      }

      if (scanMode === 'url' && (!url || url.trim() === "")) {
        return toast.warning("Please provide a valid target URL for acquisition.");
      }

      if (scanMode === 'text' && (!textContent || textContent.trim() === "")) {
        return toast.warning("Please enter text content for analysis.");
      }

      setLoading(true);
      setScanResult(null);

      // Helper function to poll for scan results until AI detection is complete
      const pollForResults = async (scanId) => {
        let pollAttempts = 0;
        const maxAttempts = 120; // 2 minutes with 1-second intervals

        return new Promise((resolve, reject) => {
          const pollInterval = setInterval(async () => {
            pollAttempts++;
            try {
              const res = await getScan(scanId);
              const data = res.data;

              // Check if AI detection is complete (has ai_score and status is not PENDING/ANALYZING)
              if (data.ai_score !== undefined && data.ai_score !== null &&
                data.status && data.status !== 'PENDING' && data.status !== 'ANALYZING') {
                clearInterval(pollInterval);
                resolve(data);
              } else if (pollAttempts >= maxAttempts) {
                // Timeout - return what we have even if incomplete
                clearInterval(pollInterval);
                resolve(data);
              }
            } catch (err) {
              if (pollAttempts >= maxAttempts) {
                clearInterval(pollInterval);
                reject(err);
              }
            }
          }, 1000); // Poll every 1 second
        });
      };

      if (scanMode === 'file') {
        setBatchProgress({ total: files.length, current: 0 });
        const results = [];

        for (let i = 0; i < files.length; i++) {
          const currentFile = files[i];
          setBatchProgress(prev => ({ ...prev, current: i + 1 }));
          setProgress(0);

          const formData = new FormData();
          formData.append("file", currentFile);
          let type = "other";
          if (currentFile.type.startsWith('image')) type = "image";
          else if (currentFile.type.startsWith('video')) type = "video";
          else if (currentFile.type.startsWith('audio')) type = "audio";
          else if (currentFile.type.startsWith('text')) type = "text";
          formData.append("file_type", type);
          formData.append("scan_type", "file");
          formData.append("source_platform", "Other");
          formData.append("sharer_name", sharerName);
          formData.append("sharer_location", sharerLocation);
          // Standard full-spectrum scan respects user-selected options
          formData.append("options", JSON.stringify(scanOptions));

          let interval;
          try {
            interval = setInterval(() => setProgress(p => p < 90 ? p + 10 : p), 150);
            const res = await scanFileAI(formData);
            setProgress(95); // Initial response received

            // Set initial scan result immediately for the first file
            if (i === 0) {
              const scanData = {
                id: res.data.id,
                name: files.length > 1 ? `${files.length} Files Processing...` : currentFile.name,
                status: 'ANALYZING',
                scan_metadata: res.data.scan_metadata || {},
                ai_score: calculateAIScore(res.data),
                neural_confidence: calculateAIScore(res.data),
                manipulation_indicators: res.data.manipulation_indicators || [],
                source_attribution: res.data.source_attribution || {},
                sharer_name: res.data.sharer_name,
                sharer_location: res.data.sharer_location,
                result: res.data.result || {},
                signals: res.data.signals || [],
                indicators: res.data.indicators || [],
                classification: res.data.classification || null,
                forensic_indicators: res.data.forensic_indicators || [],
                forensic_verdict: res.data.forensic_verdict || null,
                contextual_attribution: res.data.contextual_attribution || null,
                verdict: res.data.verdict || res.data.status,
                color: res.data.color || res.data.verdict_color,
                reason: res.data.reason || 'Analysis in progress...',
                scenario: res.data.scenario || '',
                confidence: res.data.confidence || 0,
                platformDetected: res.data.platform_detected,
                forensicMarkers: {
                  has_bayer_pattern: res.data.has_bayer_pattern || false,
                  has_sensor_noise: res.data.has_sensor_noise || false,
                  has_camera_pipeline: res.data.has_camera_pipeline || false,
                  has_diffusion_artifacts: res.data.has_diffusion_artifacts || false
                },
                contentOriginClass: res.data.content_origin_class || 'UNKNOWN',
                provenanceStatus: res.data.provenance_status || 'ABSENT',
                falsePositiveRisk: res.data.false_positive_risk || 'MEDIUM',
                forensicNotes: res.data.forensic_notes || []
              };
              setScanResult(scanData);
            }

            // Poll for complete results (especially AI detection)
            const completeData = await pollForResults(res.data.id);
            setProgress(100);
            results.push(completeData);
          } catch (err) {
            const status = err?.response?.status;
            const serverMessage = err?.response?.data?.error
              || err?.response?.data?.detail
              || err?.message
              || 'Unknown error';
            console.error('Failed to scan ' + currentFile.name, err);
            toast.error(`Error scanning ${currentFile.name}: ${serverMessage}${status ? ` (HTTP ${status})` : ''}`);
          } finally {
            if (interval) clearInterval(interval);
          }
        }

        if (results.length > 0) {
          // Show the last result by default or a summary
          const lastData = results[results.length - 1];
          const finalScanData = {
            id: lastData.id,
            name: `${results.length} Files Processed`,
            scan_metadata: lastData.scan_metadata || {},
            status: lastData.status,
            ai_score: calculateAIScore(lastData),
            neural_confidence: lastData.neural_confidence || calculateAIScore(lastData),
            manipulation_indicators: lastData.manipulation_indicators || [],
            source_attribution: lastData.source_attribution || {},
            sharer_name: lastData.sharer_name,
            sharer_location: lastData.sharer_location,
            result: lastData.result || {},
            signals: lastData.signals || [],
            indicators: lastData.indicators || [],
            classification: lastData.classification || null,
            forensic_indicators: lastData.forensic_indicators || [],
            forensic_verdict: lastData.forensic_verdict || null,
            contextual_attribution: lastData.contextual_attribution || null,

            // ROBUST VERDICT MAPPING (Matches handleSelectScan)
            verdict: lastData.tutor_verdict || lastData.verdict || lastData.status,
            color: lastData.tutor_color || lastData.verdict_color,
            reason: lastData.tutor_reason || lastData.reason,
            scenario: lastData.tutor_scenario || '',
            confidence: lastData.tutor_confidence || (lastData.ai_score ? lastData.ai_score / 100 : 0),


            platformDetected: lastData.detected_ai_platform || lastData.platform_detected,
            forensicMarkers: {
              has_bayer_pattern: lastData.scan_metadata?.has_bayer_pattern || lastData.has_bayer_pattern || false,
              has_sensor_noise: lastData.scan_metadata?.has_sensor_noise || lastData.has_sensor_noise || false,
              has_camera_pipeline: lastData.scan_metadata?.has_camera_pipeline || lastData.has_camera_pipeline || false,
              has_diffusion_artifacts: lastData.scan_metadata?.has_diffusion_artifacts || lastData.has_diffusion_artifacts || false
            },

            contentOriginClass: lastData.content_origin_class || 'UNKNOWN',
            provenanceStatus: lastData.provenance_status || 'ABSENT',
            falsePositiveRisk: lastData.false_positive_risk || 'MEDIUM',
            forensicNotes: lastData.forensic_notes || []
          };
          setScanResult(finalScanData);
          toast.success('Batch complete: ' + results.length + ' files processed!');

          // Refresh dashboard data after scan completion
          refreshDashboardData();

        }
        loadRecentScans();
        setFiles([]); // Clear selection after scan

      } else if (scanMode === 'text') {
        setProgress(0);
        const blob = new Blob([textContent], { type: 'text/plain' });
        const file = new File([blob], "manual_input.txt", { type: 'text/plain' });

        const formData = new FormData();
        formData.append("file", file);
        formData.append("file_type", "text");
        formData.append("scan_type", "file");
        formData.append("source_platform", "Manual Input");
        formData.append("sharer_name", sharerName);
        formData.append("sharer_location", sharerLocation);
        formData.append("options", JSON.stringify(scanOptions));

        let interval;
        try {
          interval = setInterval(() => setProgress(p => p < 90 ? p + 10 : p), 150);
          const res = await scanFileAI(formData);
          setProgress(95);

          const initialScanData = {
            id: res.data.id,
            name: "Text Analysis",
            status: 'ANALYZING',
            scan_metadata: res.data.scan_metadata || {},
            ai_score: res.data.ai_score,
            verdict: res.data.verdict,
            color: res.data.color,
            reason: res.data.reason
          };
          setScanResult(initialScanData);

          const completeData = await pollForResults(res.data.id);
          setProgress(100);

          setScanResult({
            id: completeData.id,
            name: "Text Analysis",
            status: completeData.status,
            scan_metadata: completeData.scan_metadata || {},
            ai_score: completeData.ai_score,
            neural_confidence: completeData.neural_confidence || completeData.ai_score,
            manipulation_indicators: completeData.manipulation_indicators || [],
            source_attribution: completeData.source_attribution || {},
            sharer_name: completeData.sharer_name,
            sharer_location: completeData.sharer_location,
            result: completeData.result || {},
            signals: completeData.signals || [],
            indicators: completeData.indicators || [],
            classification: completeData.classification || null,
            forensic_verdict: completeData.forensic_verdict,
            contextual_attribution: completeData.contextual_attribution || null,
            verdict: completeData.verdict,
            color: completeData.color,
            reason: completeData.reason,
            scenario: completeData.scenario,
            confidence: completeData.confidence,
            platformDetected: completeData.platform_detected,
            forensicMarkers: {
              has_bayer_pattern: completeData.has_bayer_pattern || false,
              has_sensor_noise: completeData.has_sensor_noise || false,
              has_camera_pipeline: completeData.has_camera_pipeline || false,
              has_diffusion_artifacts: completeData.has_diffusion_artifacts || false
            },
            contentOriginClass: completeData.content_origin_class,
            provenanceStatus: completeData.provenance_status,
            falsePositiveRisk: completeData.false_positive_risk,
            forensicNotes: completeData.forensic_notes
          });

          loadRecentScans();
          toast.success("Text analysis complete!");
          refreshDashboardData();



        } catch (err) {
          console.error('Text scan error', err);
          toast.error('Text scan failed: ' + (err.response?.data?.error || err.message));
        } finally {
          if (interval) clearInterval(interval);
        }

      } else {
        setProgress(0);
        const formData = new FormData();
        formData.append("url", url);
        formData.append("scan_type", urlScanType);
        formData.append("sharer_name", sharerName);
        formData.append("sharer_location", sharerLocation);

        let interval;
        try {
          interval = setInterval(() => {
            setProgress(p => {
              if (p < 50) return p + 5;
              if (p < 85) return p + 2;
              if (p < 98) return p + 0.5;
              return p;
            });
          }, 300);

          const res = await scanUrlAI(formData);
          setProgress(100);

          setScanResult({
            id: res.data.scan_id || res.data.id,
            name: res.data.scan_title || url,
            status: res.data.verdict,
            scan_metadata: res.data.scan_metadata || {},
            ai_score: res.data.ai_score,
            neural_confidence: res.data.neural_confidence || res.data.ai_score || null,
            manipulation_indicators: res.data.indicators || [],
            source_attribution: res.data.source_attribution || {},
            sharer_name: res.data.sharer_name,
            sharer_location: res.data.sharer_location,
            result: res.data.result || {},
            signals: res.data.signals || [],
            indicators: res.data.indicators || [],
            classification: res.data.classification || null,
            forensic_verdict: res.data.verdict,
            contextual_attribution: res.data.contextual_attribution || null,
            verdict: res.data.verdict,
            color: res.data.color,
            reason: res.data.reason,
            scenario: res.data.scenario || '',
            confidence: res.data.confidence || 0,
            platformDetected: res.data.platform_detected,
            forensicMarkers: {
              has_bayer_pattern: res.data.scan_metadata?.has_bayer_pattern || false,
              has_sensor_noise: res.data.scan_metadata?.has_sensor_noise || false,
              has_camera_pipeline: res.data.scan_metadata?.has_camera_pipeline || false,
              has_diffusion_artifacts: res.data.scan_metadata?.has_diffusion_artifacts || false
            },
            contentOriginClass: res.data.content_origin_class || 'UNKNOWN',
            provenanceStatus: res.data.provenance_status || 'ABSENT',
            falsePositiveRisk: res.data.false_positive_risk || 'MEDIUM',
            forensicNotes: res.data.forensic_notes || []
          });

          loadRecentScans();
          toast.success("Analysis complete!");
          refreshDashboardData();


        } catch (err) {
          console.error('Unexpected error in handleScan:', err);
          toast.error('Scan failed: ' + (err.response?.data?.error || err.message));
        } finally {
          if (interval) clearInterval(interval);
        }
      }
    } catch (err) {
      console.error('Unexpected error in handleScan:', err);
      toast.error('An unexpected error occurred during scanning: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setScanResult(null);
    setFiles([]);
    setUrl("");
    setProgress(0);
    setSharerName("");
    setSharerLocation("");

    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="scan-container" style={{
      background: 'var(--bg-body)',
      minHeight: '100vh',
      paddingBottom: '4rem',
    }}>
      <section className="scan-header" style={{
        background: 'var(--card-bg)',
        padding: '3rem 2rem 2rem',
        textAlign: 'center',
        marginBottom: '2rem',
        borderBottom: '1px solid var(--border-color)',
        backdropFilter: 'blur(10px)',
        position: 'relative'
      }}>
        <div style={{ position: 'absolute', top: '2rem', right: '2rem' }}>
          <button
            onClick={handleReset}
            style={{
              background: 'transparent',
              border: '1px solid var(--text-secondary)',
              color: 'var(--text-secondary)',
              padding: '8px 16px',
              borderRadius: '8px',
              cursor: 'pointer',
              fontSize: '0.8rem',
              fontWeight: 600
            }}
          >
            RESET SCAN
          </button>
        </div>
        <div>
          <h1 style={{ fontWeight: 700, fontSize: '2.5rem', marginBottom: '1rem', color: 'var(--text-primary)' }}>
            Content Scanner
          </h1>
          <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', maxWidth: '700px', margin: '0 auto' }}>
            Upload files or provide URLs for AI-powered authenticity verification and metadata analysis
          </p>
          <div style={{ marginTop: '2rem', display: 'flex', justifyContent: 'center', gap: '1rem' }}>
            <div style={{
              background: 'var(--card-bg)',
              borderRadius: '6px',
              padding: '4px',
              display: 'flex',
              border: '1px solid var(--border-color)'
            }}>
              <button
                onClick={() => setScanMode('file')}
                style={{
                  padding: '10px 32px',
                  borderRadius: '4px',
                  background: scanMode === 'file' ? 'var(--primary-color)' : 'transparent',
                  color: scanMode === 'file' ? 'white' : 'var(--text-secondary)',
                  border: 'none', fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s'
                }}>FILE UPLOAD</button>
              <button
                onClick={() => setScanMode('url')}
                style={{
                  padding: '10px 32px',
                  borderRadius: '4px',
                  background: scanMode === 'url' ? 'var(--primary-color)' : 'transparent',
                  color: scanMode === 'url' ? 'white' : 'var(--text-secondary)',
                  border: 'none', fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s'
                }}>URL ANALYSIS</button>
              <button
                onClick={() => setScanMode('text')}
                style={{
                  padding: '10px 32px',
                  borderRadius: '4px',
                  background: scanMode === 'text' ? 'var(--primary-color)' : 'transparent',
                  color: scanMode === 'text' ? 'white' : 'var(--text-secondary)',
                  border: 'none', fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s'
                }}>TEXT ANALYSIS</button>
              <div style={{ width: '1px', background: 'var(--border-color)', height: '24px', margin: 'auto 8px' }}></div>
              <button
                onClick={() => setScanMode('rapid')}
                style={{
                  padding: '10px 32px',
                  borderRadius: '4px',
                  background: scanMode === 'rapid' ? 'var(--primary-color)' : 'transparent',
                  color: scanMode === 'rapid' ? 'white' : 'var(--text-secondary)',
                  border: 'none', fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s'
                }}>RAPID_TOOLS</button>
            </div>

          </div>
        </div>
      </section>

      <section className="scan-upload-section" style={{
        borderRadius: '12px',
        padding: '3rem',
        maxWidth: '900px',
        margin: '0 auto',
        background: 'var(--card-bg)',
        border: '1px solid var(--border-color)'
      }}>
        <h3 style={{ textAlign: 'center', fontSize: '1.5rem', marginBottom: '1rem', color: 'var(--text-primary)' }}>
          {scanMode === 'file' ? "Select Content" : scanMode === 'text' ? "Target Text" : scanMode === 'rapid' ? "Rapid Forensic Probe" : "Target URL"}
        </h3>

        {scanMode === 'file' ? (
          <div
            className="upload-box"
            ref={dropRef}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            style={{
              background: 'rgba(255,255,255,0.02)',
              border: '2px dashed var(--border-color)',
              borderRadius: '8px',
              padding: '4rem 2rem',
              textAlign: 'center',
              cursor: 'pointer',
              position: 'relative' // Ensure overlay works
            }}
          >
            <div className="upload-icon" style={{
              marginBottom: '1rem', color: scanPageColors.primary
            }}>
              <CloudUpload sx={{ fontSize: '5rem' }} />
            </div>
            <p style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
              Drag and drop file here
            </p>
            <button className="browse-btn" onClick={(e) => { e.stopPropagation(); fileInputRef.current.click(); }} style={{
              background: 'transparent',
              color: 'var(--primary-color)',
              padding: '10px 24px',
              borderRadius: '6px',
              border: '1px solid var(--primary-color)',
              fontWeight: 600,
              cursor: 'pointer',
              marginTop: '1.5rem',
              position: 'relative',
              zIndex: 10
            }}>
              Browse Files
            </button>

            {/* File selection list */}
            {files.length > 0 && (
              <div className="selected-files-container" style={{
                marginTop: '2rem',
                textAlign: 'left',
                background: 'rgba(255,255,255,0.05)',
                borderRadius: '12px',
                padding: '1.5rem',
                border: '1px solid var(--border-color)',
                width: '100%',
                maxWidth: '600px',
                margin: '2rem auto 0',
                backdropFilter: 'blur(10px)',
                transform: 'none',
                transition: 'none',
                animation: 'none'
              }}>
                <p style={{ fontWeight: 800, marginBottom: '1rem', color: 'var(--text-primary)', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem', display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', letterSpacing: '0.05em' }}>
                  <span>SELECTED FILES ({files.length})</span>
                  {!loading && <span onClick={(e) => { e.stopPropagation(); setFiles([]); }} style={{ cursor: 'pointer', color: '#EF4444' }}>CLEAR ALL</span>}
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '200px', overflowY: 'auto', paddingRight: '5px' }}>
                  {files.map((f, idx) => (
                    <div key={idx} className="file-item-static" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', border: '1px solid var(--border-color)', transform: 'none', transition: 'none' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', transform: 'none', transition: 'none' }}>
                        <PictureAsPdf sx={{ fontSize: '1.2rem', color: scanPageColors.primary }} />
                        <div style={{ display: 'flex', flexDirection: 'column', transform: 'none', transition: 'none' }}>
                          <span style={{ fontSize: '0.85rem', color: 'var(--text-primary)', fontWeight: 600, maxWidth: '250px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.name}</span>
                          <span style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>{(f.size / 1024).toFixed(1)} KB</span>
                        </div>
                      </div>
                      {!loading && (
                        <button onClick={(e) => { e.stopPropagation(); removeFile(idx); }} style={{ background: 'transparent', border: 'none', color: '#F87171', cursor: 'pointer', padding: '6px', display: 'flex', alignItems: 'center' }}>
                          <Delete sx={{ fontSize: '1.1rem' }} />
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            <input
              type="file"
              ref={fileInputRef}
              multiple
              onChange={handleFileChange}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                opacity: 0,
                cursor: 'pointer',
                zIndex: 5
              }}
            />
          </div>
        ) : scanMode === 'text' ? (
          <div className="text-input-box" style={{ animation: 'fadeIn 0.5s' }}>
            <div style={{ position: 'relative', maxWidth: '700px', margin: '0 auto' }}>
              <textarea
                placeholder="Paste text content here (articles, posts, messages)..."
                value={textContent}
                onChange={(e) => setTextContent(e.target.value)}
                style={{
                  width: '100%',
                  minHeight: '300px',
                  padding: '1.5rem',
                  fontSize: '1rem',
                  borderRadius: '12px',
                  border: '1px solid var(--border-color)',
                  background: 'rgba(255, 255, 255, 0.05)',
                  backdropFilter: 'blur(10px)',
                  color: 'var(--text-primary)',
                  resize: 'vertical',
                  outline: 'none',
                  marginBottom: '1rem',
                  boxShadow: 'inset 0 2px 4px 0 rgba(0,0,0,0.05)'
                }}
              />
            </div>
          </div>
        ) : scanMode === 'rapid' ? (
          <div className="rapid-tools-main" style={{ animation: 'fadeIn 0.5s' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', marginBottom: '2rem' }}>
              <div style={{
                display: 'flex',
                gap: '8px',
                alignItems: 'center',
                justifyContent: 'center',
                flexWrap: 'wrap',
                paddingBottom: '8px'
              }}>
                {['whois', 'dns', 'ip', 'shodan', 'virustotal', 'maltego', 'social_footprint'].map(t => (
                  <button
                    key={t}
                    onClick={() => { setRapidTool(t); setRapidResult(null); }}
                    style={{
                      padding: '10px 20px',
                      borderRadius: '8px',
                      border: rapidTool === t ? `1px solid ${scanPageColors.primary}` : '1px solid var(--border-color)',
                      background: rapidTool === t
                        ? `linear-gradient(135deg, ${scanPageColors.primary} 0%, ${scanPageColors.secondary} 100%)`
                        : 'rgba(255,255,255,0.03)',
                      color: rapidTool === t ? '#FFFFFF' : 'var(--text-secondary)',
                      fontWeight: 700,
                      fontSize: '0.8rem',
                      cursor: 'pointer',
                      whiteSpace: 'nowrap',
                      transition: 'all 0.2s',
                      boxShadow: rapidTool === t ? `0 4px 12px ${scanPageColors.primary}66` : 'none'
                    }}
                  >
                    {t.toUpperCase().replace('_', ' ')}
                  </button>
                ))}
              </div>

              <div style={{ display: 'flex', gap: '1rem', maxWidth: '800px', margin: '0 auto', width: '100%' }}>
                <input
                  type="text"
                  placeholder={(() => {
                    switch (rapidTool) {
                      case 'ip': return "Enter IP address (e.g. 8.8.8.8)...";
                      case 'whois': return "Enter domain (e.g. google.com)...";
                      case 'dns': return "Enter domain (e.g. amazon.com)...";
                      case 'shodan': return "Enter IP or domain to scan...";
                      case 'virustotal': return "Enter URL or file path...";
                      case 'maltego': return "Enter entity name...";
                      case 'social_footprint': return "Enter username...";
                      default: return "Enter target...";
                    }
                  })()}
                  value={rapidInput}
                  onChange={(e) => setRapidInput(e.target.value)}
                  style={{
                    flex: 1,
                    padding: '1.25rem',
                    borderRadius: '12px',
                    border: '1px solid var(--border-color)',
                    background: 'rgba(255,255,255,0.05)',
                    color: 'var(--text-primary)',
                    fontWeight: 600,
                    outline: 'none',
                    fontSize: '1rem'
                  }}
                />
                <button
                  onClick={handleRapidLookup}
                  disabled={rapidLoading}
                  className="btn-glow"
                  style={{
                    padding: '0 2rem',
                    background: scanPageColors.primary,
                    color: 'white',
                    border: 'none',
                    borderRadius: '12px',
                    fontWeight: 800,
                    cursor: rapidLoading ? 'not-allowed' : 'pointer',
                    fontSize: '0.9rem'
                  }}
                >
                  {rapidLoading ? 'ANALYZING...' : 'RUN_TOOLS'}
                </button>
              </div>
            </div>

            {/* Auto-display Rapid Results immediately in the main section */}
            {rapidResult && (
              <div style={{
                marginTop: '2rem',
                padding: '2rem',
                background: darkMode ? 'rgba(0,0,0,0.2)' : '#F8FAFC',
                borderRadius: '16px',
                border: rapidResult.error ? '1px dashed #EF4444' : `1px dashed ${scanPageColors.primary}`,
                maxHighlight: '600px',
                overflowY: 'auto',
                animation: 'slideUp 0.4s ease-out'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                  <h4 style={{ margin: 0, color: scanPageColors.primary, fontWeight: 800 }}>PROBE_RESULTS: {rapidTool.toUpperCase()}</h4>
                  <button
                    onClick={() => setRapidResult(null)}
                    style={{ background: 'transparent', border: 'none', color: 'var(--text-secondary)', cursor: 'pointer', fontSize: '0.8rem' }}
                  >
                    DISMISS
                  </button>
                </div>

                {rapidResult.error && (
                  <div style={{ marginBottom: '1.5rem', padding: '12px', background: 'rgba(239, 68, 68, 0.1)', borderLeft: '4px solid #EF4444', borderRadius: '4px' }}>
                    <p style={{ margin: 0, color: '#EF4444', fontWeight: 800, fontSize: '0.85rem' }}>ERROR / WARNING</p>
                    <p style={{ margin: '4px 0 0', color: 'var(--text-primary)', fontSize: '0.9rem' }}>{rapidResult.error}</p>
                  </div>
                )}

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '2rem' }}>
                  {Object.entries(rapidResult).filter(([k]) => k !== 'error').map(([k, v]) => (
                    <div key={k} style={{ background: 'rgba(255,255,255,0.02)', padding: '1rem', borderRadius: '10px' }}>
                      <p style={{ margin: 0, fontSize: '0.7rem', fontWeight: 800, color: scanPageColors.primary, textTransform: 'uppercase', letterSpacing: '0.05em' }}>{k.replace(/_/g, ' ')}</p>
                      <div style={{ margin: '8px 0 0', fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'monospace', wordBreak: 'break-all', lineHeight: 1.4 }}>
                        {Array.isArray(v) ? (
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                            {v.map((item, i) => (
                              <span key={i} style={{ background: 'rgba(20, 184, 166, 0.1)', padding: '2px 6px', borderRadius: '4px', fontSize: '0.8rem' }}>{String(item)}</span>
                            ))}
                          </div>
                        ) : typeof v === 'object' && v !== null ? (
                          <div style={{ marginLeft: '4px', fontSize: '0.85rem' }}>
                            {Object.entries(v).map(([subK, subV]) => (
                              <div key={subK} style={{ display: 'flex', gap: '8px', marginTop: '4px', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '2px' }}>
                                <span style={{ color: 'var(--text-secondary)', minWidth: '80px' }}>{subK}:</span>
                                <span>{typeof subV === 'object' ? JSON.stringify(subV) : String(subV)}</span>
                              </div>
                            ))}
                          </div>
                        ) : (
                          String(v)
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="url-input-box" style={{ animation: 'fadeIn 0.5s' }}>
            <div style={{ position: 'relative', maxWidth: '700px', margin: '0 auto' }}>
              <input
                type="url"
                placeholder="URL: https://example.com/asset-to-scan"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                style={{
                  width: '100%',
                  padding: '1.5rem',
                  fontSize: '1.1rem',
                  borderRadius: '12px',
                  border: '1px solid var(--border-color)',
                  background: 'rgba(255, 255, 255, 0.05)',
                  backdropFilter: 'blur(10px)',
                  color: 'var(--text-primary)',
                  marginBottom: '1rem',
                  outline: 'none',
                  boxShadow: 'inset 0 2px 4px 0 rgba(0,0,0,0.05)',
                  transition: 'all 0.3s'
                }}
              />
            </div>

            <div style={{ marginTop: '2rem', maxWidth: '800px', margin: '2rem auto 0' }}>
              <h4 style={{ textAlign: 'center', marginBottom: '1rem', color: 'var(--text-secondary)', fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Select Content Type
              </h4>
              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                <UrlTypeCard type="auto" icon="✨" label="Auto Detect" selected={urlScanType === 'auto'} onClick={setUrlScanType} />
                <UrlTypeCard type="image" icon="📷" label="Image" selected={urlScanType === 'image'} onClick={setUrlScanType} />
                <UrlTypeCard type="video" icon="🎥" label="Video" selected={urlScanType === 'video'} onClick={setUrlScanType} />
                <UrlTypeCard type="audio" icon="🎙️" label="Audio" selected={urlScanType === 'audio'} onClick={setUrlScanType} />
                <UrlTypeCard type="document" icon="📄" label="Document" selected={urlScanType === 'document'} onClick={setUrlScanType} />
                <UrlTypeCard type="news" icon="📰" label="Web / News" selected={urlScanType === 'news'} onClick={setUrlScanType} />
              </div>
            </div>
          </div>
        )}

      </section>
      <div style={{ textAlign: 'center', marginTop: '4rem', marginBottom: '4rem' }}>
        <button
          className="upload-btn hover-card"
          onClick={handleScan}
          disabled={loading}
          style={{
            background: loading ? 'var(--text-secondary)' : scanPageColors.primary,
            color: 'white',
            padding: '18px 64px',
            fontSize: '1.2rem',
            fontWeight: 800,
            borderRadius: '12px',
            border: 'none',
            cursor: loading ? 'not-allowed' : 'pointer',
            boxShadow: loading ? 'none' : `0 10px 25px ${scanPageColors.primary}50`,
            textTransform: 'uppercase',
            letterSpacing: '0.05em'
          }}
        >
          {loading ? (
            <div className="cyber-loader" style={{ fontSize: '1rem', textShadow: 'none' }}>
              {scanMode === 'file'
                ? 'ANALYZE_BATCH: [' + batchProgress.current + ' / ' + batchProgress.total + ']'
                : "THREAT_SCAN_ACTIVE..."} ({progress}%)
            </div>
          ) : (
            scanMode === 'file'
              ? (files.length > 1 ? 'RUN BATCH ANALYSIS(' + files.length + ')' : "START SCAN")
              : "START FORENSIC PROBE >>"
          )}
        </button>

        {loading && (
          <div style={{ maxWidth: '600px', margin: '2rem auto 0', textAlign: 'left' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 700 }}>SYSTEM_LOAD: DEEP_ANALYSIS_IN_PROGRESS</span>
              <span style={{ fontSize: '0.8rem', color: 'var(--primary-color)', fontWeight: 800 }}>{progress}%</span>
            </div>
            <div style={{ width: '100%', height: '6px', background: 'var(--border-color)', borderRadius: '10px', overflow: 'hidden' }}>
              <div style={{ width: progress + '%', height: '100%', background: 'linear-gradient(90deg, #14B8A6, #10B981)', transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)' }}></div>
            </div>
          </div>
        )}
      </div>

      {/* Supported File Formats Section */}
      <section style={{
        maxWidth: '700px',
        margin: '2rem auto 2rem',
        background: 'var(--card-bg)',
        border: '1px solid var(--border-color)',
        borderRadius: '16px',
        padding: '2rem',
        boxShadow: 'var(--shadow-md)',
        textAlign: 'left',
        fontSize: '1.1rem',
      }}>
        <h2 style={{
          fontSize: '1.3rem',
          fontWeight: 800,
          color: scanPageColors.primary,
          margin: '0 0 1rem 0',
          letterSpacing: '0.01em',
        }}>Supported File Formats</h2>
        <div style={{ display: 'flex', gap: '2.5rem', flexWrap: 'wrap', alignItems: 'flex-start' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{
              width: '12px',
              height: '12px',
              borderRadius: '50%',
              background: `linear-gradient(135deg, ${scanPageColors.primary}, ${scanPageColors.secondary})`,
              boxShadow: `0 2px 8px ${scanPageColors.primary}50`
            }}></div>
            <div>
              <strong style={{ color: scanPageColors.primary, fontSize: '1.1rem' }}>Images</strong><br />
              <span style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>JPG, PNG, GIF, BMP, TIFF, WebP</span>
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{
              width: '12px',
              height: '12px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #8B5CF6, #7C3AED)',
              boxShadow: '0 2px 8px rgba(139, 92, 246, 0.3)'
            }}></div>
            <div>
              <strong style={{ color: '#8B5CF6', fontSize: '1.1rem' }}>Videos</strong><br />
              <span style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>MP4, AVI, MOV, MKV, WebM</span>
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{
              width: '12px',
              height: '12px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #EF4444, #DC2626)',
              boxShadow: '0 2px 8px rgba(239, 68, 68, 0.3)'
            }}></div>
            <div>
              <strong style={{ color: '#EF4444', fontSize: '1.1rem' }}>Documents</strong><br />
              <span style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>PDF, DOC, DOCX, TXT</span>
            </div>
          </div>
        </div>
      </section>


      <section className="scan-options-container" style={{ maxWidth: '1200px', margin: '4rem auto 0', padding: '0 2rem' }}>
        <div className="scan-options-grid" style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1.5rem'
        }}>
          <OptionCard checked={scanOptions.metadata} onChange={() => toggleOption('metadata')} title="Metadata" desc="Extract standard meta tags" icon="📄" color={scanPageColors.primary} />
          <OptionCard checked={scanOptions.aiDetection} onChange={() => toggleOption('aiDetection')} title="AI Check" desc="Detect local manipulation" icon="🤖" color={scanPageColors.error} />
          <OptionCard checked={scanOptions.originTrace} onChange={() => toggleOption('originTrace')} title="Tracing" desc="Identify source platform" icon="🌍" color={scanPageColors.accent} />
          <OptionCard checked={scanOptions.osint} onChange={() => toggleOption('osint')} title="OSINT" desc="Threat intelligence lookup" icon="🛡️" color={scanPageColors.success} />
        </div>
      </section>


      {/* Results */}
      {scanResult && (
        <section id="scan-results" className="scan-results" style={{ maxWidth: '1200px', margin: '4rem auto', padding: '0 2rem', animation: 'fadeIn 1s ease-out' }}>
          <VerdictBanner
            verdict={scanResult.status || scanResult.verdict}
            score={scanResult.ai_score || 0}
            filename={scanResult.file_name || scanResult.scan_title}
            date={scanResult.created_at}
            onAnchorClick={() => setShowLinkModal(true)}
            isAnchored={!!scanResult.case_id}
            darkMode={darkMode}
          />
          <div style={{ height: '3rem' }}></div>

          {/* GPS Location Trace */}
          {(() => {
            const lat = scanResult.scan_metadata?.GPSLatitude || scanResult.scan_metadata?.gps_latitude;
            const lng = scanResult.scan_metadata?.GPSLongitude || scanResult.scan_metadata?.gps_longitude;

            if (lat && lng) {
              return (
                <div style={{ marginBottom: '2rem' }}>
                  <div style={{ fontSize: '0.9rem', fontWeight: 700, color: scanPageColors.primary, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <LocationOn fontSize="small" /> GEO-LOCATION TRACE
                  </div>
                  <GPSMapView lat={parseFloat(lat)} lng={parseFloat(lng)} darkMode={darkMode} borderColor={scanPageColors.primary} />
                </div>
              );
            }
            return null;
          })()}

          {/* DETAILED VERDICT DISPLAY COMPONENT - Primary Intelligence Report */}
          <DetailedVerdictDisplay verdict={scanResult} />

          <div style={{ marginTop: '2.5rem' }}>
            <MetadataTable
              metadata={scanResult.scan_metadata}
              title="Forensic Technical Specifications"
              icon={<Search />}
              color={scanPageColors.primary}
              collapsible={true}
            />
          </div>

          {/* 4. INTERACTIVE INTELLIGENCE PANELS */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(450px, 1fr))', gap: '2rem', marginTop: '2.5rem' }}>

            {/* Identity Attribution Panel */}
            <div style={{ padding: '2rem', background: 'rgba(16, 185, 129, 0.04)', borderRadius: '24px', border: '1px solid rgba(16, 185, 129, 0.15)' }}>
              <p style={{ margin: '0 0 1.5rem', fontSize: '0.85rem', fontWeight: 900, color: '#10B981', textTransform: 'uppercase', letterSpacing: '0.08em', display: 'flex', alignItems: 'center', gap: '10px' }}>
                <PsychologyIcon sx={{ fontSize: 20 }} /> IDENTITY_ATTRIBUTION
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.2rem' }}>
                  <div style={{ background: 'var(--card-bg)', padding: '14px', borderRadius: '16px', border: '1px solid var(--border-color)', boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.02)' }}>
                    <p style={{ margin: '0 0 8px', fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 800, textTransform: 'uppercase' }}>Subject Identification</p>
                    <input
                      type="text"
                      value={sharerName || ""}
                      onChange={(e) => setSharerName(e.target.value)}
                      placeholder="Node / Persona ID"
                      style={{ width: '100%', background: 'transparent', border: 'none', fontSize: '0.95rem', color: 'var(--text-primary)', outline: 'none', fontWeight: 600 }}
                    />
                  </div>
                  <div style={{ background: 'var(--card-bg)', padding: '14px', borderRadius: '16px', border: '1px solid var(--border-color)', boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.02)' }}>
                    <p style={{ margin: '0 0 8px', fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 800, textTransform: 'uppercase' }}>Capture Location</p>
                    <input
                      type="text"
                      value={sharerLocation || ""}
                      onChange={(e) => setSharerLocation(e.target.value)}
                      placeholder="City, Region, Global"
                      style={{ width: '100%', background: 'transparent', border: 'none', fontSize: '0.95rem', color: 'var(--text-primary)', outline: 'none', fontWeight: 600 }}
                    />
                  </div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <p style={{ margin: 0, fontSize: '0.75rem', color: 'var(--text-secondary)', maxWidth: '240px', lineHeight: 1.5 }}>
                    Metadata is persistent and cryptographically linked to this dossier.
                  </p>
                  <button
                    onClick={async () => {
                      try {
                        await updateScan(scanResult.id, { sharer_name: sharerName, sharer_location: sharerLocation });
                        setScanResult(prev => ({ ...prev, sharer_name: sharerName, sharer_location: sharerLocation }));
                        toast.success("Intelligence updated");
                        loadRecentScans();
                      } catch (e) {
                        toast.error("Update failed");
                      }
                    }}
                    style={{
                      background: 'linear-gradient(135deg, #10B981 0%, #059669 100%)', color: 'white', border: 'none', borderRadius: '14px',
                      padding: '10px 24px', fontSize: '0.85rem', fontWeight: 900, cursor: 'pointer',
                      boxShadow: '0 4px 15px rgba(16, 185, 129, 0.25)'
                    }}
                  >
                    SAVE INTEL
                  </button>
                </div>
              </div>
            </div>

            {/* Network Provenance Trace Panel */}
            {scanResult.result?.tool_platform_tracing?.data?.provenance_chain && (
              <div style={{ padding: '2rem', background: 'rgba(236, 72, 153, 0.04)', borderRadius: '24px', border: '1px solid rgba(236, 72, 153, 0.15)' }}>
                <p style={{ margin: '0 0 1.5rem', fontSize: '0.85rem', fontWeight: 900, color: '#EC4899', textTransform: 'uppercase', letterSpacing: '0.08em', display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <TrendingUp sx={{ fontSize: 20 }} /> PROVENANCE_TRACE_LOG
                </p>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  <div style={{ borderLeft: '4px solid #EC4899', paddingLeft: '1.25rem', background: 'var(--card-bg)', padding: '15px', borderRadius: '0 16px 16px 0', border: '1px solid var(--border-color)', borderLeftWidth: '4px' }}>
                    <p style={{ margin: '0 0 4px', fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 800 }}>PROBABLE_NUCLEUS_NODE</p>
                    <p style={{ margin: 0, fontWeight: 900, fontSize: '1rem', color: 'var(--text-primary)', letterSpacing: '0.02em' }}>
                      {scanResult.result.tool_platform_tracing.data.provenance_chain.original_creator_node}
                    </p>
                  </div>

                  <div style={{ maxHeight: '140px', overflowY: 'auto', paddingRight: '12px' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      {scanResult.result.tool_platform_tracing.data.provenance_chain.chain.map((step, idx) => (
                        <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.8rem', padding: '8px 4px', borderBottom: '1px solid var(--border-color)' }}>
                          <span style={{ fontWeight: 800, color: 'var(--text-primary)' }}>{step.node}</span>
                          <span style={{ fontFamily: 'monospace', fontSize: '0.7rem', color: '#EC4899', background: 'rgba(236, 72, 153, 0.1)', padding: '2px 8px', borderRadius: '4px' }}>{step.platform}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* 5. ELITE CRYPTOGRAPHIC VERIFICATION */}
          {scanResult.scan_metadata?.verdict_signature && (
            <div style={{
              marginTop: '2.5rem',
              padding: '1.5rem 2rem',
              background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(5, 150, 105, 0.05))',
              borderRadius: '24px',
              border: '1px solid rgba(16, 185, 129, 0.25)',
              display: 'flex',
              alignItems: 'center',
              gap: '20px',
              boxShadow: '0 8px 30px rgba(0,0,0,0.04)'
            }}>
              <div style={{ width: '48px', height: '48px', borderRadius: '50%', background: 'rgba(16, 185, 129, 0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '24px', color: '#10B981', border: '2px solid rgba(16, 185, 129, 0.3)' }}>🛡️</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 900, color: '#10B981', fontSize: '1rem', letterSpacing: '0.05em', textTransform: 'uppercase' }}>Cryptographic Proof Verified</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontFamily: 'monospace', marginTop: '4px', opacity: 0.8 }}>
                  Chain_ID: {scanResult.scan_metadata.verdict_signature.signature_id || 'LOCAL_DCATS_AUTH_V1'} • Valid
                </div>
              </div>
            </div>
          )}

          {/* 6. FINAL ACTION CONSOLE */}
          <div style={{
            gridColumn: '1 / -1',
            textAlign: 'center',
            marginTop: '5rem',
            paddingTop: '4rem',
            borderTop: '2px dashed var(--border-color)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '2rem'
          }}>
            <div style={{ opacity: 0.7, fontSize: '1rem', maxWidth: '650px', lineHeight: 1.8, fontWeight: 500 }}>
              Forensic acquisition and analysis cycle complete. Intelligence dataset has been indexed.
              Archive for long-term storage or initiate new scan.
            </div>
            <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center' }}>
              <button
                onClick={handleGenerateReport}
                disabled={generatingReport}
                style={{
                  padding: '1.2rem 3rem',
                  background: generatingReport ? 'var(--text-secondary)' : `linear-gradient(135deg, ${scanPageColors.primary} 0%, ${scanPageColors.secondary} 100%)`,
                  color: 'white',
                  border: 'none',
                  borderRadius: '16px',
                  fontWeight: 800,
                  fontSize: '1rem',
                  cursor: generatingReport ? 'not-allowed' : 'pointer',
                  boxShadow: generatingReport ? 'none' : '0 4px 14px rgba(6, 182, 212, 0.4)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  transition: 'all 0.3s ease'
                }}
              >
                <AssessmentIcon style={{ fontSize: '1.4rem' }} />
                {generatingReport ? 'GENERATING REPORT...' : 'GENERATE FORENSIC REPORT'}
              </button>

              <button
                onClick={handleNextScan}
                style={{
                  padding: '1.4rem 4rem',
                  background: `linear-gradient(135deg, ${scanPageColors.primary} 0%, ${scanPageColors.secondary} 100%)`,
                  color: 'white', border: 'none', borderRadius: '20px', fontWeight: 900, fontSize: '1.1rem', cursor: 'pointer',
                  boxShadow: '0 12px 30px rgba(37, 99, 235, 0.35)', display: 'flex', alignItems: 'center', gap: '12px', transition: 'all 0.3s ease'
                }}
              >
                <RotatingShield size={24} color="white" />
                START NEXT SCAN
              </button>

              <button
                onClick={() => handleArchive(scanResult.id)}
                style={{
                  padding: '1.4rem 3.5rem', background: 'rgba(16, 185, 129, 0.08)', color: '#10B981', border: '2px solid rgba(16, 185, 129, 0.2)',
                  borderRadius: '20px', fontWeight: 900, fontSize: '1.1rem', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '12px', transition: 'all 0.3s ease'
                }}
              >
                <Save sx={{ fontSize: 20 }} /> ARCHIVE
              </button>

              <button
                onClick={() => handleDelete(scanResult.id)}
                style={{
                  padding: '1.4rem 3.5rem', background: 'rgba(239, 68, 68, 0.08)', color: '#EF4444', border: '2px solid rgba(239, 68, 68, 0.2)',
                  borderRadius: '20px', fontWeight: 900, fontSize: '1.1rem', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '12px', transition: 'all 0.3s ease'
                }}
              >
                <Delete sx={{ fontSize: 20 }} /> PURGE
              </button>
            </div>
          </div>
        </section>
      )}

      {/* Recent Scans Section - Always Visible */}
      <section style={{ maxWidth: '1000px', margin: '4rem auto', padding: '0 2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
          <h3 style={{ textAlign: 'center', fontSize: '1.5rem', margin: 0, color: 'var(--text-primary)' }}>Recent Scans</h3>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {recentScans.length > 0 ? (
            recentScans.map(scan => (
              <div
                key={scan.id}
                className="hover-card"
                style={{
                  background: 'var(--card-bg)',
                  padding: '1.5rem',
                  borderRadius: '12px',
                  border: '1px solid var(--border-color)',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  cursor: 'pointer'
                }}
                onClick={() => handleSelectScan(scan.id)}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <div style={{
                    width: 40, height: 40,
                    borderRadius: '8px',
                    background: (scan.status === 'AI_GENERATED') ? 'var(--error-faded)' : (scan.status === 'AUTHENTIC' ? 'var(--success-faded)' : 'rgba(148, 163, 184, 0.2)'),
                    color: (scan.status === 'AI_GENERATED') ? 'var(--error)' : (scan.status === 'AUTHENTIC' ? 'var(--success)' : 'var(--text-secondary)'),
                    fontSize: '0.9rem',
                    fontWeight: 800,
                    textTransform: 'uppercase',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                  }}>
                    {scan.status === 'AI_GENERATED' ? '⚠️' : (scan.status === 'AUTHENTIC' ? '🛡️' : '🔍')}
                  </div>
                  <div>
                    <h4 style={{ margin: 0, color: 'var(--text-primary)' }}>{scan.scan_title || scan.file_name || 'Untitled Scan'}</h4>
                    <p style={{
                      margin: '4px 0 0',
                      fontSize: '0.8rem',
                      color: (scan.status === 'AI_GENERATED') ? 'var(--error)' : (scan.status === 'AUTHENTIC' ? 'var(--success)' : 'var(--text-secondary)'),
                    }}>
                      {new Date(scan.created_at).toLocaleString()} • Neural Confidence: {Math.round(scan.ai_score || 0)}%
                    </p>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <span style={{
                    fontSize: '0.8rem', fontWeight: 700,
                    color: (scan.status === 'AI_GENERATED') ? 'var(--error)' : (scan.status === 'AUTHENTIC' ? 'var(--success)' : 'var(--text-secondary)')
                  }}>
                    {scan.status}
                  </span>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleViewReport(scan.id); }}
                    style={{ background: 'transparent', border: 'none', color: 'var(--primary-color)', cursor: 'pointer', padding: '8px', display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.7rem', fontWeight: 800 }}
                  >
                    <AssessmentIcon sx={{ fontSize: 16 }} /> VIEW REPORT
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleDelete(scan.id); }}
                    style={{ background: 'transparent', border: 'none', color: 'var(--text-secondary)', cursor: 'pointer', padding: '8px' }}
                  >
                    <Delete />
                  </button>
                </div>
              </div>
            ))
          ) : (
            <div style={{
              background: 'var(--card-bg)',
              padding: '3rem',
              borderRadius: '12px',
              border: '1px solid var(--border-color)',
              textAlign: 'center',
              color: 'var(--text-secondary)'
            }}>
              <p style={{ margin: 0, fontSize: '0.9rem' }}>No recent scans available. Start scanning to see your history here.</p>
            </div>
          )}
        </div>
      </section>

      <LinkToCaseModal
        show={showLinkModal}
        onHide={() => setShowLinkModal(false)}
        cases={availableCases}
        onLink={handleAnchorToCase}
        linking={linking}
        darkMode={darkMode}
      />
    </div >
  );
};



// LinkToCaseModal Component - FIXED: Changed </div> to </motion.div>
const LinkToCaseModal = ({ show, onHide, cases, onLink, linking, darkMode }) => {
  if (!show) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(0,0,0,0.85)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 5000,
      backdropFilter: 'blur(10px)'
    }}>
      <div
        style={{
          background: 'var(--background-paper)',
          borderRadius: '24px',
          padding: '2.5rem',
          maxWidth: '450px',
          width: '90%',
          border: '1px solid var(--border-color)',
          color: 'var(--text-primary)'
        }}
      >
        <h3 style={{ margin: '0 0 1.5rem', fontSize: '1.25rem', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '10px' }}>
          <LinkIcon sx={{ color: 'var(--primary-color)' }} /> ANCHOR_EVIDENCE
        </h3>
        <p style={{ fontSize: '0.85rem', opacity: 0.7, marginBottom: '2rem' }}>
          Link this forensic scan directly to an investigation case cluster for neural entity mapping.
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '300px', overflowY: 'auto' }}>
          {cases.length > 0 ? cases.map(c => (
            <button
              key={c.id}
              onClick={() => onLink(c.id)}
              disabled={linking}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                padding: '1.25rem',
                borderRadius: '12px',
                background: 'var(--card-bg)',
                border: '1px solid var(--border-color)',
                cursor: linking ? 'not-allowed' : 'pointer',
                transition: 'all 0.2s',
                textAlign: 'left',
                color: 'inherit',
                opacity: linking ? 0.6 : 1
              }}
              className="hover-card"
            >
              <div style={{ maxWidth: '85%' }}>
                <div style={{ fontWeight: 800, fontSize: '0.9rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{c.title}</div>
                <div style={{ fontSize: '0.7rem', opacity: 0.6, marginTop: '4px' }}>CASE_ID: {c.id} • {c.status}</div>
              </div>
              <Save sx={{ fontSize: 18, opacity: 0.5 }} />
            </button>
          )) : (
            <div style={{ textAlign: 'center', padding: '2rem', opacity: 0.5 }}>
              No forensic cases available.
            </div>
          )}
        </div>

        <button
          onClick={onHide}
          disabled={linking}
          style={{
            width: '100%',
            marginTop: '2rem',
            padding: '14px',
            borderRadius: '12px',
            background: 'transparent',
            border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid #E2E8F0',
            color: 'inherit',
            fontWeight: 700,
            cursor: linking ? 'not-allowed' : 'pointer',
            opacity: linking ? 0.6 : 1
          }}
        >
          {linking ? 'LINKING...' : 'DISMISS'}
        </button>
      </div>
    </div>
  );
}

export default Scan;
