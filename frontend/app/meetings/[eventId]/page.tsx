"use client";

import { useParams } from "next/navigation";

import { MeetingDetail } from "@/components/meetings/MeetingDetail";
import { useMeeting } from "@/hooks/useMeetings";

export default function MeetingDetailPage() {
  const params = useParams<{ eventId: string }>();
  const { data, isLoading, isError } = useMeeting(params.eventId);

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading meeting...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load meeting.</p>;

  return <MeetingDetail event={data} />;
}
