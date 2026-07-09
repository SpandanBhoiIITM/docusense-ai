import type { Config } from "tailwindcss";

/**
 * Design tokens, per the platform's design brief ("professional blue/gray
 * enterprise theme"): we deliberately avoid Tailwind's default blue-600/
 * gray-100 palette (the instant giveaway of an unstyled template) in favor
 * of a deeper navy + slate system with a single teal accent. The teal ties
 * back to the product's actual function — it's used as the "scan line"
 * color on document cards, referencing OCR scanning, which is the one
 * signature visual motif carried through the app.
 */
const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0B1220",
          900: "#0F1B2E",
          800: "#16273F",
          700: "#1E3A5F",
          600: "#2A4E7C",
        },
        slate: {
          50: "#F8FAFC",
          100: "#EEF2F6",
          200: "#E2E8F0",
          400: "#94A3B8",
          500: "#64748B",
          700: "#334155",
        },
        teal: {
          400: "#2DD4BF",
          500: "#14B8A6",
          600: "#0D9488",
        },
        danger: "#DC2626",
        warning: "#D97706",
        success: "#16A34A",
      },
      fontFamily: {
        display: ["var(--font-space-grotesk)", "system-ui", "sans-serif"],
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        mono: ["var(--font-plex-mono)", "monospace"],
      },
      keyframes: {
        scan: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100%)" },
        },
      },
      animation: {
        scan: "scan 1.8s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
