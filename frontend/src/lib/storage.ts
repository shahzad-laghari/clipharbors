import type { Platform } from "./platform";

export interface RecentDownloadItem {
  id: string;
  title: string;
  platform: Platform;
  url: string;
  formatLabel: string;
  fileSizeBytes: number | null;
  savedAt: string;
}

const STORAGE_KEY = "clipharbor.recentDownloads.v1";
const MAX_ITEMS = 25;

export function loadRecentDownloads(): RecentDownloadItem[] {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(
      (item): item is RecentDownloadItem =>
        item &&
        typeof item.id === "string" &&
        typeof item.title === "string" &&
        typeof item.platform === "string" &&
        typeof item.url === "string" &&
        typeof item.formatLabel === "string" &&
        typeof item.savedAt === "string",
    );
  } catch {
    return [];
  }
}

export function saveRecentDownload(item: RecentDownloadItem): RecentDownloadItem[] {
  const existing = loadRecentDownloads().filter((entry) => entry.id !== item.id);
  const next = [item, ...existing].slice(0, MAX_ITEMS);
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage quota errors
  }
  return next;
}

export function removeRecentDownload(id: string): RecentDownloadItem[] {
  const next = loadRecentDownloads().filter((entry) => entry.id !== id);
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore
  }
  return next;
}

export function clearRecentDownloads(): void {
  try {
    window.localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Ignore
  }
}
