import React, { useState, useEffect, useRef } from "react";
import { searchTickers, getStockInfo, getStockMetrics } from "../api/client";

export default function StockSearch({ onSelect, onScreenStock, selectedTicker }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [stockInfo, setStockInfo] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const debounceRef = useRef(null);

  useEffect(() => {
    if (!query.trim()) {
      setResults([]);
      return;
    }
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      try {
        const data = await searchTickers(query);
        setResults(data);
      } catch {
        setResults([]);
      }
    }, 300);
  }, [query]);

  useEffect(() => {
    if (!selectedTicker) return;
    loadStockData(selectedTicker);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedTicker]);

  async function loadStockData(ticker) {
    setLoading(true);
    setError(null);
    try {
      const [info, met] = await Promise.all([
        getStockInfo(ticker),
        getStockMetrics(ticker),
      ]);
      setStockInfo(info);
      setMetrics(met.metrics);
      onSelect(ticker);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleSelect(ticker) {
    setQuery("");
    setResults([]);
    loadStockData(ticker);
  }

  function formatNum(val) {
    if (val == null) return "N/A";
    if (Math.abs(val) >= 1e12) return `$${(val / 1e12).toFixed(2)}T`;
    if (Math.abs(val) >= 1e9) return `$${(val / 1e9).toFixed(2)}B`;
    if (Math.abs(val) >= 1e6) return `$${(val / 1e6).toFixed(2)}M`;
    return `$${val.toLocaleString()}`;
  }

  return (
    <div>
      <div className="card">
        <h2>Search Stocks</h2>
        <input
          type="text"
          placeholder="Search by ticker or company name..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        {results.length > 0 && (
          <div className="search-results">
            {results.map((r) => (
              <div
                key={r.ticker}
                className="search-result-item"
                onClick={() => handleSelect(r.ticker)}
              >
                <div>
                  <span className="ticker-tag">{r.ticker}</span>
                  <span>{r.name}</span>
                </div>
                <span style={{ color: "#8b949e", fontSize: "0.8rem" }}>
                  {r.exchange}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {loading && <div className="loading">Loading stock data...</div>}
      {error && <div className="error">{error}</div>}

      {stockInfo && !loading && (
        <div className="card">
          <div className="stock-banner">
            <div>
              <div className="name">{stockInfo.name}</div>
              <div className="ticker">{stockInfo.ticker}</div>
              <div className="sector">
                {stockInfo.sector} &middot; {stockInfo.industry}
              </div>
            </div>
            <div style={{ marginLeft: "auto", textAlign: "right" }}>
              <div className="price">
                ${stockInfo.current_price?.toFixed(2)}
              </div>
              <div style={{ color: "#8b949e", fontSize: "0.85rem" }}>
                Market Cap: {formatNum(stockInfo.market_cap)}
              </div>
            </div>
          </div>

          {stockInfo.summary && (
            <p style={{ color: "#8b949e", fontSize: "0.85rem", lineHeight: 1.5, marginBottom: "1rem" }}>
              {stockInfo.summary.slice(0, 300)}
              {stockInfo.summary.length > 300 ? "..." : ""}
            </p>
          )}

          <button
            className="btn btn-primary"
            onClick={() => onScreenStock(stockInfo.ticker)}
          >
            Screen This Stock
          </button>
        </div>
      )}

      {metrics && !loading && (
        <div className="card">
          <h2>Key Metrics</h2>
          <table>
            <thead>
              <tr>
                <th>Metric</th>
                <th>Value</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(metrics).map(([key, val]) => (
                <tr key={key}>
                  <td>{key.replace(/_/g, " ")}</td>
                  <td>
                    {val != null
                      ? typeof val === "number"
                        ? val.toFixed(2)
                        : val
                      : "N/A"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
