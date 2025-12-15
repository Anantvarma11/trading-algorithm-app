import React, { useMemo } from 'react';
import { Paper, Typography, Box, Divider } from '@mui/material';

export default function SummaryCard({ summary }) {
    // summary = { totalSignals, buyCount, sellCount, topStock }

    return (
        <Paper sx={{ p: 2, borderRadius: 2, boxShadow: 1, mb: 3 }}>
            <Typography variant="subtitle2" color="text.secondary" textTransform="uppercase" fontWeight="bold">
                Market Summary
            </Typography>
            <Divider sx={{ my: 1.5 }} />

            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">Total Signals</Typography>
                <Typography variant="body2" fontWeight="bold">{summary.totalSignals}</Typography>
            </Box>

            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">Buy / Sell Ratio</Typography>
                <Typography variant="body2" fontWeight="bold">
                    {summary.buyCount} / {summary.sellCount}
                </Typography>
            </Box>

            <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body2">Active Layer</Typography>
                <Typography variant="body2" fontWeight="bold" color="primary">
                    {summary.layer}
                </Typography>
            </Box>
        </Paper>
    );
}
