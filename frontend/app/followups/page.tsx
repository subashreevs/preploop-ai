"use client";

import { FollowUpTracker } from "@/components/followups/FollowUpTracker";
import { useFollowups } from "@/hooks/useFollowups";

export default function FollowupsPage() {
  const { data, isLoading, isError } = useFollowups();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading follow-ups...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load follow-ups.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Follow-Up Tracker</h1>
      <FollowUpTracker followups={data} />
    </div>
  );
}
