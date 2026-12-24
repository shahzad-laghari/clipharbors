export type Platform = "youtube" | "tiktok" | "instagram" | "facebook";

const PLATFORM_HOSTS: Record<Platform, Set<string>> = {
  youtube: new Set([
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "music.youtube.com",
  ]),
  tiktok: new Set([
    "tiktok.com",
    "www.tiktok.com",
    "m.tiktok.com",
    "vm.tiktok.com",
    "vt.tiktok.com",
  ]),
  instagram: new Set([
    "instagram.com",
    "www.instagram.com",
    "m.instagram.com",
  ]),
  facebook: new Set([
    "facebook.com",
    "www.facebook.com",
    "m.facebook.com",
    "web.facebook.com",
    "fb.watch",
  ]),
};

export const PLATFORM_LABELS: Record<Platform, string> = {
  youtube: "YouTube",
  tiktok: "TikTok",
  instagram: "Instagram",
  facebook: "Facebook",
};

export function detectPlatform(rawUrl: string): Platform | null {
  const trimmed = rawUrl.trim();
  if (!trimmed) return null;
  let parsed: URL;
  try {
    parsed = new URL(trimmed);
  } catch {
    return null;
  }
  if (parsed.protocol !== "https:") return null;
  if (parsed.username || parsed.password) return null;
  if (parsed.port && parsed.port !== "443") return null;

  const host = parsed.hostname.toLowerCase().replace(/\.$/, "");
  for (const [platform, hosts] of Object.entries(PLATFORM_HOSTS) as [Platform, Set<string>][]) {
    if (hosts.has(host)) return platform;
  }
  return null;
}

export function isProbablyValidVideoUrl(rawUrl: string): boolean {
  const trimmed = rawUrl.trim();
  if (!detectPlatform(trimmed)) return false;
  try {
    const parsed = new URL(trimmed);
    return parsed.pathname.length > 1;
  } catch {
    return false;
  }
}
