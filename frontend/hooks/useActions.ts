import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { ProposedAction } from "@/lib/types";

export function usePendingActions() {
  return useQuery({
    queryKey: ["actions", "pending"],
    queryFn: () => api.get<ProposedAction[]>("/actions/pending"),
  });
}

function useActionMutation(verb: "approve" | "reject" | "execute") {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (actionId: string) => api.post<ProposedAction>(`/actions/${actionId}/${verb}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["actions", "pending"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}

export function useApproveAction() {
  return useActionMutation("approve");
}

export function useRejectAction() {
  return useActionMutation("reject");
}

export function useExecuteAction() {
  return useActionMutation("execute");
}

export function useEditAction() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ actionId, payload }: { actionId: string; payload: Record<string, unknown> }) =>
      api.post<ProposedAction>(`/actions/${actionId}/edit`, { payload }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["actions", "pending"] });
    },
  });
}

export function useProposeThankYou() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (eventId: string) =>
      api.post<ProposedAction>("/actions/propose-thank-you", { event_id: eventId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["actions", "pending"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });
}
