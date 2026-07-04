"use client";

import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";

import { Card, CardContent } from "@/components/ui/Card";
import { CATEGORY_LABELS } from "@/lib/categoryColors";
import type { EmailCategory, EmailThread } from "@/lib/types";
import { cn } from "@/lib/utils";

import { TriageBadgeGroup } from "./TriageBadgeGroup";

const PRIMARY_CATEGORIES: EmailCategory[] = ["needs_reply", "urgent", "waiting_on_someone"];

const MORE_CATEGORIES: EmailCategory[] = [
  "meeting_related",
  "job_recruiter",
  "invoice_admin",
  "fyi_only",
  "low_priority",
];

function useOutsideClick(onOutside: () => void) {
  const ref = useRef<HTMLDivElement>(null);
  const onOutsideRef = useRef(onOutside);
  onOutsideRef.current = onOutside;

  useEffect(() => {
    function handler(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) onOutsideRef.current();
    }
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return ref;
}

export function ThreadList({ threads }: { threads: EmailThread[] }) {
  const [filter, setFilter] = useState<EmailCategory | "all">("all");
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useOutsideClick(() => setMenuOpen(false));

  const filtered = useMemo(
    () => (filter === "all" ? threads : threads.filter((t) => t.category === filter)),
    [threads, filter]
  );

  const chipClass = (active: boolean) =>
    cn(
      "rounded-full border px-3 py-1 text-xs font-medium transition-colors",
      active
        ? "border-primary bg-primary text-primary-foreground"
        : "border-border hover:bg-muted"
    );

  const activeIsSecondary = filter !== "all" && MORE_CATEGORIES.includes(filter);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <button onClick={() => setFilter("all")} className={chipClass(filter === "all")}>
          All
        </button>
        {PRIMARY_CATEGORIES.map((c) => (
          <button key={c} onClick={() => setFilter(c)} className={chipClass(filter === c)}>
            {CATEGORY_LABELS[c]}
          </button>
        ))}

        <div className="relative" ref={menuRef}>
          <button
            onClick={() => setMenuOpen((v) => !v)}
            className={chipClass(activeIsSecondary)}
          >
            {activeIsSecondary ? CATEGORY_LABELS[filter as EmailCategory] : "More filters"} ▾
          </button>
          {menuOpen && (
            <div className="absolute left-0 z-10 mt-1 w-48 rounded-lg border border-border bg-card p-1 shadow-md">
              {MORE_CATEGORIES.map((c) => (
                <button
                  key={c}
                  onClick={() => {
                    setFilter(c);
                    setMenuOpen(false);
                  }}
                  className={cn(
                    "block w-full rounded-md px-3 py-1.5 text-left text-xs",
                    filter === c ? "bg-primary text-primary-foreground" : "hover:bg-muted"
                  )}
                >
                  {CATEGORY_LABELS[c]}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="space-y-3">
        {filtered.length === 0 && (
          <p className="text-sm text-muted-foreground">No threads in this category.</p>
        )}
        {filtered.map((t) => (
          <Link key={t.id} href={`/inbox/${t.id}`}>
            <Card>
              <CardContent className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <p className="font-medium">{t.subject}</p>
                  {t.confidence !== null && (
                    <span className="whitespace-nowrap text-xs text-muted-foreground">
                      {Math.round(t.confidence * 100)}% confidence
                    </span>
                  )}
                </div>
                {t.snippet && (
                  <p className="line-clamp-1 text-sm text-muted-foreground">{t.snippet}</p>
                )}
                <TriageBadgeGroup category={t.category} priority={t.priority} />
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
}
