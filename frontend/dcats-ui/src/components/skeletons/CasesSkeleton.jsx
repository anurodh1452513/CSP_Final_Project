import React from 'react';
import { Box, Paper, Skeleton, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';

const CasesSkeleton = () => {
    return (
        <Box sx={{ animation: 'fadeIn 0.5s ease-out' }}>
            <TableContainer component={Paper} sx={{ boxShadow: 'none', border: '1px solid #E2E8F0', borderRadius: '16px' }}>
                <Table>
                    <TableHead sx={{ bgcolor: '#F8FAFC' }}>
                        <TableRow>
                            {['Case Title', 'Investigator', 'Date Opened', 'Status', 'Actions'].map((header) => (
                                <TableCell key={header} sx={{ py: 2, fontWeight: 700, color: '#64748B' }}>
                                    {header}
                                </TableCell>
                            ))}
                        </TableRow>
                    </TableHead>
                    <TableBody>
                        {[1, 2, 3, 4, 5].map((row) => (
                            <TableRow key={row}>
                                <TableCell sx={{ py: 3 }}>
                                    <Skeleton variant="text" width="60%" height={24} />
                                </TableCell>
                                <TableCell>
                                    <Skeleton variant="text" width="40%" height={24} />
                                </TableCell>
                                <TableCell>
                                    <Skeleton variant="text" width="50%" height={24} />
                                </TableCell>
                                <TableCell>
                                    <Skeleton variant="rounded" width={80} height={28} sx={{ borderRadius: '6px' }} />
                                </TableCell>
                                <TableCell>
                                    <Skeleton variant="text" width="30%" height={24} />
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </TableContainer>
        </Box>
    );
};

export default CasesSkeleton;
