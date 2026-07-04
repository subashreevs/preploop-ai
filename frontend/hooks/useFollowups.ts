import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";

export interface FollowupOut {
  id: string;
  thread_id: string | null;
  event_id: string | null;
  meeting_type: string | null;
  state: string;
  due_date: string;
}

export function useFollowups() {
  return useQuery({
    queryKey: ["followups"],
    queryFn: () => api.get<FollowupOut[]>("/followups"),
  });
}
