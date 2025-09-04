import React, { useEffect, useRef, useState } from "react";
import LiveChart from "./components/LiveChart";

const HTTP = import.meta.env.VITE_BACKEND_HTTP || "http://localhost:8000";
const WS   = import.meta.env.VITE_BACKEND_WS   || "ws://localhost:8000/ws";

export default function App() {
  return (
    <div style={{ fontFamily: "system-ui", background: "#f8f9fa", minHeight: "100vh", padding: "2rem" }}>
      <header style={{ marginBottom: "2rem" }}>
        <h1 style={{ fontSize: "2rem", margin: 0, color: "#333" }}>ESP32 IoT Dashboard</h1>
        <p style={{ margin: "0.25rem 0 0 0", color: "#666" }}>Backend: {HTTP} · WebSocket: {WS}</p>
      </header>
      <LiveChartContainer />
    </div>
  );
}

type MetricRow = { id:number; device_id:string; metric:string; value:number; norm?:number|null; ts:string };

function LiveChartContainer() {
  const [data, setData] = useState<MetricRow[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    fetch(`${HTTP}/metrics/latest?metric=pot&limit=200`)
      .then(r => r.json())
      .then((rows: MetricRow[]) => setData(rows))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const ws = new WebSocket(WS);
    wsRef.current = ws;
    ws.onmessage = (evt) => {
      try {
        const msg: MetricRow = JSON.parse(evt.data);
        if (msg.metric === "pot") setData(prev => [...prev.slice(-199), msg]);
      } catch {}
    };
    return () => ws.close();
  }, []);

  return <LiveChart data={data} />;
}
