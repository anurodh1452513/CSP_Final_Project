/**
 * Propagation Timeline Chart Component
 * SRS 3.1: Dashboard with visual maps that illustrate spread of content
 * SRS 2.1.4: Timeline for sharing the public reposts, patterns of cross-platform spread
 */

import React, { useEffect, useState, useCallback, useRef } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  BarElement
} from 'chart.js';
import { Line, Pie, Bar } from 'react-chartjs-2';
import { Box, Typography, Grid, Paper, Card, CardContent } from '@mui/material';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const PropagationChart = ({ propagationData }) => {
  const [timelineData, setTimelineData] = useState(null);
  const [platformData, setPlatformData] = useState(null);
  const [hourlyData, setHourlyData] = useState(null);
  
  // Use ref to track previous data and prevent unnecessary updates
  const prevDataRef = useRef(null);

  const prepareChartData = useCallback((data) => {
    // Timeline chart - Content spread over time
    const timeline = data.timeline || [];
    const sortedTimeline = [...timeline].sort((a, b) => 
      new Date(a.timestamp) - new Date(b.timestamp)
    );

    const timelineLabels = sortedTimeline.map(item => 
      new Date(item.timestamp).toLocaleDateString()
    );
    
    const timelineValues = sortedTimeline.map((item, idx) => idx + 1);

    setTimelineData({
      labels: timelineLabels,
      datasets: [
        {
          label: 'Content Appearances',
          data: timelineValues,
          borderColor: 'rgb(75, 192, 192)',
          backgroundColor: 'rgba(75, 192, 192, 0.2)',
          tension: 0.4,
          fill: true
        }
      ]
    });

    // Platform distribution - Pie chart
    const platformCounts = data.platform_distribution || {};
    const platformLabels = Object.keys(platformCounts);
    const platformValues = Object.values(platformCounts);

    const platformColors = [
      'rgba(255, 99, 132, 0.8)',
      'rgba(54, 162, 235, 0.8)',
      'rgba(255, 206, 86, 0.8)',
      'rgba(75, 192, 192, 0.8)',
      'rgba(153, 102, 255, 0.8)',
      'rgba(255, 159, 64, 0.8)',
      'rgba(199, 199, 199, 0.8)',
    ];

    setPlatformData({
      labels: platformLabels,
      datasets: [
        {
          label: 'Platform Distribution',
          data: platformValues,
          backgroundColor: platformColors.slice(0, platformLabels.length),
          borderColor: platformColors.slice(0, platformLabels.length).map(c => c.replace('0.8', '1')),
          borderWidth: 1
        }
      ]
    });

    // Hourly spread pattern - Bar chart
    if (data.hourly_pattern) {
      const hours = Object.keys(data.hourly_pattern).map(h => `${h}:00`);
      const counts = Object.values(data.hourly_pattern);

      setHourlyData({
        labels: hours,
        datasets: [
          {
            label: 'Posts per Hour',
            data: counts,
            backgroundColor: 'rgba(54, 162, 235, 0.6)',
            borderColor: 'rgba(54, 162, 235, 1)',
            borderWidth: 1
          }
        ]
      });
    }
  }, []);

  // Effect to process data with change detection to prevent infinite loops
  useEffect(() => {
    if (propagationData && propagationData.timeline) {
      // Only update if data actually changed
      const dataStr = JSON.stringify(propagationData);
      if (prevDataRef.current !== dataStr) {
        prevDataRef.current = dataStr;
        prepareChartData(propagationData);
      }
    }
  }, [propagationData, prepareChartData]);

  const timelineOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Content Propagation Timeline',
        font: {
          size: 16
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            return `Appearance #${context.parsed.y}`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Cumulative Appearances'
        }
      },
      x: {
        title: {
          display: true,
          text: 'Date'
        }
      }
    }
  };

  const platformOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'right',
      },
      title: {
        display: true,
        text: 'Platform Distribution',
        font: {
          size: 16
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.parsed;
            const total = context.dataset.data.reduce((a, b) => a + b, 0);
            const percentage = ((value / total) * 100).toFixed(1);
            return `${label}: ${value} (${percentage}%)`;
          }
        }
      }
    }
  };

  const hourlyOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false
      },
      title: {
        display: true,
        text: 'Hourly Spread Pattern',
        font: {
          size: 16
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Number of Posts'
        }
      },
      x: {
        title: {
          display: true,
          text: 'Hour of Day'
        }
      }
    }
  };

  if (!propagationData || !timelineData) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="body1" color="text.secondary">
          No propagation data available
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ width: '100%', p: 2 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Content Propagation Analysis
      </Typography>

      {/* Summary Stats */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Total Appearances
              </Typography>
              <Typography variant="h4">
                {propagationData.timeline?.length || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Platforms Detected
              </Typography>
              <Typography variant="h4">
                {Object.keys(propagationData.platform_distribution || {}).length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                First Seen
              </Typography>
              <Typography variant="h6">
                {propagationData.timeline?.[0]?.timestamp 
                  ? new Date(propagationData.timeline[0].timestamp).toLocaleDateString()
                  : 'Unknown'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Timeline Chart */}
      <Paper sx={{ p: 2, mb: 3, height: 400 }}>
        {timelineData && <Line data={timelineData} options={timelineOptions} />}
      </Paper>

      {/* Platform Distribution and Hourly Pattern */}
      <Grid container spacing={2}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2, height: 400 }}>
            {platformData && <Pie data={platformData} options={platformOptions} />}
          </Paper>
        </Grid>
        {hourlyData && (
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 2, height: 400 }}>
              <Bar data={hourlyData} options={hourlyOptions} />
            </Paper>
          </Grid>
        )}
      </Grid>

      {/* Spread Velocity */}
      {propagationData.spread_velocity && (
        <Paper sx={{ p: 2, mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            Spread Velocity
          </Typography>
          <Typography variant="body1">
            Average: {(Number(propagationData.spread_velocity.average) || 0).toFixed(2)} appearances/day
          </Typography>
          <Typography variant="body1">
            Peak: {(Number(propagationData.spread_velocity.peak) || 0).toFixed(2)} appearances/day
          </Typography>
        </Paper>
      )}
    </Box>
  );
};

export default PropagationChart;
