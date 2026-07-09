import { cn } from "@/lib/utils";
import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  label: string;
  value: number;
  icon: LucideIcon;
  accent?: "teal" | "success" | "warning" | "danger";
}

const ACCENT_CLASSES: Record<NonNullable<StatCardProps["accent"]>, string> = {
  teal: "text-teal-500 border-t-teal-500",
  success: "text-success border-t-success",
  warning: "text-warning border-t-warning",
  danger: "text-danger border-t-danger",
};

/**
 * The signature visual element for the platform (per the design brief):
 * a thin "scan line" that sweeps down the card on hover, referencing the
 * product's actual OCR scanning function rather than being decorative.
 * Respects prefers-reduced-motion globally (see globals.css).
 */
export function StatCard({ label, value, icon: Icon, accent = "teal" }: StatCardProps) {
  return (
    <div
      className={cn(
        "group relative overflow-hidden rounded-lg border border-t-2 border-slate-200 bg-white p-5 shadow-sm dark:border-navy-800 dark:bg-navy-900",
        ACCENT_CLASSES[accent]
      )}
    >
      <div className="pointer-events-none absolute inset-x-0 top-0 h-8 -translate-y-full bg-gradient-to-b from-teal-400/25 to-transparent opacity-0 transition-opacity duration-300 group-hover:translate-y-0 group-hover:animate-scan group-hover:opacity-100" />
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-500 dark:text-slate-400">{label}</span>
        <Icon className={cn("h-4 w-4", ACCENT_CLASSES[accent].split(" ")[0])} />
      </div>
      <p className="mt-2 font-display text-3xl font-semibold text-navy-900 dark:text-slate-50">{value}</p>
    </div>
  );
}
