import React, { useState } from 'react';
import { Button, Dialog, DialogTitle, DialogContent, DialogActions, Typography, Alert } from '@mui/material';
import { Delete, Refresh } from '@mui/icons-material';
import CacheManager from '../utils/cacheManager';

/**
 * Cache Clear Button Component
 * Provides UI to manually clear all browser cache
 */
const CacheClearButton = ({ variant = 'outlined', showIcon = true }) => {
  const [open, setOpen] = useState(false);
  const [cacheInfo, setCacheInfo] = useState(null);

  const handleOpen = () => {
    const info = CacheManager.detectOldCache();
    setCacheInfo(info);
    setOpen(true);
  };

  const handleClearCache = async () => {
    setOpen(false);
    await CacheManager.clearAllCache();
  };

  return (
    <>
      <Button
        variant={variant}
        color="warning"
        startIcon={showIcon ? <Delete /> : null}
        onClick={handleOpen}
        sx={{ textTransform: 'none' }}
      >
        Clear All Cache
      </Button>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Clear Browser Cache</DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            This will permanently delete:
          </Typography>
          <ul style={{ marginTop: 8, marginBottom: 16 }}>
            <li>All cached scan data (old scans will disappear)</li>
            <li>Cached JavaScript code (old logic will be removed)</li>
            <li>Browser storage (localStorage, sessionStorage)</li>
            <li>Service workers and HTTP cache</li>
            <li>Cookies (you may need to log in again)</li>
          </ul>

          {cacheInfo && cacheInfo.hasOldData && (
            <Alert severity="warning" sx={{ mb: 2 }}>
              <strong>Old cache detected!</strong>
              <br />
              LocalStorage keys: {cacheInfo.localStorageKeys.length}
              <br />
              SessionStorage keys: {cacheInfo.sessionStorageKeys.length}
              <br />
              Cookies: {cacheInfo.cookieCount}
            </Alert>
          )}

          <Alert severity="info">
            After clearing cache, the page will automatically reload with fresh data from the backend.
          </Alert>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleClearCache} variant="contained" color="error" startIcon={<Refresh />}>
            Clear Cache & Reload
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default CacheClearButton;
