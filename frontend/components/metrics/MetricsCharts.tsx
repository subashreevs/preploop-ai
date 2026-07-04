import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { Metrics } from "@/lib/types";

function statCard(label: string, value: string | number) {
  return (
    <Card key={label}>
      <CardHeader>
        <CardTitle>{label}</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-2xl font-semibold">{value}</p>
      </CardContent>
    </Card>
  );
}

export function MetricsCharts({ metrics }: { metrics: Metrics }) {
  const pct = (v: number | null) => (v === null ? "-" : `${Math.round(v * 100)}%`);

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {statCard("Emails Triaged", metrics.emails_triaged)}
      {statCard("Meetings Prepared", metrics.meetings_prepared)}
      {statCard("Drafts Generated", metrics.drafts_generated)}
      {statCard("Drafts Accepted", metrics.drafts_accepted)}
      {statCard("Drafts Rejected", metrics.drafts_rejected)}
      {statCard("Follow-Ups Created", metrics.followups_created)}
      {statCard("Classification Correction Rate", pct(metrics.classification_correction_rate))}
      {statCard(
        "Avg Latency",
        metrics.average_latency_ms !== null ? `${Math.round(metrics.average_latency_ms)}ms` : "-"
      )}
      {statCard("Tool Call Success Rate", pct(metrics.tool_call_success_rate))}
    </div>
  );
}
