import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useTriageThread } from "@/hooks/useEmails";
import type { EmailThreadDetail } from "@/lib/types";

import { TriageBadgeGroup } from "./TriageBadgeGroup";

export function ThreadDetail({ thread }: { thread: EmailThreadDetail }) {
  const triage = useTriageThread(thread.id);

  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold">{thread.subject}</h1>
          <p className="text-sm text-muted-foreground">{thread.participants.join(", ")}</p>
        </div>
        <Button disabled={triage.isPending} onClick={() => triage.mutate()}>
          {triage.isPending
            ? "Triaging..."
            : thread.category
              ? "Re-triage"
              : "Triage with AI"}
        </Button>
      </div>

      {triage.isError && (
        <p className="text-sm text-red-600">
          Triage failed - check that OPENAI_API_KEY is configured and the backend is running.
        </p>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Triage</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          {!thread.category ? (
            <p className="text-sm text-muted-foreground">
              Not triaged yet - click "Triage with AI" above.
            </p>
          ) : (
            <>
              <TriageBadgeGroup category={thread.category} priority={thread.priority} />
              {thread.suggested_action && (
                <p className="text-sm">
                  <span className="font-medium">Suggested action: </span>
                  {thread.suggested_action}
                </p>
              )}
              {thread.deadline && (
                <p className="text-sm text-muted-foreground">Deadline: {thread.deadline}</p>
              )}
              {thread.needs_human_review && (
                <p className="text-xs font-medium text-amber-700 dark:text-amber-400">
                  Flagged for human review
                </p>
              )}
            </>
          )}
        </CardContent>
      </Card>

      <div className="space-y-3">
        {thread.raw_messages.map((m, i) => (
          <Card key={i}>
            <CardContent className="space-y-1">
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>{m.from}</span>
                <span>{new Date(m.date).toLocaleString()}</span>
              </div>
              <p className="whitespace-pre-wrap text-sm">{m.body}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
