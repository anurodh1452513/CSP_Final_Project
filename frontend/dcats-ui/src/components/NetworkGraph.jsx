/**
 * Network Graph Visualization Component
 * SRS 2.1.5: Maltego entities and relationships mapping
 * SRS 3.1: Dashboard with visual maps that illustrate spread of content
 * 
 * Displays propagation network showing:
 * - Accounts/users as nodes
 * - Content sharing relationships as edges
 * - Platform distribution
 * - Temporal spread patterns
 */

import React, { useEffect, useState, useRef } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import {
  Box,
  Paper,
  Typography,
  ToggleButtonGroup,
  ToggleButton,
  Card,
  CardContent,
  Grid,
  Chip,
  List,
  ListItem,
  ListItemText,
  Divider
} from '@mui/material';
import {
  AccountCircle as AccountIcon,
  Link as LinkIcon,
  Hub as HubIcon
} from '@mui/icons-material';

const NetworkGraph = ({ propagationData }) => {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [selectedNode, setSelectedNode] = useState(null);
  const [viewMode, setViewMode] = useState('force');
  const graphRef = useRef();

  const prepareGraphData = React.useCallback((data) => {
    const nodes = [];
    const links = [];
    const nodeMap = new Map();

    // Create source node (original content)
    const sourceNode = {
      id: 'source',
      name: 'Original Content',
      type: 'source',
      platform: data.original_platform || 'Unknown',
      timestamp: data.timeline?.[0]?.timestamp || new Date().toISOString(),
      size: 15,
      color: '#ff5722'
    };
    nodes.push(sourceNode);
    nodeMap.set('source', sourceNode);

    // Create nodes for each appearance
    data.timeline?.forEach((item, index) => {
      const nodeId = `node_${index}`;
      const platform = item.platform || 'Unknown';

      const node = {
        id: nodeId,
        name: item.account || item.username || `User ${index + 1}`,
        type: 'reposter',
        platform: platform,
        timestamp: item.timestamp,
        url: item.url,
        size: 8,
        color: getPlatformColor(platform)
      };

      nodes.push(node);
      nodeMap.set(nodeId, node);

      // Create link from source (or previous node for chain effect)
      const sourceId = index === 0 ? 'source' : `node_${index - 1}`;
      links.push({
        source: sourceId,
        target: nodeId,
        value: 1,
        timestamp: item.timestamp
      });
    });

    // Add platform hub nodes for better visualization
    const platformCounts = data.platform_distribution || {};
    Object.keys(platformCounts).forEach((platform, idx) => {
      const hubId = `hub_${platform}`;
      const hubNode = {
        id: hubId,
        name: platform,
        type: 'platform_hub',
        platform: platform,
        count: platformCounts[platform],
        size: 12,
        color: getPlatformColor(platform)
      };
      nodes.push(hubNode);
      nodeMap.set(hubId, hubNode);

      // Link hub to relevant nodes
      nodes.filter(n => n.platform === platform && n.type === 'reposter').forEach(node => {
        links.push({
          source: hubId,
          target: node.id,
          value: 0.5,
          type: 'platform_affiliation'
        });
      });
    });

    setGraphData({ nodes, links });
  }, []);

  useEffect(() => {
    if (propagationData && propagationData.timeline) {
      prepareGraphData(propagationData);
    }
  }, [propagationData, prepareGraphData]);

  const getPlatformColor = (platform) => {
    const colors = {
      'Twitter': '#1DA1F2',
      'Facebook': '#4267B2',
      'Instagram': '#E4405F',
      'TikTok': '#000000',
      'YouTube': '#FF0000',
      'Telegram': '#0088cc',
      'WhatsApp': '#25D366',
      'Reddit': '#FF4500',
      'LinkedIn': '#0077b5'
    };
    return colors[platform] || '#757575';
  };

  const handleNodeClick = (node) => {
    setSelectedNode(node);
  };

  const handleViewModeChange = (event, newMode) => {
    if (newMode !== null) {
      setViewMode(newMode);
    }
  };

  const getNodeLabel = (node) => {
    if (node.type === 'source') {
      return `🎯 ${node.name}`;
    } else if (node.type === 'platform_hub') {
      return `📱 ${node.name} (${node.count})`;
    } else {
      return `👤 ${node.name}`;
    }
  };

  if (!propagationData || !graphData.nodes.length) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="body1" color="text.secondary">
          No propagation network data available
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ width: '100%', p: 2 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Content Propagation Network
      </Typography>

      {/* Stats Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <AccountIcon color="primary" />
                <Typography color="text.secondary">
                  Network Nodes
                </Typography>
              </Box>
              <Typography variant="h4">
                {graphData.nodes.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <LinkIcon color="primary" />
                <Typography color="text.secondary">
                  Connections
                </Typography>
              </Box>
              <Typography variant="h4">
                {graphData.links.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <HubIcon color="primary" />
                <Typography color="text.secondary">
                  Platform Hubs
                </Typography>
              </Box>
              <Typography variant="h4">
                {graphData.nodes.filter(n => n.type === 'platform_hub').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={2}>
        {/* Graph Visualization */}
        <Grid item xs={12} md={9}>
          <Paper sx={{ p: 2 }}>
            <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="h6">
                Network Visualization
              </Typography>
              <ToggleButtonGroup
                value={viewMode}
                exclusive
                onChange={handleViewModeChange}
                size="small"
              >
                <ToggleButton value="force">
                  Force Directed
                </ToggleButton>
                <ToggleButton value="radial">
                  Radial
                </ToggleButton>
              </ToggleButtonGroup>
            </Box>

            <Box sx={{
              height: 600,
              bgcolor: 'background.default',
              borderRadius: 1,
              border: '1px solid',
              borderColor: 'divider'
            }}>
              <ForceGraph2D
                ref={graphRef}
                graphData={graphData}
                nodeLabel={getNodeLabel}
                nodeColor={node => node.color}
                nodeVal={node => node.size}
                nodeCanvasObject={(node, ctx, globalScale) => {
                  // Draw node
                  ctx.beginPath();
                  ctx.arc(node.x, node.y, node.size, 0, 2 * Math.PI);
                  ctx.fillStyle = node.color;
                  ctx.fill();

                  // Draw label
                  const label = node.name;
                  const fontSize = 12 / globalScale;
                  ctx.font = `${fontSize}px Sans-Serif`;
                  ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
                  ctx.textAlign = 'center';
                  ctx.textBaseline = 'middle';
                  ctx.fillText(label, node.x, node.y + node.size + 10);
                }}
                linkColor={() => 'rgba(150, 150, 150, 0.3)'}
                linkWidth={link => link.value}
                linkDirectionalArrowLength={3}
                linkDirectionalArrowRelPos={1}
                onNodeClick={handleNodeClick}
                d3VelocityDecay={0.3}
                enableNodeDrag={true}
                enablePanAndZoom={true}
                width={800}
                height={600}
              />
            </Box>
          </Paper>
        </Grid>

        {/* Node Details Panel */}
        <Grid item xs={12} md={3}>
          <Paper sx={{ p: 2, height: '100%' }}>
            <Typography variant="h6" gutterBottom>
              {selectedNode ? 'Node Details' : 'Legend'}
            </Typography>
            <Divider sx={{ mb: 2 }} />

            {selectedNode ? (
              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Name:
                </Typography>
                <Typography variant="body1" sx={{ mb: 2 }}>
                  {selectedNode.name}
                </Typography>

                <Typography variant="subtitle2" gutterBottom>
                  Type:
                </Typography>
                <Chip
                  label={selectedNode.type.replace('_', ' ').toUpperCase()}
                  size="small"
                  sx={{ mb: 2 }}
                />

                <Typography variant="subtitle2" gutterBottom>
                  Platform:
                </Typography>
                <Chip
                  label={selectedNode.platform}
                  size="small"
                  sx={{
                    mb: 2,
                    bgcolor: selectedNode.color,
                    color: 'white'
                  }}
                />

                {selectedNode.timestamp && (
                  <>
                    <Typography variant="subtitle2" gutterBottom>
                      Timestamp:
                    </Typography>
                    <Typography variant="body2" sx={{ mb: 2 }}>
                      {new Date(selectedNode.timestamp).toLocaleString()}
                    </Typography>
                  </>
                )}

                {selectedNode.url && (
                  <>
                    <Typography variant="subtitle2" gutterBottom>
                      URL:
                    </Typography>
                    <Typography
                      variant="body2"
                      sx={{
                        mb: 2,
                        wordBreak: 'break-all',
                        fontSize: '0.75rem'
                      }}
                    >
                      <a href={selectedNode.url} target="_blank" rel="noopener noreferrer">
                        {selectedNode.url}
                      </a>
                    </Typography>
                  </>
                )}

                {selectedNode.count && (
                  <>
                    <Typography variant="subtitle2" gutterBottom>
                      Connections:
                    </Typography>
                    <Typography variant="h5" sx={{ mb: 2 }}>
                      {selectedNode.count}
                    </Typography>
                  </>
                )}
              </Box>
            ) : (
              <List dense>
                <ListItem>
                  <Box sx={{
                    width: 20,
                    height: 20,
                    borderRadius: '50%',
                    bgcolor: '#ff5722',
                    mr: 2
                  }} />
                  <ListItemText
                    primary="Original Source"
                    secondary="Starting point of content"
                  />
                </ListItem>
                <ListItem>
                  <Box sx={{
                    width: 20,
                    height: 20,
                    borderRadius: '50%',
                    bgcolor: '#757575',
                    mr: 2
                  }} />
                  <ListItemText
                    primary="Reposter"
                    secondary="User who shared content"
                  />
                </ListItem>
                <ListItem>
                  <Box sx={{
                    width: 20,
                    height: 20,
                    borderRadius: '50%',
                    bgcolor: '#1DA1F2',
                    mr: 2
                  }} />
                  <ListItemText
                    primary="Platform Hub"
                    secondary="Platform aggregation node"
                  />
                </ListItem>
                <Divider sx={{ my: 1 }} />
                <Typography variant="caption" color="text.secondary">
                  Click a node to see details
                </Typography>
              </List>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* Network Statistics */}
      <Paper sx={{ p: 2, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          Network Statistics
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={6} md={3}>
            <Typography variant="body2" color="text.secondary">
              Avg. Connections/Node
            </Typography>
            <Typography variant="h6">
              {(graphData.links.length / Math.max(graphData.nodes.length, 1)).toFixed(2)}
            </Typography>
          </Grid>
          <Grid item xs={6} md={3}>
            <Typography variant="body2" color="text.secondary">
              Network Density
            </Typography>
            <Typography variant="h6">
              {(graphData.links.length / Math.max(graphData.nodes.length * (graphData.nodes.length - 1) / 2, 1) * 100).toFixed(1)}%
            </Typography>
          </Grid>
          <Grid item xs={6} md={3}>
            <Typography variant="body2" color="text.secondary">
              Most Active Platform
            </Typography>
            <Typography variant="h6">
              {Object.keys(propagationData.platform_distribution || {})[0] || 'N/A'}
            </Typography>
          </Grid>
          <Grid item xs={6} md={3}>
            <Typography variant="body2" color="text.secondary">
              Propagation Depth
            </Typography>
            <Typography variant="h6">
              {graphData.nodes.filter(n => n.type === 'reposter').length}
            </Typography>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default NetworkGraph;
