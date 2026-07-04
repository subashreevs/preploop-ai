import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { CalendarEvent } from "@/lib/types";

export function useMeetings() {
  return useQuery({
    queryKey: ["meetings"],
    queryFn: () => api.get<CalendarEvent[]>("/meetings"),
  });
}

export function useMeeting(eventId: string | null) {
  return useQuery({
    queryKey: ["meetings", eventId],
    queryFn: () => api.get<CalendarEvent>(`/meetings/${eventId}`),
    enabled: !!eventId,
  });
}
