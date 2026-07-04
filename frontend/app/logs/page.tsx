"use client";

import { AgentLogTimeline } from "@/components/shared/AgentLogTimeline";
import { useLogs } from "@/hooks/useLogs";

export default function LogsPage() {
  const { data, isLoading, isError } = useLogs();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading agent logs...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load agent logs.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Agent Logs</h1>
      <AgentLogTimeline logs={data} />
    </div>
  );
}
