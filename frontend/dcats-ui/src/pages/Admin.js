import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Switch,
  FormControlLabel,
  LinearProgress,
  Alert,
  Tabs,
  Tab
} from '@mui/material';
import {
  People as PeopleIcon,
  Security as SecurityIcon,
  Settings as SettingsIcon,
  Assessment as AssessmentIcon
} from '@mui/icons-material';
import api from '../services/api';

const Admin = () => {
  const [stats, setStats] = useState({});
  const [settings, setSettings] = useState({});
  const [logs, setLogs] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    fetchAdminData();
  }, []);

  const fetchAdminData = async () => {
    try {
      const [statsRes, settingsRes, logsRes, usersRes] = await Promise.all([
        api.get('/admin/stats/'),
        api.get('/admin/settings/'),
        api.get('/logs/'),
        api.get('/users/')
      ]);

      setStats(statsRes.data);
      setSettings(settingsRes.data);
      setLogs(logsRes.data);
      setUsers(usersRes.data);
    } catch (error) {
      setError('Failed to load admin data');
      console.error('Admin data error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSettingsChange = async (setting, value) => {
    try {
      const updatedSettings = { ...settings, [setting]: value };
      await api.put('/admin/settings/', updatedSettings);
      setSettings(updatedSettings);
    } catch (error) {
      setError('Failed to update settings');
      console.error('Settings update error:', error);
    }
  };

  const handleUserRoleChange = async (userId, newRole) => {
    try {
      await api.patch(`/users/${userId}/`, { role: newRole });
      fetchAdminData(); // Refresh data
    } catch (error) {
      setError('Failed to update user role');
      console.error('User role update error:', error);
    }
  };

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <LinearProgress />
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        System Administration
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Key Stats */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <PeopleIcon color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Users
                  </Typography>
                  <Typography variant="h4">
                    {stats.totalUsers || 0}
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
                <AssessmentIcon color="secondary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Cases
                  </Typography>
                  <Typography variant="h4">
                    {stats.activeCases || 0}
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
                <SecurityIcon color="success" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    System Health
                  </Typography>
                  <Typography variant="h4" color="success.main">
                    Optimal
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
                <SettingsIcon color="warning" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    API Status
                  </Typography>
                  <Typography variant="h4" color="success.main">
                    Online
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs */}
      <Paper sx={{ mb: 4 }}>
        <Tabs value={tabValue} onChange={handleTabChange} aria-label="admin tabs">
          <Tab label="System Settings" />
          <Tab label="User Management" />
          <Tab label="System Logs" />
        </Tabs>

        {/* System Settings Tab */}
        {tabValue === 0 && (
          <Box sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              System Configuration
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enable_2fa || false}
                      onChange={(e) => handleSettingsChange('enable_2fa', e.target.checked)}
                    />
                  }
                  label="Enable Two-Factor Authentication (System Wide)"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enforce_2fa_investigator || false}
                      onChange={(e) => handleSettingsChange('enforce_2fa_investigator', e.target.checked)}
                    />
                  }
                  label="Enforce 2FA for Investigators"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enforce_2fa_user || false}
                      onChange={(e) => handleSettingsChange('enforce_2fa_user', e.target.checked)}
                    />
                  }
                  label="Enforce 2FA for Users"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.password_reset_90_days || false}
                      onChange={(e) => handleSettingsChange('password_reset_90_days', e.target.checked)}
                    />
                  }
                  label="90-Day Password Reset Policy"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.session_timeout || false}
                      onChange={(e) => handleSettingsChange('session_timeout', e.target.checked)}
                    />
                  }
                  label="Session Timeout"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.api_rate_limiting || false}
                      onChange={(e) => handleSettingsChange('api_rate_limiting', e.target.checked)}
                    />
                  }
                  label="API Rate Limiting"
                />
              </Grid>
            </Grid>
          </Box>
        )}

        {/* User Management Tab */}
        {tabValue === 1 && (
          <Box sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              User Management
            </Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Email</TableCell>
                    <TableCell>Role</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Last Login</TableCell>
                    <TableCell>Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {users.map((user) => (
                    <TableRow key={user.id}>
                      <TableCell>{user.email}</TableCell>
                      <TableCell>
                        <Chip
                          label={user.role}
                          color={
                            user.role === 'ADMIN' ? 'error' :
                              user.role === 'INVESTIGATOR' ? 'warning' : 'default'
                          }
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={user.is_locked ? 'Locked' : 'Active'}
                          color={user.is_locked ? 'error' : 'success'}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        {user.last_login ? new Date(user.last_login).toLocaleDateString() : 'Never'}
                      </TableCell>
                      <TableCell>
                        <Button
                          size="small"
                          onClick={() => handleUserRoleChange(
                            user.id,
                            user.role === 'USER' ? 'INVESTIGATOR' : 'USER'
                          )}
                        >
                          Change Role
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        )}

        {/* System Logs Tab */}
        {tabValue === 2 && (
          <Box sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              System Logs
            </Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Timestamp</TableCell>
                    <TableCell>Level</TableCell>
                    <TableCell>User</TableCell>
                    <TableCell>Action</TableCell>
                    <TableCell>Details</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {logs.slice(0, 50).map((log) => (
                    <TableRow key={log.id}>
                      <TableCell>
                        {new Date(log.timestamp).toLocaleString()}
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={log.level}
                          color={
                            log.level === 'ERROR' ? 'error' :
                              log.level === 'WARNING' ? 'warning' : 'info'
                          }
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        {log.user?.email || 'System'}
                      </TableCell>
                      <TableCell>{log.action}</TableCell>
                      <TableCell>
                        {log.details?.length > 50
                          ? `${log.details.substring(0, 50)}...`
                          : log.details}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        )}
      </Paper>
    </Container>
  );
};

export default Admin;
