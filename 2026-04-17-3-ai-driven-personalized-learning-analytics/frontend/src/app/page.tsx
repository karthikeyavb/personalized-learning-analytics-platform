"use client";

import { useState } from "react";

import { AdminDashboard } from "@/components/admin-dashboard";
import { DashboardShell } from "@/components/dashboard-shell";
import { StudentDashboard } from "@/components/student-dashboard";
import { TeacherDashboard } from "@/components/teacher-dashboard";
import { login } from "@/lib/api";

type SessionState = {
  token: string;
  role: "student" | "teacher" | "admin";
  name: string;
} | null;

export default function HomePage() {
  const [session, setSession] = useState<SessionState>(null);
  const [username, setUsername] = useState("student1");
  const [password, setPassword] = useState("student1234");
  const [error, setError] = useState("");

  const handleLogin = async () => {
    try {
      setError("");
      const result = await login(username, password);
      setSession({
        token: result.access,
        role: result.user.role,
        name: result.user.display_name
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    }
  };

  if (!session) {
    return (
      <DashboardShell
        title="AI-Driven Personalized Learning Analytics"
        subtitle="A full-stack adaptive learning platform with real-time ingestion, ML-powered recommendations, and educator dashboards."
      >
        <div className="grid gap-6 lg:grid-cols-[1.3fr_1fr]">
          <section className="panel rounded-[2rem] p-8 shadow-panel">
            <p className="text-sm uppercase tracking-[0.2em] text-accent">Architecture</p>
            <pre className="mt-4 overflow-x-auto rounded-3xl bg-ink p-6 text-sm text-white">
{`[Next.js Dashboard]
       |
       v
[Django API + JWT + Channels] <-> [Redis]
       |           |
       |           +--> WebSocket live updates
       |
       +--> [PostgreSQL]
       |
       +--> [FastAPI ML Service]
       |
       +--> [Kafka Topic: student-activity]
                     |
          +----------+----------+
          |                     |
          v                     v
[Python Analytics Consumer]   [Spark Streaming]
          |                     |
          +----> update DB <----+
                     |
                     v
               [At-risk Alerts]`}
            </pre>
          </section>
          <section className="panel rounded-[2rem] p-8 shadow-panel">
            <h2 className="text-2xl font-bold">Sign in to demo</h2>
            <p className="mt-2 text-sm text-[var(--muted)]">Use `admin/admin1234`, `teacher/teacher1234`, or `student1/student1234`.</p>
            <div className="mt-6 space-y-4">
              <input value={username} onChange={(e) => setUsername(e.target.value)} className="w-full rounded-2xl border border-white/10 bg-white/10 px-4 py-3 outline-none" placeholder="Username" />
              <input value={password} onChange={(e) => setPassword(e.target.value)} type="password" className="w-full rounded-2xl border border-white/10 bg-white/10 px-4 py-3 outline-none" placeholder="Password" />
              <button onClick={handleLogin} className="w-full rounded-2xl bg-accent px-4 py-3 font-semibold text-white transition hover:brightness-110">
                Enter dashboard
              </button>
              {error ? <p className="text-sm text-red-500">{error}</p> : null}
            </div>
          </section>
        </div>
      </DashboardShell>
    );
  }

  return (
    <DashboardShell
      title={`Welcome, ${session.name}`}
      subtitle="Live adaptive insights for students, teachers, and administrators. Recommendations and alerts refresh as new activity events flow through Kafka."
    >
      {session.role === "student" ? <StudentDashboard token={session.token} /> : null}
      {session.role === "teacher" ? <TeacherDashboard token={session.token} /> : null}
      {session.role === "admin" ? <AdminDashboard token={session.token} /> : null}
    </DashboardShell>
  );
}
