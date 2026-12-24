import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "focus-ring inline-flex items-center justify-center gap-2 rounded-[8px] text-sm font-medium transition-colors duration-150 disabled:pointer-events-none cursor-pointer",
  {
    variants: {
      variant: {
        primary:
          "bg-[var(--primary)] text-[var(--primary-fg)] hover:bg-[var(--primary-hover)] disabled:bg-[var(--surface-subtle)] disabled:text-[var(--fg-muted)] disabled:border disabled:border-[var(--border)]",
        secondary:
          "bg-[var(--surface)] text-[var(--fg)] border border-[var(--border-strong)] hover:bg-[var(--surface-subtle)] disabled:opacity-55",
        ghost:
          "text-[var(--fg-muted)] hover:text-[var(--fg)] hover:bg-[var(--surface-subtle)] disabled:opacity-50",
        danger:
          "bg-[var(--danger-soft)] text-[var(--danger)] border border-[var(--danger-border)] hover:opacity-90 disabled:opacity-55",
        success:
          "bg-[var(--success)] text-white dark:text-[#0d1f17] hover:opacity-95 disabled:opacity-55",
      },
      size: {
        sm: "h-9 px-3 text-xs",
        md: "h-10 px-4",
        lg: "h-12 px-5 text-sm font-semibold",
        icon: "h-9 w-9 p-0",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  },
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button
      ref={ref}
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  ),
);
Button.displayName = "Button";
