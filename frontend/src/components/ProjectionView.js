import React, { useState, useEffect } from "react";
import { getAllProjections } from "../api/client";
import PriceChart from "./PriceChart";

export default function ProjectionView({ ticker, onChangeTicker }) {
  const [inputTicker, setInputTicker] = useState(ticker || "");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (ticker) {
      setInputTicker(ticker);
      loadProjections(ticker);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ticker]);

  async function loadProjections(t) {
    setLoading(true);
    setError(null);
    try {
      const result = await getAllProjections(t);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    if (inputTicker.trim()) {
      onChangeTicker(inputTicker.trim().toUpperCase());
    }
  }

  function formatPrice(val) {
    if (val == null) return "N/A";
    return `$${Number(val).toFixed(2)}`;
  }

  function upsideClass(pct) {
    if (pct > 0) return "";
    return "negative";
  }

  return (
    <div>
      <div className="card">
        <h2>Projections</h2>
        <form className="inline-form" onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Enter ticker (e.g. AAPL)"
            value={inputTicker}
            onChange={(e) => setInputTicker(e.target.value.toUpperCase())}
          />
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? "Loading..." : "Analyze"}
          </button>
        </form>
      </div>

      {error && <div className="error">{error}</div>}
      {loading && <div className="loading">Running projection models...</div>}

      {data && !loading && (
        <>
          {/* Stock header */}
          <div className="card">
            <div className="stock-banner">
              <div>
                <div className="name">{data.stock.name}</div>
                <div className="ticker">{data.stock.ticker}</div>
                <div className="sector">
                  {data.stock.sector} &middot; {data.stock.industry}
                </div>
              </div>
              <div style={{ marginLeft: "auto", textAlign: "right" }}>
                <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>Current Price</div>
                <div className="price">{formatPrice(data.stock.current_price)}</div>
              </div>
            </div>
          </div>

          {/* Price chart with regression */}
          {data.regression && !data.regression.error && (
            <div className="card">
              <h2>Price Trend & Regression</h2>
              <PriceChart regression={data.regression} />
            </div>
          )}

          {/* Projection cards */}
          <div className="projection-grid">
            {/* DCF */}
            <div className="projection-card">
              <h3>DCF Valuation</h3>
              {data.dcf.error ? (
                <div className="error">{data.dcf.error}</div>
              ) : (
                <>
                  <div style={{ marginBottom: "0.75rem" }}>
                    <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>
                      Intrinsic Value Per Share
                    </div>
                    <div className={`price-highlight ${upsideClass(data.dcf.intrinsic_value_per_share - data.stock.current_price)}`}>
                      {formatPrice(data.dcf.intrinsic_value_per_share)}
                    </div>
                    <div style={{ fontSize: "0.85rem", color: data.dcf.intrinsic_value_per_share > data.stock.current_price ? "#3fb950" : "#f85149" }}>
                      {data.dcf.intrinsic_value_per_share > data.stock.current_price
                        ? `${((data.dcf.intrinsic_value_per_share / data.stock.current_price - 1) * 100).toFixed(1)}% upside`
                        : `${((1 - data.dcf.intrinsic_value_per_share / data.stock.current_price) * 100).toFixed(1)}% downside`}
                    </div>
                  </div>
                  <h3 style={{ fontSize: "0.85rem" }}>Assumptions</h3>
                  <ul className="assumption-list">
                    <li><span>Growth Rate</span><span>{data.dcf.assumptions.growth_rate}%</span></li>
                    <li><span>Discount Rate</span><span>{data.dcf.assumptions.discount_rate}%</span></li>
                    <li><span>Terminal Growth</span><span>{data.dcf.assumptions.terminal_growth_rate}%</span></li>
                    <li><span>Base FCF</span><span>${Number(data.dcf.assumptions.base_fcf).toLocaleString()}</span></li>
                    <li><span>Projection Years</span><span>{data.dcf.assumptions.projection_years}</span></li>
                  </ul>
                </>
              )}
            </div>

            {/* Regression */}
            <div className="projection-card">
              <h3>Regression Projection (12mo)</h3>
              {data.regression.error ? (
                <div className="error">{data.regression.error}</div>
              ) : (
                <>
                  <div style={{ marginBottom: "0.75rem" }}>
                    <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>
                      Projected Price
                    </div>
                    <div className={`price-highlight ${upsideClass(data.regression.expected_return_pct)}`}>
                      {formatPrice(data.regression.projected_price)}
                    </div>
                    <div style={{ fontSize: "0.85rem", color: data.regression.expected_return_pct > 0 ? "#3fb950" : "#f85149" }}>
                      {data.regression.expected_return_pct > 0 ? "+" : ""}
                      {data.regression.expected_return_pct}% expected return
                    </div>
                  </div>
                  <ul className="assumption-list">
                    <li><span>Current Price</span><span>{formatPrice(data.regression.current_price)}</span></li>
                    <li><span>Range (95% CI)</span><span>{formatPrice(data.regression.price_low)} – {formatPrice(data.regression.price_high)}</span></li>
                    <li><span>R²</span><span>{data.regression.r_squared}</span></li>
                  </ul>
                </>
              )}
            </div>

            {/* Comparable */}
            <div className="projection-card">
              <h3>Comparable Company Analysis</h3>
              {data.comparable.error ? (
                <div className="error">{data.comparable.error}</div>
              ) : (
                <>
                  {data.comparable.summary && (
                    <div style={{ marginBottom: "0.75rem" }}>
                      <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>
                        Avg Implied Price
                      </div>
                      <div className={`price-highlight ${upsideClass(data.comparable.summary.upside_pct)}`}>
                        {formatPrice(data.comparable.summary.average_implied_price)}
                      </div>
                      <div style={{ fontSize: "0.85rem", color: data.comparable.summary.upside_pct > 0 ? "#3fb950" : "#f85149" }}>
                        {data.comparable.summary.upside_pct > 0 ? "+" : ""}
                        {data.comparable.summary.upside_pct}% vs current
                      </div>
                    </div>
                  )}

                  {data.comparable.pe_valuation && (
                    <ul className="assumption-list">
                      <li><span>Peer Median P/E</span><span>{data.comparable.pe_valuation.median_peer_pe}x</span></li>
                      <li><span>PE Implied Price</span><span>{formatPrice(data.comparable.pe_valuation.implied_price)}</span></li>
                    </ul>
                  )}
                  {data.comparable.forward_pe_valuation && (
                    <ul className="assumption-list" style={{ marginTop: "0.5rem" }}>
                      <li><span>Peer Median Fwd P/E</span><span>{data.comparable.forward_pe_valuation.median_peer_forward_pe}x</span></li>
                      <li><span>Fwd PE Implied Price</span><span>{formatPrice(data.comparable.forward_pe_valuation.implied_price)}</span></li>
                    </ul>
                  )}

                  {data.comparable.comparables && data.comparable.comparables.length > 0 && (
                    <div style={{ marginTop: "0.75rem" }}>
                      <h3 style={{ fontSize: "0.8rem", color: "#8b949e" }}>Comparable Companies</h3>
                      {data.comparable.comparables.map((c) => (
                        <div key={c.ticker} style={{ fontSize: "0.8rem", padding: "0.2rem 0", display: "flex", justifyContent: "space-between" }}>
                          <span className="ticker-tag" style={{ fontSize: "0.8rem" }}>{c.ticker}</span>
                          <span style={{ color: "#8b949e" }}>{c.name}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
