"use client";

import { useMemo } from "react";

import { Card } from "@/components/ui/card";
import { useAppStore } from "@/store/app-store";

export default function HistoryPage() {
  const compareIds = useAppStore((state) => state.compareIds);
  const savedProductIds = useAppStore((state) => state.savedProductIds);
  const recentlyViewed = useAppStore((state) => state.recentlyViewed);
  const searchHistory = useAppStore((state) => state.searchHistory);
  const clearMemory = useAppStore((state) => state.clearMemory);

  const grouped = useMemo(
    () => [
      { title: "Past searches", items: searchHistory.map((item) => `${item.query} - ${item.resultCount} results`) },
      { title: "Compared products", items: compareIds },
      { title: "Saved products", items: savedProductIds },
      { title: "Recently viewed", items: recentlyViewed }
    ],
    [searchHistory, compareIds, savedProductIds, recentlyViewed]
  );

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <h1 className="font-display text-4xl font-semibold">User memory and history</h1>
          <p className="mt-2 text-muted-foreground">Only non-sensitive shopping preferences and activity are stored in local MVP memory.</p>
        </div>
        <button className="text-sm text-muted-foreground underline" onClick={clearMemory}>
          Clear memory
        </button>
      </div>
      <div className="grid gap-6 md:grid-cols-2">
        {grouped.map((group) => (
          <Card key={group.title} className="space-y-4 p-6">
            <div className="font-display text-2xl font-semibold">{group.title}</div>
            {group.items.length > 0 ? (
              <div className="space-y-3">
                {group.items.map((item) => (
                  <div key={item} className="rounded-3xl bg-muted/50 p-4 text-sm">
                    {item}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-sm text-muted-foreground">Nothing recorded yet.</div>
            )}
          </Card>
        ))}
      </div>
    </div>
  );
}
