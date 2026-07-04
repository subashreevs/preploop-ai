"use client";

import { ApprovalCard } from "@/components/shared/ApprovalCard";
import {
  useApproveAction,
  useEditAction,
  useExecuteAction,
  useRejectAction,
} from "@/hooks/useActions";
import type { ProposedAction } from "@/lib/types";

export function ApprovalQueue({ actions }: { actions: ProposedAction[] }) {
  const approve = useApproveAction();
  const reject = useRejectAction();
  const edit = useEditAction();
  const execute = useExecuteAction();

  if (actions.length === 0) {
    return <p className="text-sm text-muted-foreground">No actions waiting for review.</p>;
  }

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      {actions.map((action) => (
        <ApprovalCard
          key={action.id}
          action={action}
          onApprove={(id) => approve.mutate(id)}
          onReject={(id) => reject.mutate(id)}
          onEdit={(id, payload) => edit.mutate({ actionId: id, payload })}
          onExecute={(id) => execute.mutate(id)}
          isMutating={approve.isPending || reject.isPending || edit.isPending || execute.isPending}
        />
      ))}
    </div>
  );
}
