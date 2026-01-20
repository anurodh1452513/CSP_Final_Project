import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  LinearProgress,
  Alert
} from '@mui/material';
import {
  Assessment as AssessmentIcon,
  Security as SecurityIcon,
  Search as SearchIcon,
  Folder as FolderIcon
} from '@mui/icons-material';
import api from '../services/api';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await api.get('/dashboard/');
      setDashboardData(response.data);
    } catch (error) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <LinearProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Alert severity="error">{error}</Alert>
      </Container>
    );
  }

  const metrics = dashboardData?.metrics || {};
  const systemStatus = dashboardData?.systemStatus || {};

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Intelligence Dashboard
      </Typography>

      {/* Key Metrics */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <SearchIcon color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Scans
                  </Typography>
                  <Typography variant="h4">
                    {metrics.totalScans || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <SecurityIcon color="error" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    AI Detected
                  </Typography>
                  <Typography variant="h4">
                    {metrics.aiDetected || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <AssessmentIcon color="success" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Verified Authentic
                  </Typography>
                  <Typography variant="h4">
                    {metrics.verifiedAuthentic || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <FolderIcon color="warning" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Cases
                  </Typography>
                  <Typography variant="h4">
                    {metrics.activeCases || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* System Status */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              System Status
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" color="textSecondary">
                Health: <span style={{ color: systemStatus.health === 'OPTIMAL' ? 'green' : 'red' }}>
                  {systemStatus.health || 'UNKNOWN'}
                </span>
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Uptime: {systemStatus.uptime || 'N/A'}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Memory: {systemStatus.memory || 'N/A'}
              </Typography>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Activity
            </Typography>
            {dashboardData?.recentScans?.slice(0, 5).map((scan) => (
              <Box key={scan.id} sx={{ mb: 1 }}>
                <Typography variant="body2">
                  {scan.scanTitle || scan.fileName} - {scan.status}
                </Typography>
                <Typography variant="caption" color="textSecondary">
                  {new Date(scan.createdAt).toLocaleDateString()}
                </Typography>
              </Box>
            )) || (
              <Typography variant="body2" color="textSecondary">
                No recent scans
              </Typography>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* Intelligence Feed */}
      {dashboardData?.intelFeed && dashboardData.intelFeed.length > 0 && (
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" gutterBottom>
            Intelligence Feed
          </Typography>
          {dashboardData.intelFeed.slice(0, 10).map((item) => (
            <Alert
              key={item.id}
              severity={item.severity === 'CRITICAL' ? 'error' : item.severity === 'HIGH' ? 'warning' : 'info'}
              sx={{ mb: 1 }}
            >
              <Typography variant="body2">
                {item.msg}
              </Typography>
              <Typography variant="caption" display="block">
                {new Date(item.timestamp).toLocaleString()}
              </Typography>
            </Alert>
          ))}
        </Paper>
      )}
    </Container>
  );
};

export default Dashboard;
