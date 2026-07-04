"use client";

import { useState } from "react";

import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import type { ProposedAction } from "@/lib/types";

import { RiskBadge } from "./RiskBadge";
import { SourceList } from "./SourceList";
import { StatusPill } from "./StatusPill";

interface ApprovalCardProps {
  action: ProposedAction;
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
  onEdit: (id: string, payload: Record<string, unknown>) => void;
  onExecute: (id: string) => void;
  isMutating?: boolean;
}

export function ApprovalCard({
  action,
  onApprove,
  onReject,
  onEdit,
  onExecute,
  isMutating,
}: ApprovalCardProps) {
  const [editing, setEditing] = useState(false);
  const [draftText, setDraftText] = useState(
    typeof action.payload.body === "string" ? action.payload.body : JSON.stringify(action.payload)
  );

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between gap-2">
        <CardTitle className="capitalize">{action.action_type.replace(/_/g, " ")}</CardTitle>
        <div className="flex items-center gap-2">
          <RiskBadge level={action.risk_level} />
          <StatusPill status={action.status} />
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        {action.reason && <p className="text-sm text-muted-foreground">{action.reason}</p>}

        {editing ? (
          <textarea
            className="w-full rounded-md border border-border bg-background p-2 text-sm"
            rows={6}
            value={draftText}
            onChange={(e) => setDraftText(e.target.value)}
          />
        ) : (
          typeof action.payload.body === "string" && (
            <p className="whitespace-pre-wrap rounded-md bg-muted p-3 text-sm">
              {action.payload.body}
            </p>
          )
        )}

        <div>
          <p className="mb-1 text-xs font-medium text-muted-foreground">Sources</p>
          <SourceList sources={action.source_ids} />
        </div>

        <div className="flex flex-wrap gap-2 pt-2">
          {(action.status === "pending" || action.status === "edited") && (
            <>
              <Button
                disabled={isMutating}
                onClick={() => onApprove(action.id)}
              >
                Approve
              </Button>
              <Button
                variant="secondary"
                disabled={isMutating}
                onClick={() => {
                  if (editing) {
                    onEdit(action.id, { ...action.payload, body: draftText });
                    setEditing(false);
                  } else {
                    setEditing(true);
                  }
                }}
              >
                {editing ? "Save Edit" : "Edit"}
              </Button>
              <Button
                variant="destructive"
                disabled={isMutating}
                onClick={() => onReject(action.id)}
              >
                Reject
              </Button>
            </>
          )}
          {action.status === "approved" && (
            <Button disabled={isMutating} onClick={() => onExecute(action.id)}>
              Execute
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
