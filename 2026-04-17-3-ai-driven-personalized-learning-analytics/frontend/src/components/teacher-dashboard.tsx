"use client";

import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { apiFetch, connectLiveUpdates } from "@/lib/api";
import { MetricCard } from "./metric-card";

export function TeacherDashboard({ token }: { token: string }) {
  const [data, setData] = useState<any | null>(null);

  useEffect(() => {
    apiFetch("/api/analytics/dashboard/teacher/", token).then(setData);
    const socket = connectLiveUpdates(() => {
      apiFetch("/api/analytics/dashboard/teacher/", token).then(setData);
    });
    return () => socket.close();
  }, [token]);

  if (!data) {
    return <div className="panel rounded-3xl p-6">Loading teacher analytics...</div>;
  }

  const snapshot = data.class_snapshot;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-4">
        <MetricCard label="Active students" value={snapshot.active_students ?? 0} hint="Learners contributing to the analytics stream" />
        <MetricCard label="Average score" value={Math.round(snapshot.avg_score ?? 0)} hint="Cross-course performance baseline" />
        <MetricCard label="Average progress" value={`${Math.round(snapshot.avg_progress ?? 0)}%`} hint="Completion across all tracked enrollments" />
        <MetricCard label="Average engagement" value={Math.round(snapshot.avg_engagement ?? 0)} hint="Minutes and clicks combined into one signal" />
      </div>
      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <section className="panel rounded-3xl p-6">
          <h2 className="text-xl font-bold">Class Analytics Trend</h2>
          <div className="mt-6 h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.trend_points}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="metric_date" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="avg_score" fill="#0f766e" radius={[8, 8, 0, 0]} />
                <Bar dataKey="avg_engagement" fill="#f97316" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="panel rounded-3xl p-6">
          <h2 className="text-xl font-bold">At-Risk Student Alert System</h2>
          <div className="mt-5 space-y-3">
            {data.at_risk_students.map((item: any) => (
              <div key={`${item.student_id}-${item.course_title}`} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <p className="font-semibold">{item.student_name}</p>
                <p className="text-sm text-[var(--muted)]">{item.course_title}</p>
                <p className="mt-2 text-sm">Predicted score: {item.predicted_score}</p>
                <p className="text-sm font-semibold text-signal">Risk: {item.risk_level}</p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
