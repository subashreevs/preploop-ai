"use client";

import { useParams } from "next/navigation";

import { ThreadDetail } from "@/components/inbox/ThreadDetail";
import { useEmailThread } from "@/hooks/useEmails";

export default function ThreadDetailPage() {
  const params = useParams<{ threadId: string }>();
  const { data, isLoading, isError } = useEmailThread(params.threadId);

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading thread...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load thread.</p>;

  return <ThreadDetail thread={data} />;
}
