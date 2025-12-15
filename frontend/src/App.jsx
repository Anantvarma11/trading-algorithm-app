import React, { useEffect, useState, useMemo } from 'react';
import {
  Box,
  Paper,
  Typography,
  Select,
  MenuItem,
  FormControl,
  AppBar,
  Toolbar,
  Chip,
  ToggleButton,
  ToggleButtonGroup,
  Divider,
  Button,
  FormGroup,
  FormControlLabel,
  Checkbox
} from '@mui/material';
import ChartContainer from './components/ChartContainer';
import RankingTable from './components/RankingTable';
import SummaryCard from './components/SummaryCard';
import { fetchStocks, fetchPriceHistory, fetchSignals, fetchRankings } from './api';

function App() {
  const [selectedStock, setSelectedStock] = useState('AAPL');
  const [range, setRange] = useState('1Y');
  const [indicators, setIndicators] = useState({ ema9: true, sma18: true, sma30: true });

  const [stocks, setStocks] = useState([]);
  const [priceData, setPriceData] = useState([]);
  const [rankings, setRankings] = useState([]);

  // Data Loading
  useEffect(() => {
    fetchStocks().then(setStocks).catch(console.error);
    fetchRankings('base').then(setRankings).catch(console.error);
  }, []);

  useEffect(() => {
    if (selectedStock) {
      setPriceData([]); // Reset data to trigger loading state
      fetchPriceHistory(selectedStock, range).then(setPriceData).catch(console.error);
    }
  }, [selectedStock, range]);

  // Derived Data
  const currentPrice = useMemo(() => {
    if (!priceData || priceData.length === 0) return null;
    return priceData[priceData.length - 1];
  }, [priceData]);

  const handleStockChange = (event) => {
    setSelectedStock(event.target.value);
  };

  const handleIndicatorChange = (event) => {
    setIndicators({
      ...indicators,
      [event.target.name]: event.target.checked,
    });
  };

  // UI Components
  const IndicatorMenu = () => (
    <FormGroup row sx={{ ml: 4 }}>
      <FormControlLabel
        control={<Checkbox checked={indicators.ema9} onChange={handleIndicatorChange} name="ema9" sx={{ color: '#7c4dff', '&.Mui-checked': { color: '#7c4dff' } }} />}
        label={<Typography variant="body2" sx={{ color: '#7c4dff', fontWeight: 'bold' }}>EMA 9</Typography>}
      />
      <FormControlLabel
        control={<Checkbox checked={indicators.sma18} onChange={handleIndicatorChange} name="sma18" sx={{ color: '#00bcd4', '&.Mui-checked': { color: '#00bcd4' } }} />}
        label={<Typography variant="body2" sx={{ color: '#00bcd4', fontWeight: 'bold' }}>SMA 18</Typography>}
      />
      <FormControlLabel
        control={<Checkbox checked={indicators.sma30} onChange={handleIndicatorChange} name="sma30" sx={{ color: '#ffb74d', '&.Mui-checked': { color: '#ffb74d' } }} />}
        label={<Typography variant="body2" sx={{ color: '#ffb74d', fontWeight: 'bold' }}>SMA 30</Typography>}
      />
    </FormGroup>
  );

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      {/* AppBar */}
      <AppBar position="static" color="default" elevation={1} sx={{ bgcolor: 'white', borderBottom: '1px solid #e0e0e0' }}>
        <Toolbar variant="dense">
          <Typography variant="h6" color="primary" fontWeight="bold" sx={{ mr: 4 }}>
            SignalAnalyst
          </Typography>

          {/* Stock Selector */}
          <Box sx={{ minWidth: 120 }}>
            <FormControl variant="standard" size="small" fullWidth>
              <Select
                value={selectedStock}
                onChange={handleStockChange}
                disableUnderline
                sx={{ fontWeight: 'bold', fontSize: '1.1rem' }}
              >
                {stocks.map((s) => (
                  <MenuItem key={s} value={s}>{s}</MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>

          {/* Current Price Display */}
          {currentPrice && (
            <Box sx={{ ml: 3, display: 'flex', alignItems: 'baseline' }}>
              <Typography variant="h5" fontWeight="bold" sx={{ mr: 1 }}>
                {currentPrice.close.toFixed(2)}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                USD
              </Typography>
            </Box>
          )}

          {/* Indicator Controls */}
          <IndicatorMenu />

          <Box sx={{ flexGrow: 1 }} />
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Box sx={{ display: 'flex', flex: 1, overflow: 'hidden' }}>

        {/* Left Sidebar (Rankings & Info) */}
        <Box sx={{ width: 320, p: 2, borderRight: '1px solid #e0e0e0', overflowY: 'auto', bgcolor: '#fafafa' }}>

          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Rankings
            </Typography>
            {/* We renamed the table header inside RankingTable? No, title there was hardcoded.
                            If RankingTable has hardcoded title, we should update it or assume users want generic.
                            Actually, user asked to Rename "Rankings" section title.
                            The RankingTable component renders its own title.
                            But here we can wrap it or just render it.
                        */}
            <RankingTable rankings={rankings} />
          </Box>

          <Box sx={{ p: 2, bgcolor: 'white', borderRadius: 2, border: '1px solid #e0e0e0' }}>
            <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
              Rule-Based Signal Engine
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              Signals are generated deterministically using EMAC9 / SMA crossovers.
              <br /><br />
              <strong>BUY:</strong> EMA9 crosses above SMA18 (Bullish)
              <br />
              <strong>SELL:</strong> EMA9 crosses below SMA18 (Bearish)
            </Typography>
          </Box>

        </Box>

        {/* Right Main Chart Area */}
        <Box sx={{ flex: 1, p: 2, display: 'flex', flexDirection: 'column' }}>
          <ChartContainer
            data={priceData}
            stock={selectedStock}
            range={range}
            onRangeChange={setRange}
            fullHeight
            indicators={indicators}
          />
        </Box>

      </Box>

    </Box>
  );
}

export default App;
