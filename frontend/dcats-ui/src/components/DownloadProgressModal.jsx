import React from 'react';
import { Close, CheckCircle, Error as ErrorIcon } from '@mui/icons-material';
import '../styles/components/downloadProgress.css';

const DownloadProgressModal = ({ 
  isOpen, 
  onClose, 
  progress, 
  filename, 
  status = 'downloading', // 'downloading', 'success', 'error'
  error = null 
}) => {
  if (!isOpen) return null;

  const getStatusIcon = () => {
    switch (status) {
      case 'success':
        return <CheckCircle sx={{ fontSize: 48, color: '#10B981' }} />;
      case 'error':
        return <ErrorIcon sx={{ fontSize: 48, color: '#EF4444' }} />;
      default:
        return (
          <div className="spinner-container">
            <div className="download-spinner"></div>
          </div>
        );
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'success':
        return 'Download Complete!';
      case 'error':
        return 'Download Failed';
      default:
        return 'Preparing Download...';
    }
  };

  return (
    <div className="download-modal-overlay" onClick={status !== 'downloading' ? onClose : undefined}>
      <div className="download-modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="download-modal-header">
          <h3 className="download-modal-title">Export Report</h3>
          {status !== 'downloading' && (
            <button className="download-modal-close" onClick={onClose}>
              <Close />
            </button>
          )}
        </div>

        <div className="download-modal-body">
          {getStatusIcon()}
          
          <div className="download-status-text">
            <h4>{getStatusText()}</h4>
            {filename && <p className="download-filename">{filename}</p>}
          </div>

          {status === 'downloading' && (
            <div className="download-progress-container">
              <div className="download-progress-bar">
                <div 
                  className="download-progress-fill"
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
              <span className="download-progress-text">{progress}%</span>
            </div>
          )}

          {status === 'error' && error && (
            <div className="download-error-message">
              <p>{error}</p>
            </div>
          )}

          {status === 'success' && (
            <button className="download-done-btn" onClick={onClose}>
              Done
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default DownloadProgressModal;
