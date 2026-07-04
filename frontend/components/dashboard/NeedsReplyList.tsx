import Link from "next/link";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { EmailThread } from "@/lib/types";

export function NeedsReplyList({ threads }: { threads: EmailThread[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Needs Reply</CardTitle>
      </CardHeader>
      <CardContent>
        {threads.length === 0 ? (
          <p className="text-sm text-muted-foreground">Inbox zero on urgent replies.</p>
        ) : (
          <ul className="space-y-2">
            {threads.slice(0, 8).map((t) => (
              <li key={t.id} className="text-sm">
                <Link href={`/inbox/${t.id}`} className="font-medium hover:underline">
                  {t.subject}
                </Link>
                {t.suggested_action && (
                  <div className="text-xs text-muted-foreground">{t.suggested_action}</div>
                )}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
