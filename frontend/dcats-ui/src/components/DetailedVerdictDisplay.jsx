/**
 * DetailedVerdictDisplay Component
 * Displays comprehensive detection analysis with all evidence
 */

import React from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Alert,
} from '@mui/material';
import {
  CheckCircle,
  Warning,
  ExpandMore,
  Lightbulb,
  Search,
  Info,
  EmojiEvents,
} from '@mui/icons-material';
import './DetailedVerdictDisplay.css';

const DetailedVerdictDisplay = ({ verdict }) => {
  if (!verdict) return null;

  // Use the intelligence report data if available, otherwise fallback to standard fields
  const intel = verdict.intelligence_report || verdict;
  const isAI = intel.CONTENT_ORIGIN_ANALYSIS?.verdict === 'AI_GENERATED' || verdict.verdict === 'AI_GENERATED';
  const mainColor = isAI ? '#DC2626' : '#10B981';
  const mainIcon = isAI ? <Warning /> : <CheckCircle />;

  // Format timestamp
  const formatTime = (isoString) => {
    if (!isoString) return new Date().toLocaleString() + " (Recent)";
    const date = new Date(isoString);
    return isNaN(date.getTime()) ? new Date().toLocaleString() : date.toLocaleString();
  };

  return (
    <Box className="detailed-verdict-container" sx={{ my: 3 }}>
      {/* Intelligence Header */}
      <Box sx={{ mb: 4, textAlign: 'center', borderBottom: `2px solid ${mainColor}`, pb: 2 }}>
        <Typography variant="h5" sx={{ fontWeight: 800, letterSpacing: 1.5, color: '#1F2937' }}>
          CONTENT ORIGIN ANALYSIS: {isAI ? 'AI GENERATED' : 'AUTHENTIC'}
        </Typography>
        <Typography variant="subtitle2" sx={{ color: 'text.secondary', fontWeight: 600 }}>
          Neural similarity: {intel.CONTENT_ORIGIN_ANALYSIS?.neural_similarity || '0.0%'}
        </Typography>
        <Typography variant="caption" sx={{ fontStyle: 'italic' }}>
          (This signal is advisory and does not determine verdict)
        </Typography>
      </Box>

      {/* Forensic Interpretation Layers */}
      <Card sx={{ mb: 3, borderRadius: 2, boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}>
        <CardContent sx={{ p: 0 }}>
          <Box sx={{ p: 2, backgroundColor: mainColor, color: 'white' }}>
            <Typography variant="h6" sx={{ fontWeight: 700, fontSize: '0.875rem' }}>
              Forensic Interpretation Layers
            </Typography>
          </Box>
          <Box sx={{ p: 2 }}>
            <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2 }}>
              <Box>
                <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 700 }}>Content Origin:</Typography>
                <Typography variant="body2" sx={{ display: 'flex', alignItems: 'center', fontWeight: 800 }}>
                  {isAI ? '🔴 AI_GENERATED' : '✅ Authentic'}
                </Typography>
              </Box>
              <Box>
                <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 700 }}>Provenance Status:</Typography>
                <Typography variant="body2" sx={{ fontWeight: 800 }}>
                  {intel.FORENSIC_INTERPRETATION_LAYERS?.provenance_status || '✗ Absent'}
                </Typography>
              </Box>
              <Box>
                <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 700 }}>False Positive Risk:</Typography>
                <Typography variant="body2" sx={{ color: intel.FORENSIC_INTERPRETATION_LAYERS?.false_positive_risk === 'LOW' ? '#10B981' : '#F59E0B', fontWeight: 800 }}>
                  🟡 {intel.FORENSIC_INTERPRETATION_LAYERS?.false_positive_risk || 'Medium'}
                </Typography>
              </Box>
            </Box>
            <Box sx={{ mt: 2, p: 1.5, backgroundColor: '#F9FAFB', borderRadius: 1, borderLeft: `4px solid ${mainColor}` }}>
              <Typography variant="caption" sx={{ fontWeight: 800, color: '#111827' }}>Forensic Indicators</Typography>
              <Box sx={{ display: 'flex', gap: 2, mt: 0.5 }}>
                <Typography variant="body2" sx={{ fontSize: '0.75rem', color: mainColor, fontWeight: 700 }}>
                  {isAI ? '🔴 AI_GENERATED' : '🟢 AUTHENTIC'}
                </Typography>
                <Typography variant="body2" sx={{ fontSize: '0.75rem', fontWeight: 600 }}>
                  Score: {intel.DETECTION_ANALYSIS?.synthetic_likelihood || '0%'}
                </Typography>
                <Typography variant="body2" sx={{ fontSize: '0.75rem', color: 'text.secondary' }}>
                  Analyzed: {formatTime(intel.DEEP_FORENSIC_AUDIT_LOG?.timestamp)}
                </Typography>
              </Box>
              <Typography variant="body2" sx={{ fontSize: '0.75rem', mt: 1, color: '#374151' }}>
                <Info sx={{ fontSize: '0.85rem', verticalAlign: 'middle', mr: 0.5 }} />
                <strong>How This Verdict Was Determined:</strong> {intel.INTEGRITY_VERDICT?.INTELLIGENCE_NOTE || 'Based on available metadata and pixel analysis.'}
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Metadata Collapsible */}
      <Accordion sx={{ mb: 3, border: '1px solid #E5E7EB', borderRadius: '8px !important', overflow: 'hidden' }}>
        <AccordionSummary expandIcon={<ExpandMore />} sx={{ backgroundColor: '#F3F4F6' }}>
          <Typography variant="subtitle2" sx={{ fontWeight: 800, textTransform: 'uppercase' }}>File METADATA</Typography>
        </AccordionSummary>
        <AccordionDetails sx={{ p: 0 }}>
          <Box sx={{ p: 2, backgroundColor: '#111827', color: '#10B981', fontFamily: 'monospace', fontSize: '0.75rem' }}>
            <Typography variant="caption" sx={{ color: '#E5E7EB', display: 'block', mb: 1 }}>COMPREHENSIVE_FORENSIC_METADATA</Typography>
            {verdict.scan_metadata?.raw ? (
              Object.entries(verdict.scan_metadata.raw).map(([key, value]) => (
                <Box key={key} sx={{ display: 'flex', py: 0.25 }}>
                  <Typography variant="inherit" sx={{ width: '150px', color: '#6366F1' }}>{key}</Typography>
                  <Typography variant="inherit" sx={{ color: '#E5E7EB' }}>{String(value)}</Typography>
                </Box>
              ))
            ) : (
              <Typography variant="inherit">No raw metadata available</Typography>
            )}
          </Box>
        </AccordionDetails>
      </Accordion>

      {/* Detection Analysis Details */}
      <Box sx={{ display: 'grid', gridTemplateColumns: { md: '1fr 1fr', xs: '1fr' }, gap: 3, mb: 3 }}>
        {/* Evidence Hierarchy */}
        <Card variant="outlined">
          <CardContent>
            <Typography variant="subtitle2" sx={{ fontWeight: 800, mb: 2, borderBottom: '1px solid #E5E7EB', pb: 1 }}>
              Evidence Hierarchy Applied
            </Typography>
            <List dense>
              {(intel.EVIDENCE_HIERARCHY_APPLIED || []).map((item, idx) => (
                <ListItem key={idx} sx={{ px: 0 }}>
                  <Typography variant="body2" sx={{ fontSize: '0.8rem', color: '#4B5563' }}>
                    {item}
                  </Typography>
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>

        {/* Scan Profile */}
        <Card variant="outlined">
          <CardContent>
            <Typography variant="subtitle2" sx={{ fontWeight: 800, mb: 2, borderBottom: '1px solid #E5E7EB', pb: 1 }}>
              SCAN PROFILE EXECUTED
            </Typography>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
              {(intel.SCAN_PROFILE_EXECUTED?.osint_tools || []).map((tool, idx) => (
                <Chip key={idx} label={tool} size="small" variant="outlined" sx={{ fontSize: '0.7rem' }} />
              ))}
            </Box>
            <Typography variant="body2" sx={{ mt: 2, fontSize: '0.8rem' }}>
              <strong>Metadata:</strong> {intel.SCAN_PROFILE_EXECUTED?.metadata}
            </Typography>
          </CardContent>
        </Card>
      </Box>

      {/* Forensic Indicator Bundle Table */}
      <Card variant="outlined" sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="subtitle2" sx={{ fontWeight: 800, mb: 2 }}>
            Forensic Indicator Bundle
          </Typography>
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow sx={{ backgroundColor: '#F9FAFB' }}>
                  <TableCell sx={{ fontWeight: 700, fontSize: '0.75rem' }}>INDICATOR</TableCell>
                  <TableCell sx={{ fontWeight: 700, fontSize: '0.75rem' }}>RESULT</TableCell>
                  <TableCell sx={{ fontWeight: 700, fontSize: '0.75rem' }}>CONFIDENCE</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {(intel.FORENSIC_INDICATOR_BUNDLE || []).map((row, idx) => (
                  <TableRow key={idx}>
                    <TableCell sx={{ fontSize: '0.75rem' }}>{row.indicator}</TableCell>
                    <TableCell sx={{ fontSize: '0.75rem' }}>{row.result}</TableCell>
                    <TableCell sx={{ fontSize: '0.75rem' }}>
                      <Chip
                        label={row.confidence}
                        size="small"
                        sx={{
                          height: 20,
                          fontSize: '0.65rem',
                          backgroundColor: row.confidence === 'HIGH' ? '#D1FAE5' : '#FEF3C7',
                          color: row.confidence === 'HIGH' ? '#065F46' : '#92400E'
                        }}
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Identity Attribution */}
      <Card variant="outlined" sx={{ backgroundColor: '#F9FAFB' }}>
        <CardContent>
          <Typography variant="subtitle2" sx={{ fontWeight: 800, mb: 2 }}>
            Identity Attribution
          </Typography>
          <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2 }}>
            <Box>
              <Typography variant="caption" color="text.secondary">Sharer Name / Identity</Typography>
              <Typography variant="body2" sx={{ fontWeight: 600 }}>{intel.IDENTITY_ATTRIBUTION?.sharer_name}</Typography>
            </Box>
            <Box>
              <Typography variant="caption" color="text.secondary">Address / Reported Location</Typography>
              <Typography variant="body2" sx={{ fontWeight: 600 }}>{intel.IDENTITY_ATTRIBUTION?.reported_location}</Typography>
            </Box>
            <Box>
              <Typography variant="caption" color="text.secondary">Status</Typography>
              <Typography variant="body2" sx={{ fontWeight: 800, color: mainColor }}>{intel.IDENTITY_ATTRIBUTION?.status}</Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>

    </Box>
  );
};

export default DetailedVerdictDisplay;
