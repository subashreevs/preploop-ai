import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { CalendarEvent } from "@/lib/types";

export function TodayPanel({ events }: { events: CalendarEvent[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Today</CardTitle>
      </CardHeader>
      <CardContent>
        {events.length === 0 ? (
          <p className="text-sm text-muted-foreground">Nothing on the calendar today.</p>
        ) : (
          <ul className="space-y-2">
            {events.map((e) => (
              <li key={e.id} className="text-sm">
                <span className="font-medium">{e.title}</span>{" "}
                <span className="text-muted-foreground">
                  {new Date(e.start_time).toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
