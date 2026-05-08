"use client";

import Link from "next/link";
import { Menu, Search, Sparkles } from "lucide-react";
import { useState } from "react";

import { ThemeToggle } from "@/components/layout/theme-toggle";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const nav = [
  { href: "/search", label: "Search" },
  { href: "/image-search", label: "Image Search" },
  { href: "/compare", label: "Compare" },
  { href: "/saved", label: "Saved" },
  { href: "/alerts", label: "Alerts" },
  { href: "/admin", label: "Admin" }
];

export function Header() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-40 border-b border-border/60 bg-background/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 lg:px-8">
        <Link href="/" className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-amber-400 to-cyan-500 text-slate-950 shadow-spotlight">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <div className="font-display text-lg font-bold">DealLens AI</div>
            <div className="text-xs text-muted-foreground">The AI Shopping Search Engine for Everything</div>
          </div>
        </Link>
        <nav className="hidden items-center gap-2 lg:flex">
          {nav.map((item) => (
            <Link key={item.href} href={item.href} className="rounded-full px-4 py-2 text-sm text-muted-foreground transition hover:bg-muted hover:text-foreground">
              {item.label}
            </Link>
          ))}
          <Link href="/search">
            <Button size="sm">
              <Search className="mr-2 h-4 w-4" />
              Search Deals
            </Button>
          </Link>
          <ThemeToggle />
        </nav>
        <div className="flex items-center gap-2 lg:hidden">
          <ThemeToggle />
          <Button variant="ghost" size="sm" onClick={() => setOpen((value) => !value)}>
            <Menu className="h-4 w-4" />
          </Button>
        </div>
      </div>
      <div className={cn("border-t border-border/50 px-4 py-3 lg:hidden", open ? "block" : "hidden")}>
        <div className="flex flex-col gap-2">
          {nav.map((item) => (
            <Link key={item.href} href={item.href} className="rounded-2xl px-4 py-3 text-sm text-muted-foreground hover:bg-muted" onClick={() => setOpen(false)}>
              {item.label}
            </Link>
          ))}
        </div>
      </div>
    </header>
  );
}
