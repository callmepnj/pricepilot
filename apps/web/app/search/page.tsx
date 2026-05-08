import type { Metadata } from "next";

import { SearchShell } from "@/components/search/search-shell";

export const metadata: Metadata = {
  title: "Search | DealLens AI"
};

export default function SearchPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Search anything, rank every offer</h1>
        <p className="mt-2 text-muted-foreground">
          Text search is fully wired to the FastAPI marketplace planner, normalization pipeline, scoring engine, and agent trace recorder.
        </p>
      </div>
      <SearchShell />
    </div>
  );
}
