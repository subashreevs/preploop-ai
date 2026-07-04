import Link from "next/link";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useProposeThankYou } from "@/hooks/useActions";
import { useGeneratePrepBrief } from "@/hooks/usePrepBriefs";
import type { CalendarEvent } from "@/lib/types";

export function MeetingDetail({ event }: { event: CalendarEvent }) {
  const router = useRouter();
  const generatePrep = useGeneratePrepBrief(event.id);
  const proposeThankYou = useProposeThankYou();

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold">{event.title}</h1>
        <p className="text-sm text-muted-foreground">
          {new Date(event.start_time).toLocaleString()} &ndash;{" "}
          {new Date(event.end_time).toLocaleTimeString()}
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Details</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm">
          {event.description && <p>{event.description}</p>}
          <p>
            <span className="font-medium">Type: </span>
            <span className="capitalize">{event.event_type?.replace(/_/g, " ") ?? "Not classified yet"}</span>
          </p>
          <p>
            <span className="font-medium">Prep status: </span>
            <span className="capitalize">{event.prep_status.replace(/_/g, " ")}</span>
          </p>
          {event.meeting_link && (
            <p>
              <a href={event.meeting_link} className="text-primary hover:underline">
                Join meeting link
              </a>
            </p>
          )}
          {event.location && <p>{event.location}</p>}
          <div>
            <p className="font-medium">Attendees</p>
            <ul className="list-inside list-disc text-muted-foreground">
              {event.attendees.map((a) => (
                <li key={a.email}>{a.name ?? a.email}</li>
              ))}
            </ul>
          </div>
        </CardContent>
      </Card>

      <div className="flex flex-wrap items-center gap-2">
        <Button
          variant="secondary"
          disabled={generatePrep.isPending}
          onClick={() =>
            generatePrep.mutate(undefined, {
              onSuccess: (brief) => router.push(`/prep-briefs/${brief.id}`),
            })
          }
        >
          {generatePrep.isPending ? "Generating..." : "Generate Prep Brief"}
        </Button>
        <Button
          variant="secondary"
          disabled={proposeThankYou.isPending || proposeThankYou.isSuccess}
          onClick={() => proposeThankYou.mutate(event.id)}
        >
          {proposeThankYou.isPending
            ? "Drafting..."
            : proposeThankYou.isSuccess
              ? "Draft created"
              : "Draft Thank-You"}
        </Button>
        <Button variant="secondary" disabled title="Not wired up yet - needs a tracked follow-up first">
          Schedule Follow-Up
        </Button>
        {event.related_thread_id && (
          <Link href={`/inbox/${event.related_thread_id}`}>
            <Button variant="ghost">View Related Thread</Button>
          </Link>
        )}
      </div>

      {generatePrep.isError && (
        <p className="text-sm text-red-600">
          Prep brief generation failed - check that OPENAI_API_KEY is configured.
        </p>
      )}
      {proposeThankYou.isError && (
        <p className="text-sm text-red-600">
          Thank-you draft failed - check that OPENAI_API_KEY is configured.
        </p>
      )}
      {proposeThankYou.isSuccess && (
        <p className="text-sm text-muted-foreground">
          Draft created and waiting for your approval in the{" "}
          <Link href="/approvals" className="text-primary hover:underline">
            Approval Queue
          </Link>
          .
        </p>
      )}
    </div>
  );
}
