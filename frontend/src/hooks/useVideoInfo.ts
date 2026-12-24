import { useMutation } from "@tanstack/react-query";
import { fetchVideoInfo, type ApiError, type VideoInfoResponse } from "@/lib/api";

export function useVideoInfo() {
  return useMutation<VideoInfoResponse, ApiError, string>({
    mutationFn: (url: string) => fetchVideoInfo(url),
  });
}
