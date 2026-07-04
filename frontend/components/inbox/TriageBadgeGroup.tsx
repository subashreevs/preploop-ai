import { CATEGORY_LABELS, categoryColorClasses } from "@/lib/categoryColors";
import type { EmailCategory, EmailPriority } from "@/lib/types";
import { cn } from "@/lib/utils";

const PRIORITY_STYLES: Record<EmailPriority, string> = {
  high: "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300",
  medium: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300",
  low: "bg-muted text-muted-foreground",
};

export function TriageBadgeGroup({
  category,
  priority,
}: {
  category: EmailCategory | null;
  priority: EmailPriority | null;
}) {
  return (
    <div className="flex flex-wrap gap-1.5">
      {category && (
        <span
          className={cn(
            "rounded-full px-2.5 py-0.5 text-xs font-medium",
            categoryColorClasses(category)
          )}
        >
          {CATEGORY_LABELS[category]}
        </span>
      )}
      {priority && (
        <span
          className={cn(
            "rounded-full px-2.5 py-0.5 text-xs font-medium capitalize",
            PRIORITY_STYLES[priority]
          )}
        >
          {priority}
        </span>
      )}
    </div>
  );
}
