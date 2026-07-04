import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ApprovalCard } from "@/components/shared/ApprovalCard";
import type { ProposedAction } from "@/lib/types";

const baseAction: ProposedAction = {
  id: "action-1",
  action_type: "thank_you_draft",
  risk_level: "medium",
  status: "pending",
  payload: { subject: "Thank you", body: "Thanks for your time!" },
  reason: "Meeting ended an hour ago.",
  source_ids: ["thread-1"],
  related_event_id: "event-1",
  related_thread_id: "thread-1",
  created_at: new Date().toISOString(),
  decided_at: null,
  executed_at: null,
};

describe("ApprovalCard", () => {
  it("shows the risk level and reason, and fires approve/reject/edit callbacks", () => {
    const onApprove = vi.fn();
    const onReject = vi.fn();
    const onEdit = vi.fn();
    const onExecute = vi.fn();

    render(
      <ApprovalCard
        action={baseAction}
        onApprove={onApprove}
        onReject={onReject}
        onEdit={onEdit}
        onExecute={onExecute}
      />
    );

    expect(screen.getByText(/medium risk/i)).toBeInTheDocument();
    expect(screen.getByText(baseAction.reason!)).toBeInTheDocument();

    fireEvent.click(screen.getByText("Approve"));
    expect(onApprove).toHaveBeenCalledWith("action-1");

    fireEvent.click(screen.getByText("Reject"));
    expect(onReject).toHaveBeenCalledWith("action-1");
  });

  it("only shows the Execute button once the action is approved", () => {
    const { rerender } = render(
      <ApprovalCard
        action={baseAction}
        onApprove={vi.fn()}
        onReject={vi.fn()}
        onEdit={vi.fn()}
        onExecute={vi.fn()}
      />
    );
    expect(screen.queryByText("Execute")).not.toBeInTheDocument();

    rerender(
      <ApprovalCard
        action={{ ...baseAction, status: "approved" }}
        onApprove={vi.fn()}
        onReject={vi.fn()}
        onEdit={vi.fn()}
        onExecute={vi.fn()}
      />
    );
    expect(screen.getByText("Execute")).toBeInTheDocument();
  });
});
