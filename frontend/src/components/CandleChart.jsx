import React, { useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';
import { Box, Typography } from '@mui/material';

export default function CandleChart({ data, indicators }) {
    const chartContainerRef = useRef(null);
    const chartRef = useRef(null);

    // Strict Lifecycle: Create Chart only when Data exists
    useEffect(() => {
        // 1. Validate Data
        if (!data || data.length === 0) {
            return;
        }

        console.log(`CandleChart: Rendering with ${data.length} candles.`);

        // 2. Cleanup Old Instance (safe guard)
        if (chartRef.current) {
            chartRef.current.remove();
            chartRef.current = null;
        }

        if (!chartContainerRef.current) return;

        // 3. Create Chart
        // Use clientWidth/Height but default to standard if 0 (ResizeObserver will fix it)
        const width = chartContainerRef.current.clientWidth || 600;
        const height = chartContainerRef.current.clientHeight || 400;

        const chart = createChart(chartContainerRef.current, {
            layout: {
                background: { type: 'solid', color: 'white' },
                textColor: '#333',
            },
            grid: {
                vertLines: { color: '#f0f0f0' },
                horzLines: { color: '#f0f0f0' },
            },
            rightPriceScale: {
                borderColor: '#e0e0e0',
                scaleMargins: {
                    top: 0.1,
                    bottom: 0.1,
                },
            },
            timeScale: {
                borderColor: '#e0e0e0',
            },
            width: width,
            height: height,
        });

        // 4. Add Series (v4 API)
        const candleSeries = chart.addCandlestickSeries({
            upColor: '#26a69a',
            downColor: '#ef5350',
            borderVisible: false,
            wickUpColor: '#26a69a',
            wickDownColor: '#ef5350',
        });

        const ema9Series = chart.addLineSeries({
            color: '#7c4dff',
            lineWidth: 2,
            title: 'EMA 9',
            priceLineVisible: false,
        });

        const sma18Series = chart.addLineSeries({
            color: '#00bcd4',
            lineWidth: 2,
            title: 'SMA 18',
            priceLineVisible: false,
        });

        const sma30Series = chart.addLineSeries({
            color: '#ffb74d',
            lineWidth: 2,
            lineStyle: 2,
            title: 'SMA 30',
            priceLineVisible: false,
        });

        // 5. Prepare & Set Data
        const { ema9, sma18, sma30 } = indicators || { ema9: true, sma18: true, sma30: true };

        // Set Visibility properly using Options, not by clearing data
        ema9Series.applyOptions({ visible: !!ema9 });
        sma18Series.applyOptions({ visible: !!sma18 });
        sma30Series.applyOptions({ visible: !!sma30 });

        // Data Sanitization
        const uniqueDataMap = new Map();
        data.forEach(d => {
            const time = Number(d.time);
            if (!isNaN(time)) uniqueDataMap.set(time, d);
        });
        const sortedData = Array.from(uniqueDataMap.values()).sort((a, b) => a.time - b.time);

        const candles = sortedData.map(d => ({
            time: Number(d.time),
            open: Number(d.open),
            high: Number(d.high),
            low: Number(d.low),
            close: Number(d.close)
        }));

        // Populate all data, regardless of visibility (so it's ready when toggled)
        const ema9Data = sortedData.map(d => ({ time: Number(d.time), value: Number(d.ema9) })).filter(d => !isNaN(d.value));
        const sma18Data = sortedData.map(d => ({ time: Number(d.time), value: Number(d.sma18) })).filter(d => !isNaN(d.value));
        const sma30Data = sortedData.map(d => ({ time: Number(d.time), value: Number(d.sma30) })).filter(d => !isNaN(d.value));

        candleSeries.setData(candles);
        ema9Series.setData(ema9Data);
        sma18Series.setData(sma18Data);
        sma30Series.setData(sma30Data);

        // Markers
        const markers = [];
        sortedData.forEach(d => {
            if (d.signal_type === 'B') {
                markers.push({
                    time: Number(d.time),
                    position: 'belowBar',
                    color: '#2196F3',
                    shape: 'arrowUp',
                    text: 'BUY',
                    size: 2,
                });
            } else if (d.signal_type === 'S') {
                markers.push({
                    time: Number(d.time),
                    position: 'aboveBar',
                    color: '#e91e63',
                    shape: 'arrowDown',
                    text: 'SELL',
                    size: 2,
                });
            }
        });
        markers.sort((a, b) => a.time - b.time);
        candleSeries.setMarkers(markers);

        chart.timeScale().fitContent();
        chartRef.current = chart;

        // Resize Observer
        const resizeObserver = new ResizeObserver(entries => {
            if (!chartRef.current || entries.length === 0) return;
            const { width, height } = entries[0].contentRect;
            chartRef.current.applyOptions({ width, height });
        });
        resizeObserver.observe(chartContainerRef.current);

        return () => {
            resizeObserver.disconnect();
            if (chartRef.current) {
                chartRef.current.remove();
                chartRef.current = null;
            }
        };

    }, [data, indicators]);

    if (!data || data.length === 0) {
        return (
            <Box sx={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', bgcolor: '#f5f5f5' }}>
                <Typography variant="body1" color="text.secondary">
                    No price data available for selected range.
                </Typography>
            </Box>
        );
    }

    return <div ref={chartContainerRef} style={{ width: '100%', height: '100%' }} />;
}
