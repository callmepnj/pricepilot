"use client";

import type { ProductSummary } from "@deallens/shared";
import { useQuery } from "@tanstack/react-query";
import { AnimatePresence, motion } from "framer-motion";
import { Filter, ImageUp, LoaderCircle, Mic, QrCode, Search, SlidersHorizontal } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ProductCard } from "@/components/cards/product-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { searchProducts } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

const sortOptions = [
  { label: "Best deal", value: "best_deal" },
  { label: "Lowest price", value: "lowest_price" },
  { label: "Highest rating", value: "highest_rating" },
  { label: "Fastest delivery", value: "fastest_delivery" },
  { label: "Highest discount", value: "highest_discount" },
  { label: "Best seller trust", value: "best_seller_trust" },
  { label: "Best value", value: "best_value" }
];

function buildPayload(query: string, pincode: string, sort: string, filters: Record<string, unknown>) {
  return {
    query,
    pincode: pincode || undefined,
    sort,
    filters
  };
}

export function SearchShell() {
  const [query, setQuery] = useState("iPhone 15 128GB black");
  const [submittedQuery, setSubmittedQuery] = useState("iPhone 15 128GB black");
  const [pincode, setPincode] = useState("");
  const [sort, setSort] = useState("best_deal");
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState({
    price_max: "",
    rating_min: "",
    availability: ""
  });
  const addSearchSnapshot = useAppStore((state) => state.addSearchSnapshot);

  const payload = useMemo(
    () =>
      buildPayload(submittedQuery, pincode, sort, {
        price_max: filters.price_max ? Number(filters.price_max) : undefined,
        rating_min: filters.rating_min ? Number(filters.rating_min) : undefined,
        availability: filters.availability || undefined
      }),
    [submittedQuery, pincode, sort, filters]
  );

  const queryResult = useQuery({
    queryKey: ["search", payload],
    queryFn: () => searchProducts(payload),
    staleTime: 0
  });

  const products = queryResult.data?.products ?? [];

  const onSearch = () => {
    setSubmittedQuery(query);
  };

  useEffect(() => {
    if (!queryResult.data) {
      return;
    }
    addSearchSnapshot({
      query: queryResult.data.normalized_query.raw_query,
      traceId: queryResult.data.agent_trace_id,
      resultCount: queryResult.data.products.length,
      createdAt: new Date().toISOString()
    });
  }, [queryResult.data, addSearchSnapshot]);

  const FiltersPanel = (
    <Card className="space-y-4 p-5">
      <div className="flex items-center justify-between">
        <div className="font-display text-lg font-semibold">Filters</div>
        <Button variant="ghost" size="sm" onClick={() => setShowFilters(false)}>
          Close
        </Button>
      </div>
      <div className="space-y-3">
        <label className="space-y-2 text-sm">
          <div className="text-muted-foreground">Max price</div>
          <Input value={filters.price_max} onChange={(event) => setFilters((state) => ({ ...state, price_max: event.target.value }))} placeholder="70000" />
        </label>
        <label className="space-y-2 text-sm">
          <div className="text-muted-foreground">Minimum rating</div>
          <Input value={filters.rating_min} onChange={(event) => setFilters((state) => ({ ...state, rating_min: event.target.value }))} placeholder="4.2" />
        </label>
        <label className="space-y-2 text-sm">
          <div className="text-muted-foreground">Availability</div>
          <Input value={filters.availability} onChange={(event) => setFilters((state) => ({ ...state, availability: event.target.value }))} placeholder="in_stock" />
        </label>
      </div>
    </Card>
  );

  return (
    <div className="space-y-8">
      <section className="sticky top-[73px] z-30 rounded-[2rem] border border-border/70 bg-background/90 p-4 backdrop-blur-xl">
        <div className="flex flex-col gap-4 lg:flex-row">
          <div className="flex-1 rounded-[2rem] border border-border/60 bg-muted/40 p-2">
            <div className="flex flex-col gap-3 lg:flex-row">
              <div className="flex flex-1 items-center gap-3 rounded-[1.6rem] bg-background px-4 py-3">
                <Search className="h-5 w-5 text-muted-foreground" />
                <input
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  className="w-full bg-transparent text-sm outline-none"
                  placeholder="Search any product, use case, brand, or natural language"
                />
              </div>
              <div className="flex items-center gap-2">
                <Input value={pincode} onChange={(event) => setPincode(event.target.value)} placeholder="Pincode" className="w-full lg:w-32" />
                <Button onClick={onSearch}>
                  {queryResult.isFetching ? <LoaderCircle className="mr-2 h-4 w-4 animate-spin" /> : <Search className="mr-2 h-4 w-4" />}
                  Search
                </Button>
              </div>
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              <Link href="/image-search">
                <Button variant="outline" size="sm">
                  <ImageUp className="mr-2 h-4 w-4" />
                  Image Search
                </Button>
              </Link>
              <Button variant="outline" size="sm" disabled>
                <Mic className="mr-2 h-4 w-4" />
                Voice Soon
              </Button>
              <Button variant="outline" size="sm" disabled>
                <QrCode className="mr-2 h-4 w-4" />
                Barcode Soon
              </Button>
              <Button variant="outline" size="sm" className="lg:hidden" onClick={() => setShowFilters(true)}>
                <Filter className="mr-2 h-4 w-4" />
                Filters
              </Button>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3 lg:w-[360px]">
            <Card className="p-4">
              <div className="text-sm text-muted-foreground">Results</div>
              <div className="mt-2 text-2xl font-semibold">{products.length}</div>
            </Card>
            <Card className="p-4">
              <div className="text-sm text-muted-foreground">Trace ID</div>
              <div className="mt-2 truncate text-sm font-semibold">{queryResult.data?.agent_trace_id ?? "Pending"}</div>
              {queryResult.data?.agent_trace_id ? (
                <Link href={`/agent-state?traceId=${queryResult.data.agent_trace_id}`} className="mt-2 inline-block text-xs text-cyan-600 hover:underline dark:text-cyan-400">
                  Open trace
                </Link>
              ) : null}
            </Card>
          </div>
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-[280px,1fr]">
        <div className="hidden lg:block">
          <div className="sticky top-[210px]">{FiltersPanel}</div>
        </div>
        <div className="space-y-5">
          <div className="flex flex-col gap-3 rounded-[2rem] border border-border/70 bg-card/70 p-4 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex flex-wrap gap-2">
              {queryResult.data?.facets.marketplaces.slice(0, 6).map((item) => (
                <Badge key={item} tone="accent">
                  {item}
                </Badge>
              ))}
            </div>
            <div className="flex items-center gap-3">
              <SlidersHorizontal className="h-4 w-4 text-muted-foreground" />
              <select value={sort} onChange={(event) => setSort(event.target.value)} className="rounded-2xl border border-input bg-background px-4 py-2 text-sm">
                {sortOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
          {queryResult.isLoading || queryResult.isFetching ? (
            <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
              {Array.from({ length: 6 }).map((_, index) => (
                <Card key={index} className="h-[420px] animate-pulse bg-muted/50" />
              ))}
            </div>
          ) : null}
          {queryResult.isError ? (
            <Card className="space-y-4 p-8 text-center">
              <div className="font-display text-xl font-semibold">Search needs a retry</div>
              <p className="text-muted-foreground">
                The API request did not complete cleanly. You can retry, adjust the query, or switch to image search.
              </p>
              <Button onClick={() => queryResult.refetch()}>Retry search</Button>
            </Card>
          ) : null}
          {!queryResult.isLoading && !queryResult.isError && products.length === 0 ? (
            <Card className="space-y-4 p-8 text-center">
              <div className="font-display text-xl font-semibold">No strong matches yet</div>
              <p className="text-muted-foreground">
                Try a clearer product name, add a budget, or upload an image so the system can widen the match graph.
              </p>
            </Card>
          ) : null}
          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            <AnimatePresence>
              {products.map((product: ProductSummary) => (
                <motion.div key={product.id} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}>
                  <ProductCard product={product} traceId={queryResult.data?.agent_trace_id} />
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
          <Card className="space-y-2 p-4 text-sm text-muted-foreground">
            <div>Some links may be affiliate links. Final price, stock, ratings, and delivery may change on the marketplace listing.</div>
            <div>Mock/demo data is shown where marketplace integrations are still in development mode.</div>
          </Card>
        </div>
      </section>

      <AnimatePresence>
        {showFilters ? (
          <motion.div className="fixed inset-0 z-50 bg-slate-950/40 p-4 lg:hidden" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <motion.div className="absolute bottom-0 left-0 right-0 rounded-t-[2rem] bg-background p-4" initial={{ y: 80 }} animate={{ y: 0 }} exit={{ y: 80 }}>
              {FiltersPanel}
            </motion.div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  );
}
