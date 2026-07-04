import { Card, CardContent } from "@/components/ui/Card";
import { StatusPill } from "@/components/shared/StatusPill";
import type { FollowupOut } from "@/hooks/useFollowups";

export function FollowUpTracker({ followups }: { followups: FollowupOut[] }) {
  if (followups.length === 0) {
    return <p className="text-sm text-muted-foreground">No follow-ups tracked yet.</p>;
  }

  return (
    <div className="space-y-2">
      {followups.map((f) => (
        <Card key={f.id}>
          <CardContent className="flex items-center justify-between">
            <div>
              <p className="font-medium capitalize">{f.meeting_type?.replace(/_/g, " ") ?? "Follow-up"}</p>
              <p className="text-xs text-muted-foreground">Due {f.due_date}</p>
            </div>
            <StatusPill status={f.state} />
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
