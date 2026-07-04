import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { EmailThread, EmailThreadDetail } from "@/lib/types";

export function useEmails() {
  return useQuery({
    queryKey: ["emails"],
    queryFn: () => api.get<EmailThread[]>("/emails"),
  });
}

export function useEmailThread(threadId: string | null) {
  return useQuery({
    queryKey: ["emails", threadId],
    queryFn: () => api.get<EmailThreadDetail>(`/emails/${threadId}`),
    enabled: !!threadId,
  });
}

export function useTriageThread(threadId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<EmailThreadDetail>(`/emails/${threadId}/triage`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["emails", threadId] });
      queryClient.invalidateQueries({ queryKey: ["emails"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}
