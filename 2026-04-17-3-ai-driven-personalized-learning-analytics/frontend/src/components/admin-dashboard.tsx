"use client";

import { useEffect, useState } from "react";
import { Line, LineChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { apiFetch } from "@/lib/api";
import { MetricCard } from "./metric-card";

export function AdminDashboard({ token }: { token: string }) {
  const [data, setData] = useState<any | null>(null);

  useEffect(() => {
    apiFetch("/api/analytics/dashboard/admin/", token).then(setData);
  }, [token]);

  if (!data) {
    return <div className="panel rounded-3xl p-6">Loading admin analytics...</div>;
  }

  const overview = data.system_overview;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3 lg:grid-cols-6">
        <MetricCard label="Users" value={overview.users} hint="Total registered platform users" />
        <MetricCard label="Students" value={overview.students} hint="Tracked learners" />
        <MetricCard label="Teachers" value={overview.teachers} hint="Educators with class access" />
        <MetricCard label="Courses" value={overview.courses} hint="Catalog entities driving recommendations" />
        <MetricCard label="Events" value={overview.events_ingested} hint="Raw LMS and activity stream records" />
        <MetricCard label="Alerts" value={overview.active_alerts} hint="Open proactive intervention flags" />
      </div>
      <div className="grid gap-6 lg:grid-cols-[1.7fr_1fr]">
        <section className="panel rounded-3xl p-6">
          <h2 className="text-xl font-bold">System Usage</h2>
          <div className="mt-6 h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.usage}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="metric_date" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="total_minutes" stroke="#0f766e" strokeWidth={3} />
                <Line type="monotone" dataKey="avg_score" stroke="#f97316" strokeWidth={3} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="panel rounded-3xl p-6">
          <h2 className="text-xl font-bold">Privacy & Compliance</h2>
          <div className="mt-5 space-y-4 text-sm">
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-semibold">GDPR</p>
              <p className="mt-2 text-[var(--muted)]">Consent tracking, anonymization endpoint, and role-based exposure controls are enabled.</p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-semibold">ISO/IEC 27001</p>
              <p className="mt-2 text-[var(--muted)]">{data.privacy.iso_27001_controls.join(", ")}</p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="font-semibold">ISO 21001</p>
              <p className="mt-2 text-[var(--muted)]">{data.privacy.iso_21001_alignment.join(", ")}</p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
