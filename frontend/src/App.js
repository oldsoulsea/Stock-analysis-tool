import React, { useState } from "react";
import StockSearch from "./components/StockSearch";
import ScreenerDashboard from "./components/ScreenerDashboard";
import ProjectionView from "./components/ProjectionView";
import "./App.css";

const TABS = ["Search", "Screener", "Projections"];

export default function App() {
  const [activeTab, setActiveTab] = useState("Search");
  const [selectedTicker, setSelectedTicker] = useState(null);
  const [scoredStocks, setScoredStocks] = useState([]);

  function handleSelectStock(ticker) {
    setSelectedTicker(ticker);
  }

  function handleViewProjections(ticker) {
    setSelectedTicker(ticker);
    setActiveTab("Projections");
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Stock Analysis Tool</h1>
        <nav className="tab-nav">
          {TABS.map((tab) => (
            <button
              key={tab}
              className={`tab-btn ${activeTab === tab ? "active" : ""}`}
              onClick={() => setActiveTab(tab)}
            >
              {tab}
            </button>
          ))}
        </nav>
      </header>

      <main className="app-main">
        {activeTab === "Search" && (
          <StockSearch
            onSelect={handleSelectStock}
            onScreenStock={(ticker) => {
              setSelectedTicker(ticker);
              setActiveTab("Screener");
            }}
            selectedTicker={selectedTicker}
          />
        )}
        {activeTab === "Screener" && (
          <ScreenerDashboard
            initialTicker={selectedTicker}
            scoredStocks={scoredStocks}
            setScoredStocks={setScoredStocks}
            onViewProjections={handleViewProjections}
          />
        )}
        {activeTab === "Projections" && (
          <ProjectionView
            ticker={selectedTicker}
            onChangeTicker={setSelectedTicker}
          />
        )}
      </main>
    </div>
  );
}
