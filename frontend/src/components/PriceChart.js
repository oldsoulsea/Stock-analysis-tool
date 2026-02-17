import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";

export default function PriceChart({ regression }) {
  if (!regression || !regression.trend_line || regression.trend_line.length === 0) {
    return <div className="error">No price data available for chart.</div>;
  }

  // Merge trend line data — each point has {date, trend}
  // We need to add actual prices. The trend_line dates correspond to price_history dates.
  const data = regression.trend_line.map((point) => ({
    date: point.date.slice(0, 10),
    trend: point.trend,
  }));

  // Add projected point
  const lastDate = data[data.length - 1]?.date || "";
  data.push({
    date: `+${regression.projection_months}mo`,
    trend: regression.projected_price,
    projected: regression.projected_price,
    low: regression.price_low,
    high: regression.price_high,
  });

  // Show every Nth label to avoid crowding
  const labelInterval = Math.max(1, Math.floor(data.length / 8));

  return (
    <div style={{ width: "100%", height: 300 }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 10, right: 30, left: 10, bottom: 5 }}>
          <XAxis
            dataKey="date"
            tick={{ fill: "#8b949e", fontSize: 11 }}
            interval={labelInterval}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#8b949e", fontSize: 11 }}
            tickLine={false}
            domain={["auto", "auto"]}
            tickFormatter={(v) => `$${v.toFixed(0)}`}
          />
          <Tooltip
            contentStyle={{
              background: "#161b22",
              border: "1px solid #30363d",
              borderRadius: 6,
              color: "#e1e4e8",
            }}
            formatter={(val) => [`$${Number(val).toFixed(2)}`, ""]}
          />
          <Line
            type="monotone"
            dataKey="trend"
            stroke="#58a6ff"
            strokeWidth={2}
            dot={false}
          />
          {regression.projected_price && (
            <ReferenceLine
              y={regression.projected_price}
              stroke="#3fb950"
              strokeDasharray="4 4"
              label={{
                value: `Proj: $${regression.projected_price.toFixed(2)}`,
                fill: "#3fb950",
                fontSize: 12,
                position: "right",
              }}
            />
          )}
          {regression.current_price && (
            <ReferenceLine
              y={regression.current_price}
              stroke="#8b949e"
              strokeDasharray="3 3"
              label={{
                value: `Now: $${regression.current_price.toFixed(2)}`,
                fill: "#8b949e",
                fontSize: 12,
                position: "left",
              }}
            />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
