import { AlertTriangle } from "lucide-react";
import { useTranslation } from "react-i18next";

interface ErrorBannerProps {
  code?: string;
  message: string;
}

export function ErrorBanner({ code, message }: ErrorBannerProps) {
  const { t } = useTranslation();
  const localized = code ? t(`errors.${code}`, { defaultValue: message }) : message;

  return (
    <div
      role="alert"
      className="animate-reveal flex items-start gap-3 rounded-[10px] border border-[var(--danger-border)] bg-[var(--danger-soft)] p-4 text-sm text-[var(--danger)]"
    >
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
      <span className="leading-relaxed">{localized}</span>
    </div>
  );
}
