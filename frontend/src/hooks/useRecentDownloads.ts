import { useCallback, useState } from "react";
import {
  clearRecentDownloads,
  loadRecentDownloads,
  removeRecentDownload,
  saveRecentDownload,
  type RecentDownloadItem,
} from "@/lib/storage";

export function useRecentDownloads() {
  const [items, setItems] = useState<RecentDownloadItem[]>(() => loadRecentDownloads());

  const add = useCallback((item: RecentDownloadItem) => {
    setItems(saveRecentDownload(item));
  }, []);

  const remove = useCallback((id: string) => {
    setItems(removeRecentDownload(id));
  }, []);

  const clear = useCallback(() => {
    clearRecentDownloads();
    setItems([]);
  }, []);

  return { items, add, remove, clear };
}
