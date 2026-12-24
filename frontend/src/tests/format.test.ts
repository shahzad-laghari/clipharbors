import { describe, expect, it } from "vitest";
import { formatBytes, formatDuration, formatElapsed, formatSpeed } from "@/lib/format";

describe("format helpers", () => {
  it("formats durations cleanly", () => {
    expect(formatDuration(0)).toBe("0:00");
    expect(formatDuration(65)).toBe("1:05");
    expect(formatDuration(3661)).toBe("1:01:01");
    expect(formatDuration(null)).toBe("—");
  });

  it("formats bytes, speed, and elapsed time", () => {
    expect(formatBytes(1024)).toBe("1.0 KB");
    expect(formatBytes(5 * 1024 * 1024)).toBe("5.0 MB");
    expect(formatBytes(null)).toBeNull();
    expect(formatSpeed(2 * 1024 * 1024)).toBe("2.0 MB/s");
    expect(formatElapsed(450)).toBe("450 ms");
    expect(formatElapsed(2350)).toBe("2.4 s");
  });
});
