import type { Config } from "tailwindcss";

export default {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0b1220",
        mist: "#eff4ff",
        accent: "#0f766e",
        signal: "#f97316",
        glow: "#22c55e"
      },
      fontFamily: {
        sans: ["Manrope", "ui-sans-serif", "system-ui"]
      },
      boxShadow: {
        panel: "0 24px 60px rgba(15, 23, 42, 0.16)"
      }
    }
  },
  plugins: []
} satisfies Config;
