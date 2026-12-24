import { describe, expect, it } from "vitest";
import { detectPlatform, isProbablyValidVideoUrl } from "@/lib/platform";

describe("detectPlatform", () => {
  it("detects supported HTTPS hosts", () => {
    expect(detectPlatform("https://www.youtube.com/watch?v=abc")).toBe("youtube");
    expect(detectPlatform("https://youtu.be/abc")).toBe("youtube");
    expect(detectPlatform("https://www.tiktok.com/@u/video/123")).toBe("tiktok");
    expect(detectPlatform("https://vm.tiktok.com/ZM123/")).toBe("tiktok");
    expect(detectPlatform("https://www.instagram.com/reel/xyz/")).toBe("instagram");
    expect(detectPlatform("https://fb.watch/abc/")).toBe("facebook");
  });

  it("rejects non-HTTPS, lookalikes, and private hosts", () => {
    expect(detectPlatform("http://www.youtube.com/watch?v=abc")).toBeNull();
    expect(detectPlatform("https://evil-youtube.com/watch?v=abc")).toBeNull();
    expect(detectPlatform("https://127.0.0.1/watch?v=abc")).toBeNull();
    expect(detectPlatform("https://user:pass@www.youtube.com/watch?v=abc")).toBeNull();
    expect(isProbablyValidVideoUrl("https://www.youtube.com/")).toBe(false);
    expect(isProbablyValidVideoUrl("https://www.youtube.com/watch?v=abc")).toBe(true);
  });
});
