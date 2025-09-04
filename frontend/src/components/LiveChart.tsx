import React from "react";
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend
} from "recharts";

export type MetricRow = {
  id: number;
  device_id: string;
  metric: string;
  value: number;
  norm?: number | null;
  ts: string;
};

export default function LiveChart({ data }: { data: MetricRow[] }) {
  const fmtTime = (ts?: string) =>
    ts ? new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "";
  const fmtValue = (v?: number) => (typeof v === "number" ? v.toFixed(0) : "");

  return (
    <div style={{ width: "100%", height: 400, background: "#fff", borderRadius: 12, boxShadow: "0 4px 12px rgba(0,0,0,0.1)", padding: 16 }}>
      <h2 style={{ margin: "0 0 12px 0", fontWeight: 600, fontSize: 20 }}>📈 Live Potentiometer Data</h2>
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
          <XAxis dataKey="ts" tickFormatter={fmtTime} minTickGap={50} />
          <YAxis domain={[0, 4095]} tickFormatter={fmtValue} />
          <Tooltip
            labelFormatter={fmtTime}
            formatter={(v: number) => [`${Number(v).toFixed(0)}`, "Value"]}
            contentStyle={{ borderRadius: 8, boxShadow: "0 2px 8px rgba(0,0,0,0.15)" }}
          />
          <Legend />
          <Line type="monotone" dataKey="value" name="Potentiometer" stroke="#1976d2" strokeWidth={2} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
