"use client";

import { useState } from "react";

import { Button } from "@/components/ui/Button";
import { useSyncAll } from "@/hooks/useDashboard";
import { useMe } from "@/hooks/useMe";

export function SyncBar() {
  const { data: me } = useMe();
  const sync = useSyncAll();
  const [lastResult, setLastResult] = useState<string | null>(null);

  const isLive = me ? !me.demo_mode : false;

  return (
    <div className="flex flex-wrap items-center gap-3">
      <span
        className={`rounded-full px-2 py-0.5 text-xs font-medium ${
          isLive
            ? "bg-green-100 text-green-800 dark:bg-green-900/40 dark:text-green-300"
            : "bg-muted text-muted-foreground"
        }`}
      >
        {isLive ? "Live Google account" : "Demo mode"}
      </span>

      <Button
        variant="secondary"
        disabled={sync.isPending}
        onClick={() => {
          sync.mutate(undefined, {
            onSuccess: (result) => {
              setLastResult(
                result.mode === "live"
                  ? `Synced ${result.email_threads ?? 0} emails, ${result.calendar_events ?? 0} events`
                  : "Refreshed demo data"
              );
            },
            onError: () => setLastResult("Sync failed - check backend logs"),
          });
        }}
      >
        {sync.isPending ? "Syncing..." : "Sync Now"}
      </Button>

      {lastResult && <span className="text-xs text-muted-foreground">{lastResult}</span>}

      {!isLive && (
        <a
          href="http://localhost:8000/auth/google/login"
          className="text-xs text-primary hover:underline"
        >
          Connect Google account
        </a>
      )}
    </div>
  );
}
