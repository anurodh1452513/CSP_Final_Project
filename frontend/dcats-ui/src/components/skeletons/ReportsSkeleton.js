import React from 'react';
import { Box, Skeleton, Grid } from '@mui/material';

const ReportsSkeleton = () => {
    return (
        <Box sx={{ p: 4 }}>
            {/* Header Skeleton */}
            <Box sx={{ mb: 4 }}>
                <Skeleton variant="text" width="30%" height={60} />
                <Skeleton variant="text" width="20%" height={30} />
            </Box>

            {/* Filters Skeleton */}
            <Box sx={{ display: 'flex', gap: 2, mb: 4 }}>
                <Skeleton variant="rectangular" width={200} height={45} sx={{ borderRadius: 2 }} />
                <Skeleton variant="rectangular" width={120} height={45} sx={{ borderRadius: 2 }} />
                <Skeleton variant="rectangular" width={120} height={45} sx={{ borderRadius: 2 }} />
            </Box>

            {/* Grid Skeleton */}
            <Grid container spacing={3}>
                {[1, 2, 3, 4, 5, 6].map((i) => (
                    <Grid item xs={12} sm={6} md={4} key={i}>
                        <Skeleton variant="rectangular" height={200} sx={{ borderRadius: 4 }} />
                    </Grid>
                ))}
            </Grid>
        </Box>
    );
};

export default ReportsSkeleton;
