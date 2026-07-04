export function StatusPill({ status }: { status: string }) {
  return (
    <span className="rounded-full border border-border px-2.5 py-0.5 text-xs font-medium capitalize text-muted-foreground">
      {status.replace(/_/g, " ")}
    </span>
  );
}
