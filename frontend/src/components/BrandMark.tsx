import { cn } from "@/lib/utils";

interface BrandMarkProps {
  className?: string;
}

/**
 * Original flat ClipHarbor mark: a calm harbor arch framing a downward arrow.
 * Colors adapt automatically across light (#17211F / #B84310) and dark (#F3EFE8 / #F59E5B) themes.
 */
export function BrandMark({ className }: BrandMarkProps) {
  return (
    <svg
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
      className={cn("h-7 w-7 shrink-0", className)}
    >
      <path
        d="M5 24.5V16C5 9.925 9.925 5 16 5C22.075 5 27 9.925 27 16V24.5"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinecap="round"
        className="text-[var(--fg)]"
      />
      <line
        x1="3"
        y1="24.5"
        x2="29"
        y2="24.5"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        className="text-[var(--fg)]"
      />
      <path
        d="M16 10.5V20"
        stroke="currentColor"
        strokeWidth="2.3"
        strokeLinecap="round"
        className="text-[var(--primary)]"
      />
      <path
        d="M12 16.2L16 20.2L20 16.2"
        stroke="currentColor"
        strokeWidth="2.3"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="text-[var(--primary)]"
      />
    </svg>
  );
}
