import React from 'react';
import { Box, Paper, Grid, Skeleton } from '@mui/material';

const AdminSkeleton = () => {
    return (
        <Box sx={{ p: 4, background: '#F4F6F8', minHeight: '100vh', animation: 'fadeIn 0.5s ease-out' }}>
            {/* Header Skeleton */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
                <Box>
                    <Skeleton variant="text" width={250} height={40} />
                    <Skeleton variant="text" width={350} height={24} />
                </Box>
                <Skeleton variant="rounded" width={100} height={32} />
            </Box>

            {/* Stats Grid Skeleton */}
            <Grid container spacing={3} sx={{ mb: 4 }}>
                {[1, 2, 3].map((i) => (
                    <Grid item xs={12} md={4} key={i}>
                        <Paper sx={{ p: 3, borderRadius: '16px', display: 'flex', alignItems: 'center', gap: 2 }}>
                            <Skeleton variant="circular" width={56} height={56} />
                            <Box sx={{ flex: 1 }}>
                                <Skeleton variant="text" width="40%" height={32} />
                                <Skeleton variant="text" width="60%" height={24} />
                            </Box>
                        </Paper>
                    </Grid>
                ))}
            </Grid>

            {/* Tabs Skeleton */}
            <Box sx={{ display: 'flex', gap: 4, borderBottom: '1px solid #E2E8F0', mb: 4 }}>
                {[1, 2, 3, 4].map((i) => (
                    <Skeleton key={i} variant="text" width={120} height={40} />
                ))}
            </Box>

            {/* Content Card Skeleton */}
            <Paper sx={{ p: 3, borderRadius: '16px' }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
                    <Skeleton variant="text" width={150} height={32} />
                    <Box sx={{ display: 'flex', gap: 2 }}>
                        <Skeleton variant="rounded" width={200} height={40} />
                        <Skeleton variant="rounded" width={120} height={40} />
                    </Box>
                </Box>
                {[1, 2, 3, 4, 5].map((i) => (
                    <Skeleton key={i} variant="text" width="100%" height={60} sx={{ mb: 1 }} />
                ))}
            </Paper>
        </Box>
    );
};

export default AdminSkeleton;
