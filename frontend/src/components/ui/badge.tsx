import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-[6px] border px-2 py-0.5 text-xs font-medium",
  {
    variants: {
      tone: {
        neutral: "bg-[var(--surface-subtle)] text-[var(--fg-muted)] border-[var(--border)]",
        accent: "bg-[var(--primary-soft)] text-[var(--primary)] border-[var(--primary)]/25",
        success: "bg-[var(--success-soft)] text-[var(--success)] border-[var(--success-border)]",
        warning: "bg-[var(--warning-soft)] text-[var(--warning)] border-[var(--warning-border)]",
        danger: "bg-[var(--danger-soft)] text-[var(--danger)] border-[var(--danger-border)]",
      },
    },
    defaultVariants: {
      tone: "neutral",
    },
  },
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, tone, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ tone }), className)} {...props} />;
}
