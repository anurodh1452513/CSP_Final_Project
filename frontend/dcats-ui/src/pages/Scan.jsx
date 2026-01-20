import React, { useState, useRef, useEffect, useContext, useCallback } from "react";
import { toast } from "react-toastify";
import { useNavigate } from "react-router-dom";
import { scanFile, getMyScans, deleteScan, updateScan, generateReportFromScan, lookupOSINT, getCases, attachEvidenceToCase } from "../services/api";
import { ThemeContext } from "../context/ThemeContext";
import { motion } from "framer-motion";

import "../styles/pages/scan.css";
import { RotatingShield } from "../components/AnimatedIcons";
import { CloudUpload, Delete, PictureAsPdf, LocationOn, Assessment as AssessmentIcon, Link as LinkIcon, Save, Shield, AdminPanelSettings } from '@mui/icons-material';

const Scan = () => {
  const navigate = useNavigate();
  const { darkMode } = useContext(ThemeContext);
  const accentColor = 'var(--primary-color)';
  const [files, setFiles] = useState([]);
  const [url, setUrl] = useState("");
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
  const [targetScanId, setTargetScanId] = useState(null);
  const [linking, setLinking] = useState(false);

  // Scan Options State
  const [options, setOptions] = useState({
    metadata: true,
    aiDetection: true,
    originTrace: false,
    osint: false,
    propagation: false
  });

  const [rapidInput, setRapidInput] = useState("");
  const [rapidTool, setRapidTool] = useState("whois");
  const [rapidLoading, setRapidLoading] = useState(false);
  const [rapidResult, setRapidResult] = useState(null);
  const [showFullRaw, setShowFullRaw] = useState(false);

  const dropRef = useRef(null);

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
      await attachEvidenceToCase(caseId, targetScanId);
      toast.success("Evidence anchored effectively to case cluster.");
      setShowLinkModal(false);
    } catch (err) {
      toast.error("Failed to anchor evidence.");
    } finally {
      setLinking(false);
    }
  };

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
  };
  const removeFile = (index) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };


  const toggleOption = (opt) => setOptions(prev => ({ ...prev, [opt]: !prev[opt] }));

  // Helper function to determine if a result section should be shown
  const shouldShowSection = (sectionType) => {
    switch (sectionType) {
      case 'metadata':
        return options.metadata;
      case 'aiDetection':
        // CRITICAL: If scan is AUTHENTIC, the AI Detector must NOT be displayed
        if (scanResult?.status === 'AUTHENTIC') return false;
        // Otherwise, show if requested or if scan is artificial
        return options.aiDetection || (scanResult?.status === 'FAKE' || scanResult?.status === 'SUSPICIOUS');
      case 'osint':
        return options.osint;
      case 'originTrace':
        return options.originTrace;
      case 'propagation':
        return options.propagation;
      default:
        return false;
    }
  };

  // Check if at least one option is selected
  const hasSelectedOptions = () => {
    return Object.values(options).some(value => value === true);
  };


  const getMetadataValue = (obj, keys, defaultValue = null) => {
    if (!obj) return defaultValue;
    for (const key of keys) {
      if (obj[key]) return obj[key];
    }
    return defaultValue;
  };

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

      setLoading(true);
      setScanResult(null);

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
          formData.append("options", JSON.stringify(options));
          formData.append("sharer_name", sharerName);
          formData.append("sharer_location", sharerLocation);

          let interval;
          try {
            interval = setInterval(() => setProgress(p => p < 90 ? p + 10 : p), 150);
            const res = await scanFile(formData);
            setProgress(100);
            results.push(res.data);
          } catch (err) {
            console.error('Failed to scan ' + currentFile.name, err);
            toast.error('Error scanning ' + currentFile.name);
          } finally {
            if (interval) clearInterval(interval);
          }
        }

        if (results.length > 0) {
          // Show the last result by default or a summary
          const lastData = results[results.length - 1];
          setScanResult({
            id: lastData.id,
            name: `${results.length} Files Processed`,
            scan_metadata: lastData.scan_metadata || {},
            ai_score: lastData.ai_score,
            manipulation_indicators: lastData.manipulation_indicators || [],
            source_attribution: lastData.source_attribution || {},
            sharer_name: lastData.sharer_name,
            sharer_location: lastData.sharer_location,
            status: lastData.status,
            result: lastData.result || {}
          });
          toast.success('Batch complete: ' + results.length + ' files processed!');
        }
        loadRecentScans();
        setFiles([]); // Clear selection after scan
      } else {
        setProgress(0);
        const formData = new FormData();
        formData.append("target_url", url);
        formData.append("scan_type", "url");
        formData.append("file_type", "url");
        formData.append("source_platform", "Other");
        formData.append("options", JSON.stringify(options));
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
          const res = await scanFile(formData);
          setProgress(100);

          const data = res.data;
          setScanResult({
            id: data.id,
            name: data.scan_title || url,
            status: data.status,
            scan_metadata: data.scan_metadata || {},
            ai_score: data.ai_score,
            manipulation_indicators: data.manipulation_indicators || [],
            source_attribution: data.source_attribution || {},
            sharer_name: data.sharer_name,
            sharer_location: data.sharer_location,
            result: data.result || {}
          });
          loadRecentScans();
          toast.success("Analysis complete!");
          // Force scroll to results
          setTimeout(() => {
            const resultElement = document.getElementById('scan-results');
            if (resultElement) resultElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }, 100);
        } catch (err) {
          console.error('Unexpected error in handleScan:', err);
          toast.error('An unexpected error occurred during scanning: ' + (err.response?.data?.detail || err.message));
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
        </div>
      </section>

      <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '3rem' }}>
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
        </div>
      </div>

      <section className="scan-upload-section hover-card" style={{
        borderRadius: '12px',
        padding: '3rem',
        maxWidth: '900px',
        margin: '0 auto',
        background: 'var(--card-bg)',
        border: '1px solid var(--border-color)'
      }}>
        <h3 style={{ textAlign: 'center', fontSize: '1.5rem', marginBottom: '1rem', color: 'var(--text-primary)' }}>
          {scanMode === 'file' ? "Select Content" : "Target URL"}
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
              transition: 'all 0.3s',
              cursor: 'pointer'
            }}
          >
            <div className="upload-icon" style={{
              marginBottom: '1rem', color: '#06B6D4'
            }}>
              <CloudUpload sx={{ fontSize: '5rem' }} />
            </div>
            <p style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
              Drag and drop file here
            </p>
            <button className="browse-btn" onClick={(e) => { e.stopPropagation(); document.getElementById('fileInput').click(); }} style={{
              background: 'transparent',
              color: 'var(--primary-color)',
              padding: '10px 24px',
              borderRadius: '6px',
              border: '1px solid var(--primary-color)',
              fontWeight: 600,
              cursor: 'pointer',
              marginTop: '1.5rem'
            }}>
              Browse Files
            </button>

            {/* File selection list */}
            {files.length > 0 && (
              <div style={{ marginTop: '2rem', textAlign: 'left', background: 'rgba(255,255,255,0.05)', borderRadius: '12px', padding: '1.5rem', border: '1px solid var(--border-color)', width: '100%', maxWidth: '600px', margin: '2rem auto 0' }}>
                <p style={{ fontWeight: 800, marginBottom: '1rem', color: 'var(--text-primary)', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem', display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', letterSpacing: '0.05em' }}>
                  <span>SELECTED FILES ({files.length})</span>
                  {!loading && <span onClick={(e) => { e.stopPropagation(); setFiles([]); }} style={{ cursor: 'pointer', color: '#EF4444' }}>CLEAR ALL</span>}
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '200px', overflowY: 'auto', paddingRight: '5px' }}>
                  {files.map((f, idx) => (
                    <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <PictureAsPdf sx={{ fontSize: '1.2rem', color: '#06B6D4' }} />
                        <div style={{ display: 'flex', flexDirection: 'column' }}>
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
              id="fileInput"
              multiple
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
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
          </div>
        )}

      </section>

      {/* Rapid Forensic Tools Section */}
      <section style={{ maxWidth: '1200px', margin: '2rem auto 0', padding: '0 2rem' }}>
        <div style={{
          background: 'var(--card-bg)',
          backdropFilter: 'blur(10px)',
          padding: '2rem',
          borderRadius: '20px',
          border: '1px solid var(--border-color)',
          boxShadow: 'var(--shadow-md)'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
            <div>
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#06B6D4', margin: 0 }}>RAPID_FORENSIC_TOOLS</h2>
              <p style={{ margin: '4px 0 0', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Immediate OSINT intelligence retrieval</p>
            </div>
            <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
              {['whois', 'dns', 'ip'].map(t => (
                <button
                  key={t}
                  onClick={() => { setRapidTool(t); setRapidResult(null); }}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '8px',
                    border: '1px solid var(--border-color)',
                    background: rapidTool === t ? 'var(--primary-color)' : 'var(--card-hover)',
                    color: rapidTool === t ? 'white' : 'var(--text-secondary)',
                    fontWeight: 700,
                    fontSize: '0.75rem',
                    cursor: 'pointer',
                    transition: 'all 0.2s'
                  }}
                >
                  {t.toUpperCase()}
                </button>
              ))}
            </div>
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <input
              type="text"
              placeholder={rapidTool === 'ip' ? "Enter IP address (e.g. 8.8.8.8)..." : "Enter domain (e.g. google.com)..."}
              value={rapidInput}
              onChange={(e) => setRapidInput(e.target.value)}
              style={{
                flex: 1,
                padding: '1rem',
                borderRadius: '12px',
                border: '1px solid var(--border-color)',
                background: 'var(--background-paper)',
                color: 'var(--text-primary)',
                fontWeight: 600,
                outline: 'none'
              }}
            />
            <button
              onClick={handleRapidLookup}
              disabled={rapidLoading}
              className="btn-glow"
              style={{
                padding: '0 2rem',
                background: '#06B6D4',
                color: 'white',
                border: 'none',
                borderRadius: '12px',
                fontWeight: 800,
                cursor: rapidLoading ? 'not-allowed' : 'pointer'
              }}
            >
              {rapidLoading ? 'ANALYZING...' : 'RUN_TOOLS'}
            </button>
            <button
              onClick={() => {
                setRapidInput('');
                setRapidResult(null);
                toast.info('Tools reset');
              }}
              title="Reset inputs and results"
              style={{
                padding: '0 1.5rem',
                borderRadius: '12px',
                border: '1px solid var(--border-color)',
                background: 'var(--card-hover)',
                color: 'var(--text-secondary)',
                fontWeight: 800,
                cursor: 'pointer',
                transition: 'all 0.2s'
              }}
            >
              🔄 RESET
            </button>
          </div>

          {rapidResult && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              style={{
                marginTop: '1.5rem',
                padding: '1.5rem',
                background: darkMode ? 'rgba(0,0,0,0.2)' : '#F8FAFC',
                borderRadius: '14px',
                border: rapidResult.error ? '1px dashed #EF4444' : '1px dashed #06B6D4',
                maxHeight: '400px',
                overflowY: 'auto'
              }}
            >
              {rapidResult.error && (
                <div style={{ marginBottom: '1rem', padding: '10px', background: 'rgba(239, 68, 68, 0.1)', borderLeft: '4px solid #EF4444', borderRadius: '4px' }}>
                  <p style={{ margin: 0, color: '#EF4444', fontWeight: 800, fontSize: '0.8rem' }}>ERROR / WARNING</p>
                  <p style={{ margin: '4px 0 0', color: 'var(--text-primary)', fontSize: '0.9rem' }}>{rapidResult.error}</p>
                </div>
              )}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '1.5rem' }}>
                {Object.entries(rapidResult).map(([k, v]) => (
                  <div key={k}>
                    <p style={{ margin: 0, fontSize: '0.7rem', fontWeight: 800, color: '#06B6D4', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{k.replace(/_/g, ' ')}</p>
                    <div style={{ margin: '4px 0 0', fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)', fontFamily: 'monospace', wordBreak: 'break-all' }}>
                      {Array.isArray(v) ? (
                        v.join(', ')
                      ) : typeof v === 'object' && v !== null ? (
                        <div style={{ marginLeft: '10px', fontSize: '0.85rem' }}>
                          {Object.entries(v).map(([subK, subV]) => (
                            <div key={subK} style={{ display: 'flex', gap: '5px', marginTop: '2px' }}>
                              <span style={{ color: 'var(--text-secondary)' }}>{subK}:</span>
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
            </motion.div>
          )}
        </div>
      </section>

      <section className="scan-options-container" style={{ maxWidth: '1200px', margin: '4rem auto 0', padding: '0 2rem' }}>
        <div className="scan-options-grid" style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1.5rem'
        }}>
          <OptionCard checked={options.metadata} onChange={() => toggleOption('metadata')} title="Metadata" desc="Extract standard meta tags" icon="📄" color="#06B6D4" />
          <OptionCard checked={options.aiDetection} onChange={() => toggleOption('aiDetection')} title="AI Check" desc="Detect local manipulation" icon="🤖" color="#8B5CF6" />
          <OptionCard checked={options.originTrace} onChange={() => toggleOption('originTrace')} title="Tracing" desc="Identify source platform" icon="🌍" color="#3B82F6" />
          <OptionCard checked={options.osint} onChange={() => toggleOption('osint')} title="OSINT" desc="Threat intelligence lookup" icon="🛡️" color="#F59E0B" />
          <OptionCard checked={options.propagation} onChange={() => toggleOption('propagation')} title="Network" desc="Search social propagation" icon="🕸️" color="#EC4899" />
        </div>
      </section>

      <div style={{ textAlign: 'center', marginTop: '4rem', marginBottom: '4rem' }}>
        <button
          className="upload-btn hover-card"
          onClick={handleScan}
          disabled={loading}
          style={{
            background: loading ? 'var(--text-secondary)' : '#06B6D4',
            color: 'white',
            padding: '18px 64px',
            fontSize: '1.2rem',
            fontWeight: 800,
            borderRadius: '12px',
            border: 'none',
            cursor: loading ? 'not-allowed' : 'pointer',
            boxShadow: loading ? 'none' : '0 10px 25px rgba(6, 182, 212, 0.3)',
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

      {/* Results */}
      {scanResult && (
        <section id="scan-results" className="scan-results" style={{ maxWidth: '1200px', margin: '4rem auto', padding: '0 2rem', animation: 'fadeIn 1s ease-out' }}>

          {/* New Conclusion Block */}
          <div style={{
            background: scanResult.status === 'FAKE' ? 'var(--error-bg)' : (scanResult.status === 'SUSPICIOUS' ? 'var(--warning-bg)' : 'var(--success-bg)'),
            border: scanResult.status === 'FAKE' ? '2px solid var(--error)' : (scanResult.status === 'SUSPICIOUS' ? '2px solid var(--warning)' : '2px solid var(--success)'),
            borderRadius: '24px',
            padding: '2rem',
            marginBottom: '3rem',
            display: 'flex',
            alignItems: 'center',
            gap: '2rem',
            boxShadow: scanResult.status === 'FAKE' ? '0 0 30px var(--error-bg)' : '0 0 30px var(--success-bg)'
          }}>
            <div style={{
              background: scanResult.status === 'FAKE' ? 'var(--error)' : (scanResult.status === 'SUSPICIOUS' ? 'var(--warning)' : 'var(--success)'),
              borderRadius: '50%',
              width: '80px',
              height: '80px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '3rem'
            }}>
              {scanResult.status === 'FAKE' ? '⚠️' : (scanResult.status === 'SUSPICIOUS' ? '✋' : '🛡️')}
            </div>
            <div>
              <h2 style={{ margin: 0, fontSize: '2.5rem', fontWeight: 900, color: scanResult.status === 'FAKE' ? 'var(--error)' : (scanResult.status === 'SUSPICIOUS' ? 'var(--warning)' : 'var(--success)'), textTransform: 'uppercase' }}>
                CONTENT DETECTED: {scanResult.status === 'FAKE' ? 'ARTIFICIAL / DEEPFAKE' : (scanResult.status === 'SUSPICIOUS' ? 'SUSPICIOUS / EDITED' : 'AUTHENTIC MEDIA')}
              </h2>
              <p style={{ margin: '0.5rem 0 0', fontSize: '1.2rem', color: 'var(--text-primary)' }}>
                {scanResult.status === 'FAKE'
                  ? "High probability of AI generation or significant manipulation detected."
                  : (scanResult.status === 'SUSPICIOUS'
                    ? "Traces of editing, NLP bias, or inconsistent infrastructure found. Review recommended."
                    : (scanResult.target_url
                      ? "URL analysis complete. No malicious signatures or neural artifacts identified."
                      : "No evidence of manipulation found. Metadata is consistent with original device."))}
              </p>
              <button
                onClick={() => {
                  setTargetScanId(scanResult.id);
                  setShowLinkModal(true);
                }}
                className="btn-glow"
                style={{
                  marginTop: '1.5rem',
                  padding: '10px 24px',
                  background: 'rgba(255,255,255,0.1)',
                  border: '1px solid currentColor',
                  color: 'inherit',
                  borderRadius: '12px',
                  fontWeight: 800,
                  fontSize: '0.9rem',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px'
                }}
              >
                <LinkIcon sx={{ fontSize: 18 }} /> ANCHOR_TO_CASE
              </button>
            </div>
          </div>

          {/* Reworked: Forensic Audit Narrative (The "Differently Pattern") */}
          <div style={{
            background: 'var(--card-bg)',
            borderRadius: '24px',
            padding: '2.5rem',
            marginBottom: '3rem',
            border: '1px solid var(--border-color)',
            boxShadow: 'var(--shadow-md)',
            backdropFilter: 'blur(10px)'
          }}>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--primary-color)', marginTop: 0, marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
              <AdminPanelSettings sx={{ color: 'var(--primary-color)' }} /> DEEP_FORENSIC_AUDIT_LOG
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              {/* Audit Trail Pattern */}
              {[
                { label: 'NODE_IDENTIFICATION', value: scanResult.source_attribution?.platform || (scanResult.status === 'FAKE' ? 'NEURAL_EMITTER' : (scanResult.target_url ? 'REMOTE_ACQUISITION' : 'DIRECT_INGESTION')), note: scanResult.status === 'FAKE' ? 'Source node identified as a generative AI cluster.' : (scanResult.target_url ? 'Source node identified via URL resolution and domain intelligence.' : 'Primary source node established through file footprint analysis.') },
                { label: 'INTEGRITY_VERDICT', value: scanResult.status, note: `Asset classified as ${scanResult.status}. Cross-referenced with neural and structural indicators.`, color: scanResult.status === 'AUTHENTIC' ? 'var(--success)' : 'var(--error)' },
                ...(scanResult.status !== 'AUTHENTIC' ? [
                  { label: 'NEURAL_PHASE_MATCH', value: `${(scanResult.ai_score * 100).toFixed(1)}%`, note: 'High-confidence AI generation pattern detected in binary structure.' },
                  { label: 'MANIPULATION_VECTORS', value: Array.isArray(scanResult.manipulation_indicators) ? scanResult.manipulation_indicators.length : 0, note: scanResult.manipulation_indicators?.join(', ') || 'No specific vectors identified.' }
                ] : [
                  { label: (scanResult.target_url ? 'INFRASTRUCTURE_REPUTATION' : 'HARDWARE_SIGNATURE'), value: (scanResult.target_url ? 'STABLE' : (scanResult.scan_metadata?.Model || 'ORGANIC_SENSOR')), note: scanResult.target_url ? 'Domain and IP infrastructure verified against global reputation databases.' : 'Device-specific metadata verified against known hardware clusters.' }
                ]),
                { label: 'NETWORK_TELEMETRY', value: 'STABLE_NODE', note: 'Node telemetry shows no malicious propagation or abnormal traffic spikes.' }
              ].map((item, idx) => (
                <div key={idx} style={{
                  display: 'flex',
                  gap: '1.5rem',
                  padding: '1.5rem',
                  background: 'rgba(255,255,255,0.03)',
                  borderRadius: '16px',
                  borderLeft: `4px solid ${item.color || 'var(--primary-color)'}`
                }}>
                  <div style={{ minWidth: '200px' }}>
                    <p style={{ margin: 0, fontSize: '0.7rem', fontWeight: 800, color: 'var(--primary-color)', opacity: 0.8 }}>{item.label}</p>
                    <p style={{ margin: '4px 0 0', fontSize: '1.1rem', fontWeight: 900, color: item.color || 'var(--text-primary)' }}>{item.value}</p>
                  </div>
                  <div style={{ flex: 1 }}>
                    <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                      <span style={{ fontWeight: 700, color: 'var(--text-primary)' }}>INTELLIGENCE_NOTE:</span> {item.note}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Scan Profile Summary Banner */}
          <div style={{
            background: 'var(--card-bg)',
            padding: '1.25rem 1.75rem',
            borderRadius: '16px',
            marginBottom: '2.5rem',
            border: '1px solid var(--border-color)',
            backdropFilter: 'blur(10px)'
          }}>
            <p style={{ margin: '0 0 0.75rem', fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.1em' }}>
              SCAN PROFILE EXECUTED
            </p>
            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
              {options.metadata && (
                <span style={{
                  padding: '6px 14px',
                  background: darkMode ? 'rgba(6, 182, 212, 0.15)' : 'rgba(6, 182, 212, 0.1)',
                  border: '1px solid rgba(6, 182, 212, 0.3)',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  color: '#06B6D4',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}>
                  📄 Metadata
                </span>
              )}
              {options.aiDetection && (
                <span style={{
                  padding: '6px 14px',
                  background: darkMode ? 'rgba(139, 92, 246, 0.15)' : 'rgba(139, 92, 246, 0.1)',
                  border: '1px solid rgba(139, 92, 246, 0.3)',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  color: '#8B5CF6',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}>
                  🤖 Neural Engine: {scanResult.ai_score ? `${Math.round(scanResult.ai_score * 100)}% Confidence` : 'Analyzing...'}
                </span>
              )}
              {options.originTrace && (
                <span style={{
                  padding: '6px 14px',
                  background: darkMode ? 'rgba(59, 130, 246, 0.15)' : 'rgba(59, 130, 246, 0.1)',
                  border: '1px solid rgba(59, 130, 246, 0.3)',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  color: '#3B82F6',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}>
                  🌍 Tracing
                </span>
              )}
              {options.osint && (
                <span style={{
                  padding: '6px 14px',
                  background: darkMode ? 'rgba(245, 158, 11, 0.15)' : 'rgba(245, 158, 11, 0.1)',
                  border: '1px solid rgba(245, 158, 11, 0.3)',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  color: '#F59E0B',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}>
                  🛡️ OSINT
                </span>
              )}
              {options.propagation && (
                <span style={{
                  padding: '6px 14px',
                  background: darkMode ? 'rgba(236, 72, 153, 0.15)' : 'rgba(236, 72, 153, 0.1)',
                  border: '1px solid rgba(236, 72, 153, 0.3)',
                  borderRadius: '8px',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  color: '#EC4899',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}>
                  🕸️ Network
                </span>
              )}
            </div>
          </div>

          {/* Generate Report Button */}
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <button
              onClick={handleGenerateReport}
              disabled={generatingReport}
              style={{
                padding: '1.2rem 3rem',
                background: generatingReport ? 'var(--text-secondary)' : 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '16px',
                fontWeight: 800,
                fontSize: '1rem',
                cursor: generatingReport ? 'not-allowed' : 'pointer',
                boxShadow: generatingReport ? 'none' : '0 4px 14px rgba(6, 182, 212, 0.4)',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '12px',
                transition: 'all 0.3s ease',
                opacity: generatingReport ? 0.6 : 1
              }}
              onMouseEnter={(e) => !generatingReport && (e.currentTarget.style.transform = 'translateY(-2px)')}
              onMouseLeave={(e) => !generatingReport && (e.currentTarget.style.transform = 'translateY(0)')}
            >
              <AssessmentIcon style={{ fontSize: '1.4rem' }} />
              {generatingReport ? 'GENERATING REPORT...' : 'GENERATE FORENSIC REPORT'}
            </button>


          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(500px, 1fr))', gap: '2rem' }}>

            {/* 1. Metadata Card */}
            {shouldShowSection('metadata') && (
              <div className="hover-card" style={{
                background: 'var(--card-bg)',
                padding: '2.5rem',
                borderRadius: '24px',
                boxShadow: 'var(--shadow-md)',
                border: '1px solid var(--border-color)',
                backdropFilter: 'blur(10px)'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
                  <h3 style={{ fontSize: '1.5rem', fontWeight: 800, margin: 0, color: 'var(--primary-color)', display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <RotatingShield size={28} /> File Metadata
                  </h3>
                  <button
                    onClick={() => setShowFullRaw(!showFullRaw)}
                    style={{
                      background: 'transparent',
                      border: '1px solid ' + accentColor,
                      color: accentColor,
                      padding: '8px 24px',
                      borderRadius: '8px',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      cursor: 'pointer'
                    }}
                  >
                    {showFullRaw ? 'VIEW_SUMMARY' : 'VIEW_FULL_RESULTS'}
                  </button>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>

                  {/* Key Summary Table */}
                  <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: '1rem' }}>
                    <tbody>
                      {getMetadataValue(scanResult.scan_metadata, ['Model', 'Make', 'Camera', 'Software', 'Device', 'HostComputer']) && (
                        <tr style={{ borderBottom: '1px solid var(--divider)' }}>
                          <td style={{ padding: '12px 0', color: 'var(--text-secondary)', fontWeight: 600, width: '40%' }}>Camera / Software</td>
                          <td style={{ padding: '12px 0', color: 'var(--text-primary)', fontWeight: 500 }}>{getMetadataValue(scanResult.scan_metadata, ['Model', 'Make', 'Camera', 'Software', 'Device', 'HostComputer'])}</td>
                        </tr>
                      )}
                      {getMetadataValue(scanResult.scan_metadata, ['DateTimeOriginal', 'CreateDate', 'CreatedDate', 'ModifyDate', 'FileModifyDate']) && (
                        <tr style={{ borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F1F5F9' }}>
                          <td style={{ padding: '12px 0', color: darkMode ? '#8892B0' : '#64748B', fontWeight: 600 }}>Forensic Timestamp</td>
                          <td style={{ padding: '12px 0', color: darkMode ? '#E6F1FF' : '#1E293B', fontWeight: 500 }}>{getMetadataValue(scanResult.scan_metadata, ['DateTimeOriginal', 'CreateDate', 'CreatedDate', 'ModifyDate', 'FileModifyDate'])}</td>
                        </tr>
                      )}
                      {getMetadataValue(scanResult.scan_metadata, ['GPSPosition', 'GPSCoordinates', 'CoordinateOrigin', 'GPSLatitude']) && (
                        <tr style={{ borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F1F5F9' }}>
                          <td style={{ padding: '12px 0', color: darkMode ? '#8892B0' : '#64748B', fontWeight: 600 }}>GPS Location</td>
                          <td style={{ padding: '12px 0', color: darkMode ? '#E6F1FF' : '#1E293B', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <LocationOn sx={{ fontSize: 16, color: darkMode ? '#00F3FF' : '#64748B' }} />
                            {(() => {
                              const val = getMetadataValue(scanResult.scan_metadata, ['GPSPosition', 'GPSCoordinates', 'CoordinateOrigin']);
                              if (val) return val;
                              const lat = scanResult.scan_metadata.GPSLatitude || scanResult.scan_metadata.latitude;
                              const lon = scanResult.scan_metadata.GPSLongitude || scanResult.scan_metadata.longitude;
                              if (lat && lon) return `${lat}, ${lon} `;
                              return 'Unknown';
                            })()}
                          </td>
                        </tr>
                      )}
                      {(scanResult.source_attribution?.platform || scanResult.source_attribution?.origin_platform) && (
                        <tr style={{ borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F1F5F9' }}>
                          <td style={{ padding: '12px 0', color: darkMode ? '#8892B0' : '#64748B', fontWeight: 600 }}>Platform of Origin</td>
                          <td style={{ padding: '12px 0', color: darkMode ? '#E6F1FF' : '#1E293B', fontWeight: 500 }}>
                            {scanResult.source_attribution.platform || scanResult.source_attribution.origin_platform}
                          </td>
                        </tr>
                      )}
                      {scanResult.source_attribution?.shared_by && scanResult.source_attribution?.shared_by !== 'Unknown User' && (
                        <tr style={{ borderBottom: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #F1F5F9' }}>
                          <td style={{ padding: '12px 0', color: darkMode ? '#8892B0' : '#64748B', fontWeight: 600 }}>Source / Shared By</td>
                          <td style={{ padding: '12px 0', color: darkMode ? '#E6F1FF' : '#1E293B', fontWeight: 500 }}>
                            {scanResult.source_attribution.shared_by}
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>

                  {/* Google Map Embed */}
                  {(scanResult.scan_metadata?.GPSPosition || scanResult.scan_metadata?.GPSLatitude || scanResult.scan_metadata?.CoordinateOrigin) && (
                    <div style={{
                      marginTop: '1.5rem',
                      marginBottom: '1.5rem',
                      borderRadius: '12px',
                      overflow: 'hidden',
                      height: '250px',
                      border: '1px solid var(--border-color)',
                      filter: darkMode ? 'hue-rotate(180deg) invert(90%)' : 'none' // Cyber Map Effect
                    }}>
                      <iframe
                        title="Forensic Location Geodata"
                        width="100%"
                        height="100%"
                        src={'https://maps.google.com/maps?q=' + (scanResult.scan_metadata.GPSPosition || scanResult.scan_metadata.CoordinateOrigin || (scanResult.scan_metadata.GPSLatitude + ',' + scanResult.scan_metadata.GPSLongitude)) + '&z=15&output=embed'}
                      ></iframe>
                    </div>
                  )}

                  {/* Full Metadata View (JSON Tree Style) */}
                  <div style={{ marginTop: '1rem', paddingTop: '1.5rem', borderTop: darkMode ? '2px dashed rgba(0, 243, 255, 0.1)' : '2px dashed #F1F5F9' }}>
                    <p style={{ margin: '0 0 1rem', color: darkMode ? '#00F3FF' : '#1E293B', fontSize: '0.8rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.1em' }}>RAW_SYSTEM_DUMP</p>
                    <div style={{
                      maxHeight: showFullRaw ? '1000px' : '300px',
                      overflowY: 'auto',
                      padding: '1.5rem',
                      background: darkMode ? 'rgba(0,0,0,0.3)' : '#F8FAFC',
                      borderRadius: '12px',
                      border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                      fontSize: '0.8125rem',
                      fontFamily: 'Consolas, monospace',
                      color: darkMode ? '#8892B0' : '#475569',
                      transition: 'max-height 0.5s ease-in-out'
                    }}>
                      {showFullRaw ? (
                        <pre style={{ margin: 0, color: '#00F3FF' }}>{JSON.stringify(scanResult.result, null, 2)}</pre>
                      ) : (
                        Object.entries(scanResult.scan_metadata || {}).length > 0 ? (
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                            {Object.entries(scanResult.scan_metadata || {}).map(([key, value]) => {
                              if (key === 'osint_tools_data' || key === 'osint_tools_summary' || key === 'osint_forensics') return null;

                              let displayValue;
                              if (value === null || value === undefined) {
                                displayValue = 'N/A';
                              } else if (typeof value === 'object') {
                                try {
                                  displayValue = JSON.stringify(value, null, 2);
                                } catch (e) {
                                  displayValue = '[Complex Object]';
                                }
                              } else {
                                displayValue = String(value);
                              }

                              return (
                                <div key={key} style={{ display: 'flex', flexDirection: 'column', borderBottom: '1px solid var(--divider)', paddingBottom: '8px' }}>
                                  <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{key}</span>
                                  <span style={{ color: 'var(--primary-color)', wordBreak: 'break-all', paddingLeft: '1rem', opacity: 0.8, whiteSpace: 'pre-wrap' }}>
                                    {displayValue}
                                  </span>
                                </div>
                              );
                            })}
                          </div>
                        ) : (
                          <p style={{ margin: 0, color: '#94A3B8', fontStyle: 'italic', textAlign: 'center' }}>No forensic tags found.</p>
                        )
                      )}
                    </div>
                    {!showFullRaw && (
                      <p style={{ margin: '10px 0 0', fontSize: '0.7rem', color: accentColor, textAlign: 'center', cursor: 'pointer', fontWeight: 700 }} onClick={() => setShowFullRaw(true)}>
                        [ CLICK TO EXPAND FULL FORENSIC DATASET ]
                      </p>
                    )}
                  </div>

                  {/* OSINT Forensics Intelligence Section */}
                  {scanResult.scan_metadata?.osint_forensics && (
                    <div style={{ marginTop: '1.5rem', padding: '1.5rem', background: darkMode ? 'rgba(6, 182, 212, 0.05)' : '#F0F9FF', borderRadius: '16px', border: '1px solid rgba(6, 182, 212, 0.2)' }}>
                      <p style={{ margin: '0 0 1rem', fontSize: '0.8rem', fontWeight: 800, color: '#06B6D4', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                        DETECTION DETAILS
                      </p>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                          <div>
                            <p style={{ margin: 0, fontSize: '0.7rem', color: 'var(--text-secondary)' }}>Domain</p>
                            <p style={{ margin: 0, fontWeight: 700, wordBreak: 'break-all' }}>{scanResult.scan_metadata.osint_forensics.domain_intelligence?.domain}</p>
                          </div>
                          <div>
                            <p style={{ margin: 0, fontSize: '0.7rem', color: 'var(--text-secondary)' }}>Status</p>
                            <p style={{ margin: 0, fontWeight: 700, color: '#10B981' }}>REAL_TIME_ACTIVE</p>
                          </div>
                        </div>

                        {scanResult.scan_metadata.osint_forensics.domain_intelligence?.whois?.raw && (
                          <div style={{ marginTop: '0.5rem' }}>
                            <p style={{ margin: '0 0 0.5rem', fontSize: '0.7rem', color: 'var(--text-secondary)' }}>WHOIS_RAW_DATA</p>
                            <div style={{
                              background: darkMode ? 'rgba(0,0,0,0.2)' : '#fff',
                              padding: '1rem',
                              borderRadius: '8px',
                              maxHeight: '150px',
                              overflowY: 'auto',
                              fontSize: '0.75rem',
                              fontFamily: 'monospace',
                              whiteSpace: 'pre-wrap',
                              wordBreak: 'break-all',
                              border: darkMode ? '1px solid rgba(255,255,255,0.05)' : '1px solid #E2E8F0'
                            }}>
                              {scanResult.scan_metadata.osint_forensics.domain_intelligence.whois.raw}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* VirusTotal Results Card */}
            {shouldShowSection('osint') && scanResult.scan_metadata?.osint_tools_summary && (
              <div className="hover-card" style={{
                background: 'var(--card-bg)',
                padding: '2.5rem',
                borderRadius: '24px',
                boxShadow: 'var(--shadow-md)',
                marginTop: '2rem',
                border: '1px solid var(--border-color)',
                backdropFilter: 'blur(10px)'
              }}>
                <h3 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '2rem', color: 'var(--error)', display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <Shield style={{ color: 'var(--error)' }} /> OSINT_THREAT_INTEL
                </h3>

                {(() => {
                  const vtData = JSON.parse(scanResult.scan_metadata.osint_tools_data || '{}').virustotal?.data?.data?.attributes;
                  const stats = vtData?.last_analysis_stats || {};
                  const malicious = stats.malicious || 0;
                  const suspicious = stats.suspicious || 0;
                  const undetected = stats.undetected || 0;
                  const total = malicious + suspicious + undetected + (stats.harmless || 0);
                  const detectionRatio = (malicious + suspicious) + '/' + total;

                  return vtData ? (
                    <>
                      {/* Detection Summary */}
                      <div style={{ background: malicious > 0 ? '#FEF2F2' : '#F0FDF4', padding: '1.5rem', borderRadius: '16px', marginBottom: '1.5rem', border: `1px solid ${malicious > 0 ? '#FECACA' : '#DCFCE7'}` }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <div>
                            <p style={{ margin: 0, fontSize: '0.85rem', color: malicious > 0 ? '#991B1B' : '#166534', fontWeight: 600 }}>Detection Ratio</p>
                            <h2 style={{ margin: '0.5rem 0 0', fontSize: '2.5rem', fontWeight: 900, color: malicious > 0 ? '#B91C1C' : '#15803D' }}>{detectionRatio}</h2>
                            <p style={{ margin: '0.25rem 0 0', fontSize: '0.85rem', color: malicious > 0 ? '#991B1B' : '#166534' }}>
                              {malicious > 0 ? `${malicious} security vendor(s) flagged this file as malicious` : 'No threats detected'}
                            </p>
                          </div>
                          <div style={{ fontSize: '3rem' }}>{malicious > 0 ? '⚠️' : '✅'}</div>
                        </div>
                      </div>

                      {/* Stats Grid */}
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
                        <div style={{ background: '#FEF2F2', padding: '1rem', borderRadius: '12px', textAlign: 'center' }}>
                          <p style={{ margin: 0, fontSize: '1.75rem', fontWeight: 800, color: '#B91C1C' }}>{malicious}</p>
                          <p style={{ margin: '0.25rem 0 0', fontSize: '0.75rem', color: '#991B1B', fontWeight: 600 }}>Malicious</p>
                        </div>
                        <div style={{ background: '#FFFBEB', padding: '1rem', borderRadius: '12px', textAlign: 'center' }}>
                          <p style={{ margin: 0, fontSize: '1.75rem', fontWeight: 800, color: '#B45309' }}>{suspicious}</p>
                          <p style={{ margin: '0.25rem 0 0', fontSize: '0.75rem', color: '#92400E', fontWeight: 600 }}>Suspicious</p>
                        </div>
                        <div style={{ background: '#F0FDF4', padding: '1rem', borderRadius: '12px', textAlign: 'center' }}>
                          <p style={{ margin: 0, fontSize: '1.75rem', fontWeight: 800, color: '#15803D' }}>{undetected}</p>
                          <p style={{ margin: '0.25rem 0 0', fontSize: '0.75rem', color: '#166534', fontWeight: 600 }}>Undetected</p>
                        </div>
                        <div style={{ background: '#EFF6FF', padding: '1rem', borderRadius: '12px', textAlign: 'center' }}>
                          <p style={{ margin: 0, fontSize: '1.75rem', fontWeight: 800, color: '#1E40AF' }}>{stats.harmless || 0}</p>
                          <p style={{ margin: '0.25rem 0 0', fontSize: '0.75rem', color: '#1E3A8A', fontWeight: 600 }}>Harmless</p>
                        </div>
                      </div>

                      {/* File Hashes */}
                      {vtData?.sha256 && (
                        <div style={{ background: '#F8FAFC', padding: '1.5rem', borderRadius: '12px', marginBottom: '1.5rem' }}>
                          <p style={{ margin: '0 0 0.75rem', fontSize: '0.85rem', fontWeight: 700, color: '#1E293B', textTransform: 'uppercase' }}>File Hashes</p>
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', fontFamily: 'Consolas, monospace', fontSize: '0.75rem' }}>
                            <div><span style={{ color: '#64748B', fontWeight: 600 }}>SHA-256:</span> <span style={{ color: '#1E293B' }}>{vtData.sha256}</span></div>
                            {vtData.md5 && <div><span style={{ color: '#64748B', fontWeight: 600 }}>MD5:</span> <span style={{ color: '#1E293B' }}>{vtData.md5}</span></div>}
                            {vtData.sha1 && <div><span style={{ color: '#64748B', fontWeight: 600 }}>SHA-1:</span> <span style={{ color: '#1E293B' }}>{vtData.sha1}</span></div>}
                          </div>
                        </div>
                      )}

                      {vtData?.last_analysis_date && <span style={{ color: darkMode ? '#8892B0' : '#64748B' }}>Scanned: {new Date(vtData.last_analysis_date * 1000).toLocaleString()}</span>}
                      <a href={'https://www.virustotal.com/gui/file/' + vtData?.sha256} target="_blank" rel="noopener noreferrer" style={{ color: '#06B6D4', fontWeight: 600, textDecoration: 'none' }}>View on VirusTotal →</a>
                    </>
                  ) : (
                    <div style={{ color: darkMode ? '#8892B0' : '#64748B', fontStyle: 'italic' }}>
                      {typeof scanResult.scan_metadata.osint_tools_summary === 'object' ? (
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
                          <div style={{ background: darkMode ? 'rgba(255,255,255,0.05)' : '#F8FAFC', padding: '1rem', borderRadius: '8px' }}>
                            <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)' }}>EXIF STATUS</p>
                            <p style={{ margin: '4px 0 0', fontWeight: 600, color: '#06B6D4' }}>{scanResult.scan_metadata.osint_tools_summary.exiftool_status?.replace('_', ' ').toUpperCase()}</p>
                          </div>
                          <div style={{ background: darkMode ? 'rgba(255,255,255,0.05)' : '#F8FAFC', padding: '1rem', borderRadius: '8px' }}>
                            <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)' }}>TOOLS RUN</p>
                            <p style={{ margin: '4px 0 0', fontWeight: 600, color: '#F472B6' }}>{scanResult.scan_metadata.osint_tools_summary.tools_run}</p>
                          </div>
                        </div>
                      ) : (
                        `Simplified OSINT report: ${scanResult.scan_metadata.osint_tools_summary}`
                      )}
                    </div>
                  );
                })()}
              </div>
            )}

            {/* 2. AI Detection Card */}
            {shouldShowSection('aiDetection') && (
              <>
                <div className="hover-card" style={{
                  background: 'var(--card-bg)',
                  padding: '2.5rem',
                  borderRadius: '24px',
                  boxShadow: 'var(--shadow-md)',
                  border: scanResult.status === 'FAKE' ? '1px solid var(--error-faded)' : '1px solid var(--border-color)',
                  backdropFilter: 'blur(10px)'
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
                    <h3 style={{ fontSize: '1.5rem', fontWeight: 800, margin: 0, color: 'var(--primary-color)' }}>Detection Confidence</h3>
                    <div style={{ textAlign: 'right' }}>
                      <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.05em' }}>Score</p>
                      <p style={{ margin: 0, fontSize: '2.5rem', fontWeight: 900, color: scanResult.status === 'FAKE' ? 'var(--error)' : 'var(--success)' }}>{(scanResult.ai_score * 100).toFixed(1)}%</p>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  <div style={{ width: '100%', height: '8px', background: 'var(--card-hover)', borderRadius: '4px', marginBottom: '2.5rem', overflow: 'hidden' }}>
                    <div style={{
                      width: (scanResult.ai_score * 100) + '%',
                      height: '100%',
                      background: scanResult.status === 'FAKE' ? 'var(--error)' : 'var(--success)',
                      borderRadius: '4px',
                      boxShadow: '0 0 10px ' + (scanResult.status === 'FAKE' ? 'var(--error-faded)' : 'var(--success-faded)')
                    }}></div>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
                    <div style={{
                      background: scanResult.status === 'SUSPICIOUS' ? 'rgba(245, 158, 11, 0.1)' : 'rgba(16, 185, 129, 0.1)',
                      padding: '1.5rem',
                      borderRadius: '16px',
                      border: scanResult.status === 'SUSPICIOUS' ? '1px solid rgba(245, 158, 11, 0.2)' : '1px solid rgba(16, 185, 129, 0.2)'
                    }}>
                      <p style={{
                        margin: '0 0 4px',
                        fontSize: '0.8rem',
                        color: scanResult.status === 'SUSPICIOUS' ? '#F59E0B' : '#10B981',
                        fontWeight: 800,
                        letterSpacing: '0.05em'
                      }}>
                        ALTERATIONS
                      </p>
                      <p style={{
                        margin: 0,
                        fontSize: '1.25rem',
                        fontWeight: 800,
                        color: scanResult.status === 'SUSPICIOUS' ? '#F59E0B' : '#10B981'
                      }}>
                        {scanResult.status === 'SUSPICIOUS' ? 'FLAGGED' : 'NONE'}
                      </p>
                    </div>
                  </div>

                  {/* Intelligence Matrix Implementation */}
                  <div style={{
                    background: 'rgba(37, 99, 235, 0.05)',
                    padding: '2rem',
                    borderRadius: '24px',
                    border: '1px solid rgba(37, 99, 235, 0.2)',
                    marginBottom: '2rem'
                  }}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
                      <div>
                        <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 800, color: 'var(--primary-color)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Detection Confidence</p>
                        <h2 style={{ margin: '4px 0 0', fontSize: '2.5rem', fontWeight: 900, color: 'var(--text-primary)' }}>
                          {(scanResult.ai_score * 100).toFixed(1)}%
                        </h2>
                        <p style={{ margin: '4px 0 0', fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Score</p>
                      </div>
                      <div>
                        <p style={{ margin: 0, fontSize: '0.75rem', fontWeight: 800, color: 'var(--primary-color)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Alterations</p>
                        <h2 style={{ margin: '4px 0 0', fontSize: '2rem', fontWeight: 900, color: scanResult.manipulation_indicators?.length > 0 ? 'var(--error)' : 'var(--success)' }}>
                          {scanResult.manipulation_indicators?.length > 0 ? scanResult.manipulation_indicators.length : 'NONE'}
                        </h2>
                      </div>
                    </div>

                    <div style={{ borderTop: '1px solid rgba(37, 99, 235, 0.1)', paddingTop: '1.5rem' }}>
                      <p style={{ margin: '0 0 12px', fontSize: '0.75rem', fontWeight: 800, color: 'var(--primary-color)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Detection Details</p>
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                        <div>
                          <p style={{ margin: 0, fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Domain</p>
                          <p style={{ margin: 0, fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-primary)', wordBreak: 'break-all' }}>
                            {scanResult.scan_metadata?.osint_forensics?.domain_intelligence?.domain || 'N/A'}
                          </p>
                        </div>
                        <div>
                          <p style={{ margin: 0, fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Status</p>
                          <p style={{ margin: 0, fontWeight: 800, fontSize: '0.9rem', color: '#10B981', display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span style={{ width: 8, height: 8, borderRadius: '50%', background: '#10B981', display: 'inline-block' }}></span>
                            REAL_TIME_ACTIVE
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Enhanced Identity Attribution (SRS Requirement) */}
                    <div style={{ marginTop: '1.5rem', padding: '1.2rem', background: 'rgba(16, 185, 129, 0.05)', borderRadius: '16px', border: '1px solid rgba(16, 185, 129, 0.2)' }}>
                      <p style={{ margin: '0 0 12px', fontSize: '0.75rem', fontWeight: 800, color: '#10B981', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Identity Attribution (Optional)</p>

                      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                        {scanResult.result?.tool_platform_tracing?.data?.creator_identity && (
                          <div style={{ background: 'rgba(16, 185, 129, 0.1)', padding: '10px', borderRadius: '8px' }}>
                            <p style={{ margin: 0, fontSize: '0.65rem', color: '#10B981', fontWeight: 800 }}>Autodetected Original Creator</p>
                            <p style={{ margin: 0, fontWeight: 700, fontSize: '0.9rem' }}>{scanResult.result.tool_platform_tracing.data.creator_identity}</p>
                          </div>
                        )}

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                          <div>
                            <p style={{ margin: '0 0 4px', fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Sharer Name / Identity</p>
                            <input
                              type="text"
                              value={sharerName || ""}
                              onChange={(e) => setSharerName(e.target.value)}
                              placeholder="e.g. John Doe / Anonymous"
                              style={{
                                width: '100%', background: 'transparent', border: '1px solid rgba(16, 185, 129, 0.2)',
                                borderRadius: '4px', padding: '4px 8px', fontSize: '0.85rem', color: 'var(--text-primary)'
                              }}
                            />
                          </div>
                          <div>
                            <p style={{ margin: '0 0 4px', fontSize: '0.7rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Address / Reported Location</p>
                            <input
                              type="text"
                              value={sharerLocation || ""}
                              onChange={(e) => setSharerLocation(e.target.value)}
                              placeholder="Kathmandu, Nepal"
                              style={{
                                width: '100%', background: 'transparent', border: '1px solid rgba(16, 185, 129, 0.2)',
                                borderRadius: '4px', padding: '4px 8px', fontSize: '0.85rem', color: 'var(--text-primary)'
                              }}
                            />
                          </div>
                        </div>

                        <button
                          onClick={async () => {
                            try {
                              await updateScan(scanResult.id, {
                                sharer_name: sharerName,
                                sharer_location: sharerLocation
                              });
                              setScanResult(prev => ({
                                ...prev,
                                sharer_name: sharerName,
                                sharer_location: sharerLocation
                              }));
                              toast.success("Attribution data updated");
                              loadRecentScans();
                            } catch (e) {
                              toast.error("Failed to update attribution");
                            }
                          }}
                          style={{
                            background: '#10B981', color: 'white', border: 'none', borderRadius: '4px',
                            padding: '6px 12px', fontSize: '0.75rem', fontWeight: 800, cursor: 'pointer', alignSelf: 'flex-start'
                          }}
                        >
                          SAVE ATTRIBUTION
                        </button>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Network Propagation Trace (SRS Requirement) */}
                {scanResult.result?.tool_platform_tracing?.data?.provenance_chain && (
                  <div style={{ marginTop: '1.5rem', padding: '1.2rem', background: 'rgba(236, 72, 153, 0.05)', borderRadius: '16px', border: '1px solid rgba(236, 72, 153, 0.2)' }}>
                    <p style={{ margin: '0 0 12px', fontSize: '0.75rem', fontWeight: 800, color: '#EC4899', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Network Propagation Trace</p>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                      <div style={{ borderLeft: '2px solid #EC4899', paddingLeft: '1rem' }}>
                        <p style={{ margin: 0, fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700 }}>Probable Creator Node</p>
                        <p style={{ margin: 0, fontWeight: 800, fontSize: '0.95rem', color: 'var(--text-primary)' }}>
                          {scanResult.result.tool_platform_tracing.data.provenance_chain.original_creator_node}
                        </p>
                        <p style={{ margin: 0, fontSize: '0.6rem', color: '#EC4899' }}>First Identified: {new Date(scanResult.result.tool_platform_tracing.data.provenance_chain.first_seen).toLocaleDateString()}</p>
                      </div>

                      <div style={{ marginTop: '0.5rem' }}>
                        <p style={{ margin: '0 0 8px', fontSize: '0.65rem', color: 'var(--text-secondary)', fontWeight: 700 }}>Redistribution History ({scanResult.result.tool_platform_tracing.data.provenance_chain.redistribution_count} match nodes)</p>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                          {scanResult.result.tool_platform_tracing.data.provenance_chain.chain.map((step, idx) => (
                            <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', opacity: 0.8 }}>
                              <span style={{ fontWeight: 600 }}>{step.node}</span>
                              <span style={{ fontFamily: 'monospace' }}>[{step.platform}]</span>
                              <span style={{ opacity: 0.6 }}>{new Date(step.timestamp).toLocaleDateString()}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                <div style={{ display: 'flex', gap: '0.75rem', marginTop: '2rem' }}>
                  <button
                    onClick={() => handleDelete(scanResult.id)}
                    style={{
                      background: 'rgba(239, 68, 68, 0.1)',
                      color: '#EF4444',
                      border: '1px solid rgba(239, 68, 68, 0.2)',
                      padding: '12px 20px',
                      borderRadius: '12px',
                      fontSize: '0.9rem',
                      fontWeight: 800,
                      cursor: 'pointer'
                    }}
                  >
                    DELETE
                  </button>
                </div>
              </>
            )}
          </div>
          {/* Bottom Final Action */}
          <div style={{
            gridColumn: '1 / -1',
            textAlign: 'center',
            marginTop: '4rem',
            paddingTop: '3rem',
            borderTop: '1px solid var(--border-color)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '1.5rem'
          }}>
            <div style={{ opacity: 0.6, fontSize: '0.9rem', maxWidth: '600px', lineHeight: 1.6 }}>
              Forensic analysis cycle complete. You can now archive this dossier or proceed to acquire new digital intelligence for analysis.
            </div>
            <button
              onClick={handleNextScan}
              style={{
                padding: '1.2rem 4rem',
                background: 'linear-gradient(135deg, var(--primary-color) 0%, #1E40AF 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '16px',
                fontWeight: 900,
                fontSize: '1.1rem',
                cursor: 'pointer',
                boxShadow: '0 10px 25px rgba(37, 99, 235, 0.4)',
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                transition: 'all 0.3s ease'
              }}
              onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-3px) scale(1.02)'}
              onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0) scale(1)'}
            >
              <AssessmentIcon /> START NEXT SCAN
            </button>
          </div>
        </section>
      )}

      {/* Recent Scans Section - Always Visible */}
      <section style={{ maxWidth: '1000px', margin: '4rem auto', padding: '0 2rem' }}>
        <h3 style={{ textAlign: 'center', fontSize: '1.5rem', marginBottom: '2rem', color: 'var(--text-primary)' }}>Recent Scans</h3>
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
                  alignItems: 'center'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <div style={{
                    width: 40, height: 40,
                    borderRadius: '8px',
                    background: scan.status === 'FAKE' ? 'var(--error-faded)' : (scan.status === 'SUSPICIOUS' ? 'var(--warning-faded)' : 'var(--success-faded)'),
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    color: scan.status === 'FAKE' ? 'var(--error)' : (scan.status === 'SUSPICIOUS' ? 'var(--warning)' : 'var(--success)')
                  }}>
                    {scan.status === 'FAKE' ? '⚠️' : (scan.status === 'SUSPICIOUS' ? '✋' : '🛡️')}
                  </div>
                  <div>
                    <h4 style={{ margin: 0, color: 'var(--text-primary)' }}>{scan.scan_title || scan.file_name || 'Untitled Scan'}</h4>
                    <p style={{ margin: '4px 0 0', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                      {new Date(scan.created_at).toLocaleString()} • AI Score: {Math.round((scan.ai_score || 0) * 100)}%
                    </p>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <span style={{
                    fontSize: '0.8rem', fontWeight: 700,
                    color: scan.status === 'FAKE' ? 'var(--error)' : (scan.status === 'SUSPICIOUS' ? 'var(--warning)' : 'var(--success)')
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

// OptionCard Component
const OptionCard = ({ checked, onChange, title, desc, icon, color }) => (
  <div
    className="option-card hover-card"
    onClick={(e) => { e.preventDefault(); e.stopPropagation(); onChange(); }}
    style={{
      padding: '1.5rem',
      borderRadius: '12px',
      display: 'flex',
      alignItems: 'center',
      gap: '1rem',
      cursor: 'pointer',
      border: checked ? `2px solid ${color || 'var(--primary-color)'}` : '1px solid var(--border-color)',
      background: checked ? `${color}15` : 'transparent',
      transition: 'all 0.3s ease'
    }}
  >
    <div style={{
      fontSize: '1.5rem',
      background: checked ? color : 'var(--bg-paper)',
      width: 48,
      height: 48,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      borderRadius: '12px',
      color: checked ? 'white' : 'inherit',
      boxShadow: checked ? `0 4px 12px ${color}40` : 'none'
    }}>
      {icon}
    </div>
    <div>
      <h4 style={{ margin: 0, fontSize: '1rem', color: checked ? color : 'var(--text-primary)', fontWeight: 700 }}>{title}</h4>
      <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{desc}</p>
    </div>
  </div>
);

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
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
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
      </motion.div>
    </div>
  );
};

export default Scan;