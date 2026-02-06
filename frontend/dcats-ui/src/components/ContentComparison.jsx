/**
 * Content Comparison Component
 * SRS 2.1.4: Do the differences comparison among the versions (audio, pixels, text)
 * 
 * Displays side-by-side comparison of content versions with:
 * - Visual diff highlighting for images/videos
 * - Audio waveform comparison
 * - Metadata diff
 * - Text/caption diff
 */

import React, { useState, useEffect, useCallback } from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Tabs,
  Tab,
  Card,
  CardContent,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow
} from '@mui/material';
import {
  CheckCircle as CheckCircleIcon,
  Cancel as CancelIcon,
  ChangeCircle as ChangeCircleIcon
} from '@mui/icons-material';

const ContentComparison = ({ version1, version2 }) => {
  const [activeTab, setActiveTab] = useState(0);
  const [differences, setDifferences] = useState({});

  const analyzeDifferences = useCallback((v1, v2) => {
    const diffs = {
      visual: [],
      metadata: [],
      text: [],
      audio: []
    };

    // Compare dimensions
    if (v1.width !== v2.width || v1.height !== v2.height) {
      diffs.visual.push({
        field: 'Dimensions',
        value1: `${v1.width}x${v1.height}`,
        value2: `${v2.width}x${v2.height}`,
        status: 'changed'
      });
    }

    // Compare file size
    if (v1.file_size !== v2.file_size) {
      diffs.metadata.push({
        field: 'File Size',
        value1: formatBytes(v1.file_size),
        value2: formatBytes(v2.file_size),
        status: 'changed'
      });
    }

    // Compare metadata fields
    const metadataFields = ['Make', 'Model', 'Software', 'DateTimeOriginal', 'GPSLatitude', 'GPSLongitude'];
    metadataFields.forEach(field => {
      const val1 = v1.metadata?.[field];
      const val2 = v2.metadata?.[field];
      
      if (val1 !== val2) {
        diffs.metadata.push({
          field: field,
          value1: val1 || 'Not present',
          value2: val2 || 'Not present',
          status: val1 && val2 ? 'changed' : (val1 ? 'removed' : 'added')
        });
      }
    });

    // Compare text/caption
    if (v1.caption !== v2.caption) {
      diffs.text.push({
        field: 'Caption',
        value1: v1.caption || 'None',
        value2: v2.caption || 'None',
        status: 'changed'
      });
    }

    // Compare hash values (for detecting pixel changes)
    if (v1.perceptual_hash && v2.perceptual_hash) {
      const hashDistance = calculateHammingDistance(v1.perceptual_hash, v2.perceptual_hash);
      diffs.visual.push({
        field: 'Perceptual Hash Distance',
        value1: v1.perceptual_hash,
        value2: v2.perceptual_hash,
        distance: hashDistance,
        status: hashDistance > 0 ? 'changed' : 'identical'
      });
    }

    setDifferences(diffs);
  }, []);

  useEffect(() => {
    if (version1 && version2) {
      analyzeDifferences(version1, version2);
    }
  }, [version1, version2, analyzeDifferences]);

  const calculateHammingDistance = (hash1, hash2) => {
    if (!hash1 || !hash2 || hash1.length !== hash2.length) return -1;
    
    let distance = 0;
    for (let i = 0; i < hash1.length; i++) {
      if (hash1[i] !== hash2[i]) distance++;
    }
    return distance;
  };

  const formatBytes = (bytes) => {
    if (!bytes) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'identical':
        return <CheckCircleIcon color="success" />;
      case 'changed':
        return <ChangeCircleIcon color="warning" />;
      case 'removed':
      case 'added':
        return <CancelIcon color="error" />;
      default:
        return null;
    }
  };

  const getStatusChip = (status) => {
    const colors = {
      identical: 'success',
      changed: 'warning',
      removed: 'error',
      added: 'info'
    };
    return <Chip label={status.toUpperCase()} color={colors[status]} size="small" />;
  };

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  if (!version1 || !version2) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="body1" color="text.secondary">
          Select two versions to compare
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ width: '100%', p: 2 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Content Version Comparison
      </Typography>

      {/* Summary Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Version 1
              </Typography>
              <Typography variant="h6">{version1.filename}</Typography>
              <Typography variant="body2">
                {new Date(version1.timestamp).toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Platform: {version1.platform || 'Unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Version 2
              </Typography>
              <Typography variant="h6">{version2.filename}</Typography>
              <Typography variant="body2">
                {new Date(version2.timestamp).toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Platform: {version2.platform || 'Unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs for different comparison types */}
      <Paper sx={{ width: '100%' }}>
        <Tabs value={activeTab} onChange={handleTabChange} sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tab label={`Visual (${differences.visual?.length || 0})`} />
          <Tab label={`Metadata (${differences.metadata?.length || 0})`} />
          <Tab label={`Text (${differences.text?.length || 0})`} />
          <Tab label="Side-by-Side" />
        </Tabs>

        <Box sx={{ p: 3 }}>
          {/* Visual Differences */}
          {activeTab === 0 && (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Property</TableCell>
                    <TableCell>Version 1</TableCell>
                    <TableCell>Version 2</TableCell>
                    <TableCell>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {differences.visual?.length > 0 ? (
                    differences.visual.map((diff, index) => (
                      <TableRow key={index}>
                        <TableCell>{diff.field}</TableCell>
                        <TableCell>{diff.value1}</TableCell>
                        <TableCell>{diff.value2}</TableCell>
                        <TableCell>
                          {getStatusIcon(diff.status)}
                          {' '}
                          {getStatusChip(diff.status)}
                          {diff.distance !== undefined && (
                            <Typography variant="caption" display="block">
                              Distance: {diff.distance} bits
                            </Typography>
                          )}
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={4} align="center">
                        <Typography color="text.secondary">No visual differences detected</Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          )}

          {/* Metadata Differences */}
          {activeTab === 1 && (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Field</TableCell>
                    <TableCell>Version 1</TableCell>
                    <TableCell>Version 2</TableCell>
                    <TableCell>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {differences.metadata?.length > 0 ? (
                    differences.metadata.map((diff, index) => (
                      <TableRow key={index}>
                        <TableCell><strong>{diff.field}</strong></TableCell>
                        <TableCell>{diff.value1}</TableCell>
                        <TableCell>{diff.value2}</TableCell>
                        <TableCell>
                          {getStatusIcon(diff.status)}
                          {' '}
                          {getStatusChip(diff.status)}
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={4} align="center">
                        <Typography color="text.secondary">No metadata differences detected</Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          )}

          {/* Text Differences */}
          {activeTab === 2 && (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Field</TableCell>
                    <TableCell>Version 1</TableCell>
                    <TableCell>Version 2</TableCell>
                    <TableCell>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {differences.text?.length > 0 ? (
                    differences.text.map((diff, index) => (
                      <TableRow key={index}>
                        <TableCell>{diff.field}</TableCell>
                        <TableCell sx={{ whiteSpace: 'pre-wrap' }}>{diff.value1}</TableCell>
                        <TableCell sx={{ whiteSpace: 'pre-wrap' }}>{diff.value2}</TableCell>
                        <TableCell>
                          {getStatusIcon(diff.status)}
                          {' '}
                          {getStatusChip(diff.status)}
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={4} align="center">
                        <Typography color="text.secondary">No text differences detected</Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          )}

          {/* Side-by-Side View */}
          {activeTab === 3 && (
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Paper sx={{ p: 2, bgcolor: 'background.default' }}>
                  <Typography variant="h6" gutterBottom>
                    Version 1
                  </Typography>
                  {version1.file_url ? (
                    <img 
                      src={version1.file_url} 
                      alt="Version 1" 
                      style={{ width: '100%', height: 'auto', border: '2px solid #1976d2' }}
                    />
                  ) : (
                    <Typography color="text.secondary">Preview not available</Typography>
                  )}
                  <Typography variant="body2" sx={{ mt: 2 }}>
                    Uploaded: {new Date(version1.timestamp).toLocaleString()}
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} md={6}>
                <Paper sx={{ p: 2, bgcolor: 'background.default' }}>
                  <Typography variant="h6" gutterBottom>
                    Version 2
                  </Typography>
                  {version2.file_url ? (
                    <img 
                      src={version2.file_url} 
                      alt="Version 2" 
                      style={{ width: '100%', height: 'auto', border: '2px solid #f50057' }}
                    />
                  ) : (
                    <Typography color="text.secondary">Preview not available</Typography>
                  )}
                  <Typography variant="body2" sx={{ mt: 2 }}>
                    Uploaded: {new Date(version2.timestamp).toLocaleString()}
                  </Typography>
                </Paper>
              </Grid>
            </Grid>
          )}
        </Box>
      </Paper>

      {/* Similarity Score */}
      <Paper sx={{ p: 2, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          Overall Similarity
        </Typography>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Typography variant="h3">
            {calculateSimilarityScore(differences)}%
          </Typography>
          <Typography variant="body1" color="text.secondary">
            {differences.visual?.length + differences.metadata?.length + differences.text?.length} 
            {' '}differences found
          </Typography>
        </Box>
      </Paper>
    </Box>
  );
};

const calculateSimilarityScore = (differences) => {
  const totalDifferences = 
    (differences.visual?.length || 0) + 
    (differences.metadata?.length || 0) + 
    (differences.text?.length || 0);
  
  // Simple heuristic: 100% - (5% per difference)
  const score = Math.max(0, 100 - (totalDifferences * 5));
  return score.toFixed(1);
};

export default ContentComparison;
