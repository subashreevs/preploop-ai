"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/inbox", label: "Inbox" },
  { href: "/meetings", label: "Meetings" },
  { href: "/approvals", label: "Approvals" },
  { href: "/followups", label: "Follow-Ups" },
  { href: "/preferences", label: "Preferences" },
  { href: "/logs", label: "Logs" },
  { href: "/metrics", label: "Metrics" },
];

export function NavBar() {
  const pathname = usePathname();
  return (
    <header className="border-b border-border">
      <nav className="mx-auto flex max-w-6xl items-center gap-1 overflow-x-auto px-4 py-3">
        <Link href="/" className="mr-4 font-semibold whitespace-nowrap">
          PrepLoop AI
        </Link>
        {LINKS.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className={cn(
              "rounded-md px-3 py-1.5 text-sm whitespace-nowrap hover:bg-muted",
              pathname?.startsWith(link.href) && "bg-muted font-medium"
            )}
          >
            {link.label}
          </Link>
        ))}
      </nav>
    </header>
  );
}
