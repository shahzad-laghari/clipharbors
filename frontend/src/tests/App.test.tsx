import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import "@/i18n";
import App from "@/App";

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  );
}

describe("App", () => {
  beforeEach(() => {
    window.localStorage.clear();
    document.documentElement.dir = "ltr";
    document.documentElement.lang = "en";
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          status: "ok",
          app: "ClipHarbor",
          version: "1.0.0",
          ffmpeg_available: true,
          ffprobe_available: true,
          deno_available: true,
          deno_meets_min: true,
          active_jobs: 0,
          queued_jobs: 0,
          concurrent_fragments: 4,
          max_concurrent_jobs: 2,
          file_ttl_seconds: 900,
          cache_entries: 0,
          warnings: [],
        }),
      }),
    );
  });

  it("detects platform live when a supported link is typed", async () => {
    const user = userEvent.setup();
    renderApp();
    const input = screen.getByLabelText(/video url/i);
    await user.type(input, "https://www.youtube.com/watch?v=abc123");
    expect(await screen.findByText(/Detected: YouTube/i)).toBeInTheDocument();
  });

  it("switches to Urdu RTL and toggles back to English LTR", async () => {
    const user = userEvent.setup();
    renderApp();
    const langBtn = screen.getByRole("button", { name: "اردو" });
    await user.click(langBtn);
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ur");

    const enBtn = screen.getByRole("button", { name: "English" });
    await user.click(enBtn);
    expect(document.documentElement.dir).toBe("ltr");
  });
});
