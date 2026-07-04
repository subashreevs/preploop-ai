import type { EmailCategory } from "@/lib/types";

// Deliberately only 5 distinct colors across 8 categories: the three
// "nothing to do here" categories share one muted gray so attention is drawn
// to what actually needs action rather than every category competing equally.
const CATEGORY_COLORS: Record<EmailCategory, string> = {
  needs_reply: "bg-blue-100 text-blue-800 dark:bg-blue-900/40 dark:text-blue-300",
  urgent: "bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-300",
  waiting_on_someone: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300",
  meeting_related: "bg-purple-100 text-purple-800 dark:bg-purple-900/40 dark:text-purple-300",
  job_recruiter: "bg-teal-100 text-teal-800 dark:bg-teal-900/40 dark:text-teal-300",
  invoice_admin: "bg-slate-100 text-slate-700 dark:bg-slate-800/60 dark:text-slate-300",
  fyi_only: "bg-slate-100 text-slate-700 dark:bg-slate-800/60 dark:text-slate-300",
  low_priority: "bg-slate-100 text-slate-700 dark:bg-slate-800/60 dark:text-slate-300",
};

export function categoryColorClasses(category: EmailCategory | null): string {
  if (!category) return "bg-muted text-muted-foreground";
  return CATEGORY_COLORS[category];
}

export const CATEGORY_LABELS: Record<EmailCategory, string> = {
  needs_reply: "Needs Reply",
  urgent: "Urgent",
  waiting_on_someone: "Waiting on Someone",
  meeting_related: "Meeting Related",
  job_recruiter: "Job/Recruiter",
  invoice_admin: "Invoice/Admin",
  fyi_only: "FYI Only",
  low_priority: "Low Priority",
};
