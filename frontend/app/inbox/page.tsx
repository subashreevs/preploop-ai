"use client";

import { ThreadList } from "@/components/inbox/ThreadList";
import { useEmails } from "@/hooks/useEmails";

export default function InboxPage() {
  const { data, isLoading, isError } = useEmails();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading inbox...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load emails.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Inbox Triage</h1>
      <ThreadList threads={data} />
    </div>
  );
}
