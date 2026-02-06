/**
 * Report Export Utilities for DCATS
 * Provides CSV, JSON, and optimized download functionality
 */

/**
 * Convert report data to CSV format
 * @param {Object} report - Report object from API
 * @returns {string} CSV formatted string
 */
export const exportReportToCSV = (report) => {
  const rows = [];
  
  // Header row
  rows.push(['Field', 'Value']);
  
  // Basic information
  rows.push(['Report ID', report.id || 'N/A']);
  rows.push(['Scan ID', report.scanId || 'N/A']);
  rows.push(['Generated At', new Date(report.createdAt).toLocaleString()]);
  rows.push(['Verdict', report.verdict || 'N/A']);
  rows.push(['AI Score', `${report.aiScore || 0}%`]);
  rows.push(['Confidence', `${report.confidence || 0}%`]);
  
  // Metadata section
  if (report.metadata) {
    rows.push(['', '']); // Empty row for spacing
    rows.push(['=== METADATA ===', '']);
    Object.entries(report.metadata).forEach(([key, value]) => {
      if (typeof value === 'object' && value !== null) {
        rows.push([key, JSON.stringify(value)]);
      } else {
        rows.push([key, String(value)]);
      }
    });
  }
  
  // Detection results
  if (report.detectionResults) {
    rows.push(['', '']);
    rows.push(['=== DETECTION RESULTS ===', '']);
    Object.entries(report.detectionResults).forEach(([key, value]) => {
      rows.push([key, typeof value === 'object' ? JSON.stringify(value) : String(value)]);
    });
  }
  
  // OSINT findings
  if (report.osintFindings && Array.isArray(report.osintFindings)) {
    rows.push(['', '']);
    rows.push(['=== OSINT FINDINGS ===', '']);
    report.osintFindings.forEach((finding, idx) => {
      rows.push([`Finding ${idx + 1}`, JSON.stringify(finding)]);
    });
  }
  
  // Convert to CSV string
  return rows.map(row => 
    row.map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(',')
  ).join('\n');
};

/**
 * Convert report data to JSON format (prettified)
 * @param {Object} report - Report object from API
 * @returns {string} JSON formatted string
 */
export const exportReportToJSON = (report) => {
  return JSON.stringify(report, null, 2);
};

/**
 * Download blob with progress tracking
 * @param {Blob} blob - Data blob to download
 * @param {string} filename - Desired filename
 * @param {Function} onProgress - Progress callback (0-100)
 */
export const downloadWithProgress = (blob, filename, onProgress = null) => {
  return new Promise((resolve, reject) => {
    try {
      // Create object URL
      const url = URL.createObjectURL(blob);
      
      // Create download link
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      link.style.display = 'none';
      document.body.appendChild(link);
      
      // Simulate progress (since direct download doesn't provide progress)
      let progress = 0;
      const interval = setInterval(() => {
        progress += 10;
        if (onProgress) onProgress(Math.min(progress, 90));
        
        if (progress >= 90) {
          clearInterval(interval);
        }
      }, 50);
      
      // Trigger download
      link.click();
      
      // Cleanup
      setTimeout(() => {
        if (onProgress) onProgress(100);
        clearInterval(interval);
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        resolve();
      }, 500);
      
    } catch (error) {
      reject(error);
    }
  });
};

/**
 * Export report as CSV file
 * @param {Object} report - Report object
 * @param {Function} onProgress - Progress callback
 */
export const downloadReportAsCSV = async (report, onProgress = null) => {
  const csvContent = exportReportToCSV(report);
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const filename = `DCATS_Report_${report.id || 'export'}_${Date.now()}.csv`;
  
  await downloadWithProgress(blob, filename, onProgress);
};

/**
 * Export report as JSON file
 * @param {Object} report - Report object
 * @param {Function} onProgress - Progress callback
 */
export const downloadReportAsJSON = async (report, onProgress = null) => {
  const jsonContent = exportReportToJSON(report);
  const blob = new Blob([jsonContent], { type: 'application/json;charset=utf-8;' });
  const filename = `DCATS_Report_${report.id || 'export'}_${Date.now()}.json`;
  
  await downloadWithProgress(blob, filename, onProgress);
};

/**
 * Batch export multiple reports
 * @param {Array} reports - Array of report objects
 * @param {string} format - 'csv' or 'json'
 * @param {Function} onProgress - Progress callback (0-100)
 */
export const batchExportReports = async (reports, format = 'json', onProgress = null) => {
  const total = reports.length;
  let completed = 0;
  
  for (const report of reports) {
    try {
      if (format === 'csv') {
        await downloadReportAsCSV(report, null);
      } else {
        await downloadReportAsJSON(report, null);
      }
      
      completed++;
      if (onProgress) {
        onProgress(Math.floor((completed / total) * 100));
      }
      
      // Small delay to prevent browser throttling
      await new Promise(resolve => setTimeout(resolve, 100));
      
    } catch (error) {
      console.error(`Failed to export report ${report.id}:`, error);
    }
  }
};

/**
 * Generate summary report from multiple scans
 * @param {Array} reports - Array of report objects
 * @returns {Object} Summary statistics
 */
export const generateSummaryReport = (reports) => {
  const summary = {
    totalReports: reports.length,
    aiDetectedCount: 0,
    authenticCount: 0,
    averageConfidence: 0,
    averageAiScore: 0,
    topThreats: [],
    generatedAt: new Date().toISOString()
  };
  
  let totalConfidence = 0;
  let totalAiScore = 0;
  
  reports.forEach(report => {
    if (report.verdict === 'AI_GENERATED') {
      summary.aiDetectedCount++;
    } else if (report.verdict === 'AUTHENTIC') {
      summary.authenticCount++;
    }
    
    totalConfidence += report.confidence || 0;
    totalAiScore += report.aiScore || 0;
  });
  
  summary.averageConfidence = reports.length > 0 ? (totalConfidence / reports.length).toFixed(2) : 0;
  summary.averageAiScore = reports.length > 0 ? (totalAiScore / reports.length).toFixed(2) : 0;
  
  return summary;
};

/**
 * Export summary as PDF-ready HTML
 * @param {Object} summary - Summary object
 * @returns {string} HTML content
 */
export const generateSummaryHTML = (summary) => {
  return `
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>DCATS Summary Report</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
    .container { max-width: 800px; margin: 0 auto; background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
    h1 { color: #8B5CF6; border-bottom: 3px solid #8B5CF6; padding-bottom: 10px; }
    .stat { display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #eee; }
    .stat-label { font-weight: bold; color: #555; }
    .stat-value { color: #333; font-size: 1.2em; }
    .footer { margin-top: 40px; text-align: center; color: #999; font-size: 0.9em; }
  </style>
</head>
<body>
  <div class="container">
    <h1>🛡️ DCATS Forensic Summary Report</h1>
    <div class="stat">
      <span class="stat-label">Total Reports Analyzed:</span>
      <span class="stat-value">${summary.totalReports}</span>
    </div>
    <div class="stat">
      <span class="stat-label">AI Generated Content:</span>
      <span class="stat-value" style="color: #EF4444;">${summary.aiDetectedCount}</span>
    </div>
    <div class="stat">
      <span class="stat-label">Authentic Content:</span>
      <span class="stat-value" style="color: #10B981;">${summary.authenticCount}</span>
    </div>
    <div class="stat">
      <span class="stat-label">Average Confidence:</span>
      <span class="stat-value">${summary.averageConfidence}%</span>
    </div>
    <div class="stat">
      <span class="stat-label">Average AI Score:</span>
      <span class="stat-value">${summary.averageAiScore}%</span>
    </div>
    <div class="footer">
      Generated: ${new Date(summary.generatedAt).toLocaleString()}<br>
      DCATS - Deep Content Authentication & Tracking System
    </div>
  </div>
</body>
</html>
  `;
};

const reportExportUtils = {
  exportReportToCSV,
  exportReportToJSON,
  downloadWithProgress,
  downloadReportAsCSV,
  downloadReportAsJSON,
  batchExportReports,
  generateSummaryReport,
  generateSummaryHTML
};

export default reportExportUtils;
