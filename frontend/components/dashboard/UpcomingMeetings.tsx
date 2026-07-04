import Link from "next/link";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { CalendarEvent } from "@/lib/types";

export function UpcomingMeetings({ events }: { events: CalendarEvent[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Upcoming Meetings</CardTitle>
      </CardHeader>
      <CardContent>
        {events.length === 0 ? (
          <p className="text-sm text-muted-foreground">No upcoming meetings.</p>
        ) : (
          <ul className="space-y-2">
            {events.slice(0, 8).map((e) => (
              <li key={e.id} className="text-sm">
                <Link href={`/meetings/${e.id}`} className="font-medium hover:underline">
                  {e.title}
                </Link>
                <div className="text-xs text-muted-foreground">
                  {new Date(e.start_time).toLocaleString()} {e.event_type && `· ${e.event_type}`}
                </div>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
