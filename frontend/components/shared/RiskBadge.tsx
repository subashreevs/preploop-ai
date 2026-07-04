import type { RiskLevel } from "@/lib/types";
import { cn } from "@/lib/utils";

const STYLES: Record<RiskLevel, string> = {
  low: "bg-green-100 text-green-800 dark:bg-green-900/40 dark:text-green-300",
  medium: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300",
  high: "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300",
};

export function RiskBadge({ level }: { level: RiskLevel }) {
  return (
    <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium capitalize", STYLES[level])}>
      {level} risk
    </span>
  );
}
