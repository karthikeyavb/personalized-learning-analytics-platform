import "./globals.css";

import type { Metadata } from "next";


export const metadata: Metadata = {
  title: "Adaptive Learning Analytics",
  description: "AI-driven personalized learning analytics platform"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
