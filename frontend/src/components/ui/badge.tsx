import { type HTMLAttributes } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium", {
  variants: {
    tone: {
      neutral: "bg-slate-100 text-slate-700 dark:bg-navy-800 dark:text-slate-300",
      pending: "bg-slate-100 text-slate-600 dark:bg-navy-800 dark:text-slate-400",
      processing: "bg-teal-500/15 text-teal-600 dark:text-teal-400",
      completed: "bg-success/15 text-success",
      failed: "bg-danger/15 text-danger",
      needs_review: "bg-warning/15 text-warning",
    },
  },
  defaultVariants: { tone: "neutral" },
});

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement>, VariantProps<typeof badgeVariants> {}

export function Badge({ className, tone, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ tone }), className)} {...props} />;
}
