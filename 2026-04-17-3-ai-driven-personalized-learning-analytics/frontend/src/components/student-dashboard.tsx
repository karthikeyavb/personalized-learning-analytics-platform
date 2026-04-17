"use client";

import { useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

import { apiFetch, connectLiveUpdates } from "@/lib/api";
import { MetricCard } from "./metric-card";

export function StudentDashboard({ token }: { token: string }) {
  const [data, setData] = useState<any | null>(null);
  const [liveStatus, setLiveStatus] = useState("Connecting");

  useEffect(() => {
    apiFetch("/api/analytics/dashboard/student/", token).then(setData);
    const socket = connectLiveUpdates(() => {
      setLiveStatus("Updated just now");
      apiFetch("/api/analytics/dashboard/student/", token).then(setData);
    });
    socket.onopen = () => setLiveStatus("Live");
    socket.onerror = () => setLiveStatus("Retrying");
    return () => socket.close();
  }, [token]);

  if (!data) {
    return <div className="panel rounded-3xl p-6">Loading student analytics...</div>;
  }

  const latestMetric = data.metrics?.[0];
  const chartData = [...data.metrics].reverse().map((item: any) => ({
    date: item.metric_date,
    actual: item.assessment_score,
    predicted: item.predicted_score
  }));

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Predicted score" value={latestMetric?.predicted_score ?? 0} hint="Forecast for the next evaluation window" />
        <MetricCard label="Risk level" value={latestMetric?.risk_level ?? "low"} hint="At-risk alert system status" />
        <MetricCard label="Live stream" value={liveStatus} hint="Real-time activity processing from Kafka" />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.8fr_1fr]">
        <section className="panel rounded-3xl p-6 shadow-panel">
          <div className="mb-6 flex items-end justify-between">
            <div>
              <h2 className="text-xl font-bold">Progress Prediction Graph</h2>
              <p className="text-sm text-[var(--muted)]">Compare current and predicted outcomes as new activity arrives.</p>
            </div>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="actual" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="0%" stopColor="#0f766e" stopOpacity={0.5} />
                    <stop offset="100%" stopColor="#0f766e" stopOpacity={0.05} />
                  </linearGradient>
                  <linearGradient id="predicted" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="0%" stopColor="#f97316" stopOpacity={0.5} />
                    <stop offset="100%" stopColor="#f97316" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="actual" stroke="#0f766e" fill="url(#actual)" />
                <Area type="monotone" dataKey="predicted" stroke="#f97316" fill="url(#predicted)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="panel rounded-3xl p-6 shadow-panel">
          <h2 className="text-xl font-bold">Adaptive Learning Path</h2>
          <p className="mt-2 text-sm text-[var(--muted)]">AI-generated next steps based on engagement, peer patterns, and content fit.</p>
          <div className="mt-6 space-y-4">
            {data.recommendations.map((item: any, index: number) => (
              <div key={item.course_id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Stage {index + 1}</p>
                <p className="mt-2 font-semibold">{item.course_title}</p>
                <p className="mt-2 text-sm text-[var(--muted)]">{item.reason}</p>
                <p className="mt-3 text-sm font-semibold text-accent">Hybrid score: {item.score}</p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
