import React from 'react';
import {
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Paper,
    Typography,
    Box
} from '@mui/material';

export default function RankingTable({ rankings }) {
    return (
        <Paper sx={{ borderRadius: 2, boxShadow: 1, overflow: 'hidden', mb: 3 }}>
            <Box sx={{ p: 2, borderBottom: '1px solid #f0f0f0', bgcolor: '#fafafa' }}>
                <Typography variant="subtitle2" fontWeight="bold">Signal Activity Ranking</Typography>
            </Box>
            <TableContainer sx={{ maxHeight: 400 }}>
                <Table size="small" stickyHeader>
                    <TableHead>
                        <TableRow>
                            <TableCell sx={{ color: '#9e9e9e', fontSize: '0.75rem', py: 1 }}>Rank</TableCell>
                            <TableCell sx={{ color: '#9e9e9e', fontSize: '0.75rem', py: 1 }}>Stock</TableCell>
                            <TableCell align="right" sx={{ color: '#9e9e9e', fontSize: '0.75rem', py: 1 }}>B/S</TableCell>
                            <TableCell align="right" sx={{ color: '#9e9e9e', fontSize: '0.75rem', py: 1 }}>Total</TableCell>
                        </TableRow>
                    </TableHead>
                    <TableBody>
                        {rankings.map((r, i) => (
                            <TableRow key={r.stock} hover sx={{ '&:last-child td, &:last-child th': { border: 0 } }}>
                                <TableCell sx={{ color: 'text.secondary', fontSize: '0.85rem', py: 1 }}>#{i + 1}</TableCell>
                                <TableCell sx={{ fontWeight: 600, fontSize: '0.85rem', py: 1 }}>{r.stock}</TableCell>
                                <TableCell align="right" sx={{ fontSize: '0.85rem', py: 1 }}>
                                    <span style={{ color: '#22c55e' }}>{r.buy_count}</span>
                                    <span style={{ color: '#e0e0e0', margin: '0 4px' }}>/</span>
                                    <span style={{ color: '#ef4444' }}>{r.sell_count}</span>
                                </TableCell>
                                <TableCell align="right" sx={{ fontWeight: 'bold', fontSize: '0.85rem', py: 1 }}>{r.total}</TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </TableContainer>
        </Paper>
    );
}
