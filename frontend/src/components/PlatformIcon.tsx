import type { Platform } from "@/lib/platform";
import { cn } from "@/lib/utils";

interface PlatformIconProps {
  platform: Platform;
  className?: string;
}

export function PlatformIcon({ platform, className }: PlatformIconProps) {
  const base = cn("h-4 w-4 shrink-0", className);
  switch (platform) {
    case "youtube":
      return (
        <svg viewBox="0 0 24 24" className={base} aria-hidden="true" fill="currentColor">
          <rect x="2" y="5" width="20" height="14" rx="4.5" className="text-red-600 dark:text-red-500" />
          <polygon points="10,9 16,12 10,15" fill="#ffffff" />
        </svg>
      );
    case "tiktok":
      return (
        <svg viewBox="0 0 24 24" className={base} aria-hidden="true" fill="currentColor">
          <rect x="2" y="2" width="20" height="20" rx="5" className="text-slate-900 dark:text-slate-100" />
          <path
            d="M14.2 6.5c.3 1.7 1.3 2.8 2.9 3v2.2c-1.1 0-2.1-.4-2.9-1v4.4a3.9 3.9 0 1 1-3.4-3.8v2.3a1.7 1.7 0 1 0 1.2 1.6V6.5h2.2Z"
            className="text-white dark:text-slate-900"
          />
        </svg>
      );
    case "instagram":
      return (
        <svg viewBox="0 0 24 24" className={base} aria-hidden="true" fill="none">
          <rect x="3" y="3" width="18" height="18" rx="5" className="stroke-pink-600 dark:stroke-pink-400" strokeWidth="2" />
          <circle cx="12" cy="12" r="4" className="stroke-pink-600 dark:stroke-pink-400" strokeWidth="2" />
          <circle cx="17.2" cy="6.8" r="1.2" className="fill-pink-600 dark:fill-pink-400" />
        </svg>
      );
    case "facebook":
      return (
        <svg viewBox="0 0 24 24" className={base} aria-hidden="true" fill="currentColor">
          <circle cx="12" cy="12" r="10" className="text-blue-600 dark:text-blue-500" />
          <path
            d="M13.5 19v-6h2l.3-2.3h-2.3V9.2c0-.7.2-1.2 1.2-1.2h1.2V6c-.2 0-.9-.1-1.8-.1-1.8 0-3 1.1-3 3.1v1.7H9.2V13h1.9v6h2.4Z"
            fill="#ffffff"
          />
        </svg>
      );
  }
}
