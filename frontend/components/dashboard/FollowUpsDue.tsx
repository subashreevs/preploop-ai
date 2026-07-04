import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { DashboardPayload } from "@/lib/types";

export function FollowUpsDue({ followups }: { followups: DashboardPayload["followups_due"] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Follow-Ups Due</CardTitle>
      </CardHeader>
      <CardContent>
        {followups.length === 0 ? (
          <p className="text-sm text-muted-foreground">No follow-ups due this week.</p>
        ) : (
          <ul className="space-y-2">
            {followups.map((f) => (
              <li key={f.id} className="text-sm">
                <span className="font-medium capitalize">{f.state.replace(/_/g, " ")}</span>{" "}
                <span className="text-muted-foreground">due {f.due_date}</span>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
