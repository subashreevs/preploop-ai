import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { AgentActionLog, Metrics } from "@/lib/types";

export function useLogs() {
  return useQuery({
    queryKey: ["logs"],
    queryFn: () => api.get<AgentActionLog[]>("/logs"),
  });
}

export function useMetrics() {
  return useQuery({
    queryKey: ["metrics"],
    queryFn: () => api.get<Metrics>("/metrics"),
  });
}
