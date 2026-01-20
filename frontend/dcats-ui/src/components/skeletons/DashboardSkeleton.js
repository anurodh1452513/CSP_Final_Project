import React from 'react';
import { Box, Skeleton } from '@mui/material';

const DashboardSkeleton = () => {
    return (
        <Box sx={{ p: 3 }}>
            {/* Stats Cards Skeleton */}
            <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 3, mb: 4 }}>
                {[1, 2, 3, 4].map((i) => (
                    <Skeleton key={i} variant="rectangular" height={160} sx={{ borderRadius: 4 }} />
                ))}
            </Box>

            {/* Map Skeleton */}
            <Skeleton variant="rectangular" height={350} sx={{ borderRadius: 4, mb: 4 }} />

            {/* Charts Row Skeleton */}
            <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: 3 }}>
                <Skeleton variant="rectangular" height={350} sx={{ borderRadius: 4 }} />
                <Skeleton variant="rectangular" height={350} sx={{ borderRadius: 4 }} />
            </Box>
        </Box>
    );
};

export default DashboardSkeleton;
