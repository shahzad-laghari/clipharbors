import { beforeEach, describe, expect, it } from "vitest";
import {
  clearRecentDownloads,
  loadRecentDownloads,
  removeRecentDownload,
  saveRecentDownload,
} from "@/lib/storage";

describe("recent download storage", () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  it("saves, removes, and clears items", () => {
    saveRecentDownload({
      id: "job1",
      title: "Demo",
      platform: "youtube",
      url: "https://www.youtube.com/watch?v=1",
      formatLabel: "1080p MP4",
      fileSizeBytes: 1024,
      savedAt: "2026-01-01T00:00:00Z",
    });
    expect(loadRecentDownloads()).toHaveLength(1);
    removeRecentDownload("job1");
    expect(loadRecentDownloads()).toHaveLength(0);
    saveRecentDownload({
      id: "job2",
      title: "Demo 2",
      platform: "tiktok",
      url: "https://www.tiktok.com/@a/video/2",
      formatLabel: "720p MP4",
      fileSizeBytes: null,
      savedAt: "2026-01-01T00:00:00Z",
    });
    clearRecentDownloads();
    expect(loadRecentDownloads()).toHaveLength(0);
  });
});
