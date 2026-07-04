"use client";

import { ApprovalQueue } from "@/components/approvals/ApprovalQueue";
import { usePendingActions } from "@/hooks/useActions";

export default function ApprovalsPage() {
  const { data, isLoading, isError } = usePendingActions();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading approval queue...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load approval queue.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Approval Queue</h1>
      <ApprovalQueue actions={data} />
    </div>
  );
}
