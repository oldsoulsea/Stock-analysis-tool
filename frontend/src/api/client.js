const API_BASE = process.env.REACT_APP_API_URL || "";

async function apiFetch(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || "API request failed");
  }
  return res.json();
}

export function searchTickers(query) {
  return apiFetch(`/api/search?q=${encodeURIComponent(query)}`);
}

export function getStockInfo(ticker) {
  return apiFetch(`/api/stock/${ticker}`);
}

export function getStockMetrics(ticker) {
  return apiFetch(`/api/stock/${ticker}/metrics`);
}

export function getScreeningTemplate() {
  return apiFetch("/api/screener/template");
}

export function scoreStock(ticker, qualitative) {
  return apiFetch("/api/screener/score", {
    method: "POST",
    body: JSON.stringify({ ticker, qualitative }),
  });
}

export function rankStocks(stocks) {
  return apiFetch("/api/screener/rank", {
    method: "POST",
    body: JSON.stringify({ stocks }),
  });
}

export function getDCFProjection(ticker, overrides = null) {
  if (overrides) {
    return apiFetch(`/api/projection/${ticker}/dcf`, {
      method: "POST",
      body: JSON.stringify(overrides),
    });
  }
  return apiFetch(`/api/projection/${ticker}/dcf`);
}

export function getRegressionProjection(ticker, months = 12) {
  return apiFetch(`/api/projection/${ticker}/regression?months=${months}`);
}

export function getComparableProjection(ticker) {
  return apiFetch(`/api/projection/${ticker}/comparable`);
}

export function getAllProjections(ticker) {
  return apiFetch(`/api/projection/${ticker}/all`);
}
