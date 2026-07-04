"use client";

import { MetricsCharts } from "@/components/metrics/MetricsCharts";
import { useMetrics } from "@/hooks/useLogs";

export default function MetricsPage() {
  const { data, isLoading, isError } = useMetrics();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading metrics...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load metrics.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Metrics</h1>
      <MetricsCharts metrics={data} />
    </div>
  );
}
