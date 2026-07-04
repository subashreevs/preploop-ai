import type { AgentActionLog } from "@/lib/types";
import { cn } from "@/lib/utils";

export function AgentLogTimeline({ logs }: { logs: AgentActionLog[] }) {
  if (!logs.length) {
    return <p className="text-sm text-muted-foreground">No agent activity yet.</p>;
  }
  return (
    <ol className="space-y-3">
      {logs.map((log) => (
        <li key={log.id} className="border-l-2 border-border pl-3">
          <div className="flex items-center gap-2 text-sm">
            <span className="font-medium">{log.agent}</span>
            {log.tool && <span className="text-muted-foreground">→ {log.tool}</span>}
            <span
              className={cn(
                "ml-auto rounded-full px-2 py-0.5 text-xs capitalize",
                log.status === "success" && "bg-green-100 text-green-800 dark:bg-green-900/40 dark:text-green-300",
                log.status === "failed" && "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300",
                log.status === "skipped" && "bg-muted text-muted-foreground"
              )}
            >
              {log.status}
            </span>
          </div>
          {log.output_summary && (
            <p className="mt-1 text-sm text-muted-foreground">{log.output_summary}</p>
          )}
          <p className="mt-1 text-xs text-muted-foreground">
            {log.workflow} · {log.latency_ms ?? "?"}ms · {new Date(log.created_at).toLocaleString()}
          </p>
        </li>
      ))}
    </ol>
  );
}
