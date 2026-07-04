import { QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { PrepBriefView } from "@/components/shared/PrepBriefView";
import { queryClient } from "@/lib/queryClient";
import type { PrepBrief } from "@/lib/types";

const interviewBrief: PrepBrief = {
  id: "brief-1",
  event_id: "event-1",
  brief_type: "interview",
  title: "Technical Interview - LoVasco Consulting",
  content: {
    summary: "A technical interview covering system design and coding.",
    talking_points: ["System design experience", "HPC scheduling project"],
    questions_to_ask: ["What does the team's release process look like?"],
  },
  sources: ["knowledge_document:resume_summary"],
  helpfulness_rating: null,
};

const generalBrief: PrepBrief = {
  ...interviewBrief,
  id: "brief-2",
  brief_type: "general_meeting",
  title: "Weekly Team Sync",
  content: { meeting_context: "Standing sprint review.", followup_plan: "Send notes after." },
};

function renderWithProviders(brief: PrepBrief) {
  return render(
    <QueryClientProvider client={queryClient}>
      <PrepBriefView brief={brief} />
    </QueryClientProvider>
  );
}

describe("PrepBriefView", () => {
  it("renders interview brief sections and sources", () => {
    renderWithProviders(interviewBrief);
    expect(screen.getByText(interviewBrief.title)).toBeInTheDocument();
    expect(screen.getByText("System design experience")).toBeInTheDocument();
    expect(screen.getByText("knowledge_document:resume_summary")).toBeInTheDocument();
  });

  it("renders general meeting brief sections", () => {
    renderWithProviders(generalBrief);
    expect(screen.getByText("Standing sprint review.")).toBeInTheDocument();
    expect(screen.getByText("Send notes after.")).toBeInTheDocument();
  });
});
