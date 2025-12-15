const API_BASE = 'http://localhost:8000';

export async function fetchStocks() {
    const res = await fetch(`${API_BASE}/stocks`);
    if (!res.ok) throw new Error('Failed to fetch stocks');
    const data = await res.json();
    return data.stocks;
}

export async function fetchSignals(stock, layer = 'base') {
    let url = `${API_BASE}/signals?condition_layer=${layer}`;
    if (stock) url += `&stock=${stock}`;

    const res = await fetch(url);
    if (!res.ok) throw new Error('Failed to fetch signals');
    return res.json();
}

export async function fetchPriceData(stock, days = 365) {
    const res = await fetch(`${API_BASE}/price-data?stock=${stock}&days=${days}`);
    if (!res.ok) throw new Error('Failed to fetch price data');
    return res.json();
}

export async function fetchPriceHistory(stock, range = '1Y') {
    const res = await fetch(`${API_BASE}/price-history?stock=${stock}&range=${range}`);
    if (!res.ok) throw new Error('Failed to fetch price history');
    return res.json();
}

export async function fetchRankings(layer = 'base') {
    const res = await fetch(`${API_BASE}/rankings?condition_layer=${layer}`);
    if (!res.ok) throw new Error('Failed to fetch rankings');
    return res.json();
}
