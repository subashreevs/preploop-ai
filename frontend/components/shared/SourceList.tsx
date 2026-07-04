export function SourceList({ sources }: { sources: unknown[] }) {
  if (!sources.length) {
    return <p className="text-sm text-muted-foreground">No sources cited yet.</p>;
  }
  return (
    <ul className="list-inside list-disc space-y-1 text-sm">
      {sources.map((source, i) => (
        <li key={i} className="text-muted-foreground">
          {typeof source === "string" ? source : JSON.stringify(source)}
        </li>
      ))}
    </ul>
  );
}
