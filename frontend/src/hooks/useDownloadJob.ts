import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  cancelDownloadJob,
  createDownloadJob,
  getJobStatus,
  type ApiError,
  type JobResponse,
} from "@/lib/api";

const ACTIVE_STATUSES = new Set(["queued", "extracting", "downloading", "merging"]);

interface UseDownloadJobOptions {
  onReady?: (job: JobResponse) => void;
}

export function useDownloadJob(options?: UseDownloadJobOptions) {
  const [jobId, setJobId] = useState<string | null>(null);
  const [lastRequest, setLastRequest] = useState<{ url: string; formatId: string } | null>(null);
  const notifiedIds = useRef<Set<string>>(new Set());
  const queryClient = useQueryClient();

  const startMutation = useMutation<JobResponse, ApiError, { url: string; formatId: string }>({
    mutationFn: ({ url, formatId }) => createDownloadJob(url, formatId),
    onSuccess: (job, vars) => {
      setLastRequest(vars);
      setJobId(job.id);
      queryClient.setQueryData(["job", job.id], job);
    },
  });

  const jobQuery = useQuery<JobResponse, ApiError>({
    queryKey: ["job", jobId],
    queryFn: () => getJobStatus(jobId!),
    enabled: Boolean(jobId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (!status || ACTIVE_STATUSES.has(status)) return 1000;
      return false;
    },
  });

  const cancelMutation = useMutation<JobResponse, ApiError, string>({
    mutationFn: (id) => cancelDownloadJob(id),
    onSuccess: (job) => {
      queryClient.setQueryData(["job", job.id], job);
    },
  });

  const currentJob = jobQuery.data ?? startMutation.data ?? null;

  useEffect(() => {
    if (currentJob && currentJob.status === "ready" && !notifiedIds.current.has(currentJob.id)) {
      notifiedIds.current.add(currentJob.id);
      options?.onReady?.(currentJob);
    }
  }, [currentJob, options]);

  const start = useCallback(
    (url: string, formatId: string) => {
      startMutation.reset();
      startMutation.mutate({ url, formatId });
    },
    [startMutation],
  );

  const cancel = useCallback(() => {
    if (currentJob?.id) {
      cancelMutation.mutate(currentJob.id);
    }
  }, [cancelMutation, currentJob?.id]);

  const retry = useCallback(() => {
    if (lastRequest) {
      startMutation.mutate(lastRequest);
    }
  }, [lastRequest, startMutation]);

  const reset = useCallback(() => {
    setJobId(null);
    setLastRequest(null);
    startMutation.reset();
    cancelMutation.reset();
  }, [cancelMutation, startMutation]);

  return {
    job: currentJob,
    isStarting: startMutation.isPending,
    isCancelling: cancelMutation.isPending,
    startError: startMutation.error,
    canRetry: Boolean(lastRequest),
    start,
    cancel,
    retry,
    reset,
  };
}
