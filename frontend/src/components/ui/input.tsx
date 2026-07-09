import { type InputHTMLAttributes, forwardRef } from "react";
import { cn } from "@/lib/utils";

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm text-navy-900 placeholder:text-slate-400 focus:border-teal-500 dark:border-navy-700 dark:bg-navy-950 dark:text-slate-100",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";
