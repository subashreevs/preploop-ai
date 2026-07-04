import Link from "next/link";

import { Card, CardContent } from "@/components/ui/Card";
import type { CalendarEvent } from "@/lib/types";

export function MeetingList({ events }: { events: CalendarEvent[] }) {
  const now = Date.now();
  const upcoming = events.filter((e) => new Date(e.start_time).getTime() >= now);
  const past = events.filter((e) => new Date(e.start_time).getTime() < now);

  const renderGroup = (title: string, group: CalendarEvent[]) => (
    <div className="space-y-2">
      <h2 className="text-sm font-semibold text-muted-foreground">{title}</h2>
      {group.length === 0 && <p className="text-sm text-muted-foreground">None.</p>}
      {group.map((e) => (
        <Link key={e.id} href={`/meetings/${e.id}`}>
          <Card className="transition-colors hover:bg-muted/50">
            <CardContent className="flex items-center justify-between">
              <div>
                <p className="font-medium">{e.title}</p>
                <p className="text-xs text-muted-foreground">
                  {new Date(e.start_time).toLocaleString()}
                </p>
              </div>
              <div className="text-right text-xs text-muted-foreground">
                <p className="capitalize">{e.event_type?.replace(/_/g, " ") ?? "unclassified"}</p>
                <p className="capitalize">{e.prep_status.replace(/_/g, " ")}</p>
              </div>
            </CardContent>
          </Card>
        </Link>
      ))}
    </div>
  );

  return (
    <div className="space-y-6">
      {renderGroup("Upcoming", upcoming)}
      {renderGroup("Past", past)}
    </div>
  );
}
