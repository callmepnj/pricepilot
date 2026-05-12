"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

const items = [
  { href: "/admin", label: "Overview" },
  { href: "/admin/bots", label: "Bots" },
  { href: "/admin/bot-runs", label: "Bot Runs" },
  { href: "/admin/bot-settings", label: "Bot Settings" },
  { href: "/admin/agent-state", label: "Agent State" },
  { href: "/admin/search-quality", label: "Search Quality" },
  { href: "/admin/affiliate-readiness", label: "Affiliate Readiness" },
  { href: "/admin/affiliate-programs", label: "Affiliate Programs" },
  { href: "/admin/affiliate-links", label: "Affiliate Links" },
  { href: "/admin/outbound-clicks", label: "Outbound Clicks" },
  { href: "/admin/integration-modes", label: "Integration Modes" }
];

export function AdminNav() {
  const pathname = usePathname();
  return (
    <div className="mb-6 flex flex-wrap gap-2">
      {items.map((item) => (
        <Link
          key={item.href}
          href={item.href}
          className={cn(
            "rounded-full border border-border/70 px-4 py-2 text-sm transition",
            pathname === item.href ? "bg-primary text-primary-foreground" : "bg-background text-muted-foreground hover:bg-muted hover:text-foreground"
          )}
        >
          {item.label}
        </Link>
      ))}
    </div>
  );
}
