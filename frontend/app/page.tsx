import Link from "next/link";

import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";

const FEATURES = [
  {
    title: "Detect",
    body: "Scans Gmail and Calendar to spot interviews, recruiter calls, and meetings that need prep.",
  },
  {
    title: "Retrieve",
    body: "Pulls grounded context from your resume, project notes, job descriptions, and past emails.",
  },
  {
    title: "Generate",
    body: "Produces source-grounded prep briefs, thank-you drafts, and follow-up suggestions.",
  },
  {
    title: "Approve",
    body: "Nothing external ever goes out without your explicit approval in the review queue.",
  },
];

export default function LandingPage() {
  return (
    <div className="space-y-12">
      <section className="space-y-4 text-center">
        <h1 className="text-4xl font-bold tracking-tight">PrepLoop AI</h1>
        <p className="mx-auto max-w-2xl text-lg text-muted-foreground">
          An agentic meeting and interview assistant that connects Gmail, Google Calendar, and your
          personal knowledge base to detect important conversations, generate source-grounded prep
          briefs, draft thank-you emails, and track follow-ups &mdash; with a human approving every
          external action.
        </p>
        <div className="flex justify-center gap-3 pt-2">
          <Link href="/dashboard">
            <Button>Enter Demo</Button>
          </Link>
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="text-center text-xl font-semibold">This is not an email summarizer</h2>
        <p className="mx-auto max-w-2xl text-center text-sm text-muted-foreground">
          PrepLoop AI behaves like an agentic workflow engine: it detects situations, classifies
          them, retrieves related context, generates a work product, suggests the next action,
          asks for human approval before anything external happens, and logs every tool call along
          the way.
        </p>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((f) => (
            <Card key={f.title}>
              <CardHeader>
                <CardTitle>{f.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">{f.body}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section className="space-y-2 text-center">
        <h2 className="text-xl font-semibold">Safety by design</h2>
        <p className="mx-auto max-w-2xl text-sm text-muted-foreground">
          Low-risk actions (classification, summarization, brief generation) run automatically.
          Medium and high-risk actions &mdash; drafting, sending, or modifying anything &mdash; always
          wait in the approval queue for an explicit human decision.
        </p>
      </section>
    </div>
  );
}
