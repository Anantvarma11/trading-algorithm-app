import React from 'react';
import { Paper, Typography, Box, ToggleButton, ToggleButtonGroup } from '@mui/material';
import CandleChart from './CandleChart';

export default function ChartContainer({ stock, data, range, onRangeChange, indicators, fullHeight }) {

    return (
        <Paper sx={{ p: 2, borderRadius: 2, boxShadow: 1, height: fullHeight ? '100%' : '70vh', display: 'flex', flexDirection: 'column' }}>

            {/* Header & Controls */}
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2, alignItems: 'center' }}>
                <Box>
                    <Typography variant="h6" fontWeight="bold" sx={{ lineHeight: 1 }}>{stock}</Typography>
                    <Typography variant="caption" color="text.secondary">Price & Signal History</Typography>
                </Box>

                <ToggleButtonGroup
                    value={range}
                    exclusive
                    onChange={(e, v) => v && onRangeChange(v)}
                    size="small"
                    sx={{ height: 28 }}
                >
                    {['3M', '6M', '1Y', '3Y', '5Y', 'MAX'].map(r => (
                        <ToggleButton key={r} value={r} sx={{ fontSize: '0.75rem', px: 1.5 }}>
                            {r}
                        </ToggleButton>
                    ))}
                </ToggleButtonGroup>
            </Box>

            {/* Chart Area */}
            <Box sx={{ flexGrow: 1, width: '100%', minHeight: 0, position: 'relative' }}>
                <CandleChart data={data} indicators={indicators} />
            </Box>
        </Paper>
    );
}
