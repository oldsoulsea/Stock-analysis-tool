import React, { useState, useEffect } from "react";
import { getScreeningTemplate, scoreStock } from "../api/client";

export default function ScreenerDashboard({
  initialTicker,
  scoredStocks,
  setScoredStocks,
  onViewProjections,
}) {
  const [template, setTemplate] = useState(null);
  const [ticker, setTicker] = useState(initialTicker || "");
  const [qualAnswers, setQualAnswers] = useState({});
  const [scoring, setScoring] = useState(false);
  const [currentResult, setCurrentResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getScreeningTemplate()
      .then(setTemplate)
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (initialTicker && initialTicker !== ticker) {
      setTicker(initialTicker);
      setQualAnswers({});
      setCurrentResult(null);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialTicker]);

  function toggleAnswer(id) {
    setQualAnswers((prev) => ({ ...prev, [id]: !prev[id] }));
  }

  async function handleScore() {
    if (!ticker.trim()) return;
    setScoring(true);
    setError(null);
    try {
      const result = await scoreStock(ticker, qualAnswers);
      setCurrentResult(result);
      setScoredStocks((prev) => {
        const filtered = prev.filter(
          (s) => s.ticker !== result.ticker
        );
        return [...filtered, result].sort(
          (a, b) => b.total_score - a.total_score
        );
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setScoring(false);
    }
  }

  function scoreBadge(pct) {
    if (pct >= 70) return "score-high";
    if (pct >= 40) return "score-mid";
    return "score-low";
  }

  return (
    <div>
      {/* Ticker input */}
      <div className="card">
        <h2>Stock Screener</h2>
        <div className="inline-form">
          <input
            type="text"
            placeholder="Enter ticker (e.g. AAPL)"
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
          />
          <button
            className="btn btn-primary"
            onClick={handleScore}
            disabled={scoring || !ticker.trim()}
          >
            {scoring ? "Scoring..." : "Score Stock"}
          </button>
        </div>
        {error && <div className="error" style={{ marginTop: "0.5rem" }}>{error}</div>}
      </div>

      {/* Qualitative checklist */}
      {template && (
        <div className="card">
          <h2>Qualitative Criteria</h2>
          <p style={{ color: "#8b949e", fontSize: "0.85rem", marginBottom: "1rem" }}>
            Toggle each criterion based on your assessment of {ticker || "the stock"}.
          </p>
          {template.qualitative.map((c) => (
            <div key={c.id} className="toggle-row">
              <div className="toggle-label">
                <div className="name">{c.name}</div>
                <div className="note">{c.note}</div>
                <div className="example">e.g. {c.example}</div>
              </div>
              <div
                className={`toggle-switch ${qualAnswers[c.id] ? "on" : ""}`}
                onClick={() => toggleAnswer(c.id)}
              />
            </div>
          ))}
        </div>
      )}

      {/* Current result */}
      {currentResult && (
        <div className="card">
          <h2>Score: {currentResult.ticker}</h2>
          <div style={{ display: "flex", gap: "2rem", marginBottom: "1rem" }}>
            <div>
              <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>Total Score</div>
              <span className={`score-badge ${scoreBadge(currentResult.percentage)}`}>
                {currentResult.total_score} / {currentResult.total_max} ({currentResult.percentage}%)
              </span>
            </div>
            <div>
              <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>Qualitative</div>
              <span>{currentResult.qualitative_score} / {currentResult.qualitative_max}</span>
            </div>
            <div>
              <div style={{ color: "#8b949e", fontSize: "0.8rem" }}>Quantitative</div>
              <span>{currentResult.quantitative_score} / {currentResult.quantitative_max}</span>
            </div>
          </div>

          <h3>Quantitative Details</h3>
          {currentResult.quantitative_details.map((d) => (
            <div key={d.id} className="metric-row">
              <div>
                <span style={{ fontWeight: 600 }}>{d.name}</span>
                <span style={{ color: "#8b949e", marginLeft: "0.5rem", fontSize: "0.8rem" }}>
                  (threshold: {d.higher_is_better ? ">=" : "<="} {d.threshold}{d.unit})
                </span>
              </div>
              <span
                className={`metric-value ${
                  d.value == null ? "metric-na" : d.points ? "metric-pass" : "metric-fail"
                }`}
              >
                {d.value != null ? `${d.value}${d.unit}` : "N/A"}
              </span>
            </div>
          ))}

          <div style={{ marginTop: "1rem" }}>
            <button
              className="btn btn-blue"
              onClick={() => onViewProjections(currentResult.ticker)}
            >
              View Projections
            </button>
          </div>
        </div>
      )}

      {/* Ranked list */}
      {scoredStocks.length > 0 && (
        <div className="card">
          <h2>Scored Stocks (Ranked)</h2>
          <div className="scored-list">
            {scoredStocks.map((s, i) => (
              <div key={s.ticker} className="scored-item">
                <div className="left">
                  <span style={{ color: "#8b949e", fontWeight: 700, width: "2rem" }}>
                    #{i + 1}
                  </span>
                  <span className="ticker-tag">{s.ticker}</span>
                  <span className={`score-badge ${scoreBadge(s.percentage)}`}>
                    {s.total_score}/{s.total_max} ({s.percentage}%)
                  </span>
                </div>
                <div className="right">
                  <button
                    className="btn btn-secondary"
                    onClick={() => {
                      setTicker(s.ticker);
                      setCurrentResult(s);
                    }}
                  >
                    Details
                  </button>
                  <button
                    className="btn btn-blue"
                    onClick={() => onViewProjections(s.ticker)}
                  >
                    Projections
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
