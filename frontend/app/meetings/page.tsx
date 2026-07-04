"use client";

import { MeetingList } from "@/components/meetings/MeetingList";
import { useMeetings } from "@/hooks/useMeetings";

export default function MeetingsPage() {
  const { data, isLoading, isError } = useMeetings();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading meetings...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load meetings.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Meetings</h1>
      <MeetingList events={data} />
    </div>
  );
}
