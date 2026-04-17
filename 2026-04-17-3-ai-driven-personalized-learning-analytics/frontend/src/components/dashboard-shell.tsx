"use client";

import { ReactNode } from "react";

import { ThemeToggle } from "./theme-toggle";

type Props = {
  title: string;
  subtitle: string;
  children: ReactNode;
};

export function DashboardShell({ title, subtitle, children }: Props) {
  return (
    <main className="mx-auto min-h-screen max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <header className="mb-8 flex flex-col gap-4 rounded-[2rem] border border-white/10 bg-ink px-6 py-8 text-white shadow-panel sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-white/60">Adaptive Learning Intelligence</p>
          <h1 className="mt-3 text-4xl font-black">{title}</h1>
          <p className="mt-3 max-w-2xl text-sm text-white/70">{subtitle}</p>
        </div>
        <ThemeToggle />
      </header>
      {children}
    </main>
  );
}
