import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { PrepBrief } from "@/lib/types";

export function usePrepBriefs() {
  return useQuery({
    queryKey: ["prep-briefs"],
    queryFn: () => api.get<PrepBrief[]>("/prep-briefs"),
  });
}

export function usePrepBrief(briefId: string | null) {
  return useQuery({
    queryKey: ["prep-briefs", briefId],
    queryFn: () => api.get<PrepBrief>(`/prep-briefs/${briefId}`),
    enabled: !!briefId,
  });
}

export function useRatePrepBrief(briefId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (helpfulness_rating: number) =>
      api.post<PrepBrief>(`/prep-briefs/${briefId}/feedback`, { helpfulness_rating }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["prep-briefs", briefId] });
    },
  });
}

export function useGeneratePrepBrief(eventId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<PrepBrief>(`/meetings/${eventId}/generate-prep`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["prep-briefs"] });
      queryClient.invalidateQueries({ queryKey: ["meetings", eventId] });
      queryClient.invalidateQueries({ queryKey: ["meetings"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}
