"use client";

import { useState } from "react";

import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useRatePrepBrief } from "@/hooks/usePrepBriefs";
import type { PrepBrief } from "@/lib/types";

import { SourceList } from "./SourceList";

function renderSection(label: string, value: unknown) {
  if (value === undefined || value === null) return null;
  return (
    <div>
      <p className="mb-1 text-sm font-medium">{label}</p>
      {Array.isArray(value) ? (
        <ul className="list-inside list-disc space-y-1 text-sm text-muted-foreground">
          {value.map((item, i) => (
            <li key={i}>{typeof item === "string" ? item : JSON.stringify(item)}</li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-muted-foreground">{String(value)}</p>
      )}
    </div>
  );
}

export function PrepBriefView({ brief }: { brief: PrepBrief }) {
  const [rating, setRating] = useState<number | null>(brief.helpfulness_rating);
  const rate = useRatePrepBrief(brief.id);

  const content = brief.content as Record<string, unknown>;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold">{brief.title}</h1>
        <p className="text-sm capitalize text-muted-foreground">{brief.brief_type.replace(/_/g, " ")}</p>
      </div>

      <Card>
        <CardContent className="space-y-4 pt-4">
          {renderSection("Summary", content.summary)}
          {renderSection("Meeting Context", content.meeting_context)}
          {renderSection("Talking Points", content.talking_points)}
          {renderSection("Questions to Ask", content.questions_to_ask)}
          {renderSection("Likely Questions", content.likely_questions)}
          {renderSection("Suggested Answers", content.suggested_answers)}
          {renderSection("Risks to Prepare", content.risks_to_prepare)}
          {renderSection("Checklist", content.checklist)}
          {renderSection("Follow-Up Plan", content.followup_plan)}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Sources</CardTitle>
        </CardHeader>
        <CardContent>
          <SourceList sources={brief.sources} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Was this helpful?</CardTitle>
        </CardHeader>
        <CardContent className="flex gap-2">
          {[1, 2, 3, 4, 5].map((n) => (
            <Button
              key={n}
              variant={rating === n ? "primary" : "secondary"}
              onClick={() => {
                setRating(n);
                rate.mutate(n);
              }}
            >
              {n}
            </Button>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
