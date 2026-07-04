export function ConfidenceBadge({ confidence }: { confidence: number | null }) {
  if (confidence === null) return null;
  return (
    <span className="text-xs text-muted-foreground">{Math.round(confidence * 100)}% confidence</span>
  );
}
