import Link from "next/link";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { ProposedAction } from "@/lib/types";

export function ThankYouDrafts({ actions }: { actions: ProposedAction[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Thank-You Drafts</CardTitle>
      </CardHeader>
      <CardContent>
        {actions.length === 0 ? (
          <p className="text-sm text-muted-foreground">No drafts waiting for approval.</p>
        ) : (
          <ul className="space-y-2">
            {actions.map((a) => (
              <li key={a.id} className="text-sm">
                <Link href="/approvals" className="font-medium hover:underline">
                  {typeof a.payload.subject === "string" ? a.payload.subject : "Thank-you draft"}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
