import React from "react";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { SearchShell } from "@/components/search/search-shell";

vi.mock("next/link", () => ({
  default: ({ children }: { children: React.ReactNode }) => <>{children}</>
}));

vi.mock("@/lib/api", () => ({
  searchProducts: vi.fn(async () => ({
    query_id: "trace-1",
    normalized_query: { raw_query: "iphone", intent: "product_search", location_required: false, marketplace_preference: [] },
    products: [],
    facets: { marketplaces: [], brands: [], categories: [] },
    agent_trace_id: "trace-1",
    partial_failures: [],
    disclosures: ["Prices may change."]
  }))
}));

describe("SearchShell", () => {
  it("renders the search input and disclosure text", async () => {
    const queryClient = new QueryClient();
    render(
      <QueryClientProvider client={queryClient}>
        <SearchShell />
      </QueryClientProvider>
    );
    expect(screen.getByPlaceholderText(/Search any product/i)).toBeInTheDocument();
    expect(await screen.findByText(/Some links may be affiliate links/i)).toBeInTheDocument();
  });
});
