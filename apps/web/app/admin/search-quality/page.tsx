"use client";

import { useQuery } from "@tanstack/react-query";

import { AdminNav } from "@/components/admin/admin-nav";
import { Card } from "@/components/ui/card";
import { getSearchQuality } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <Card className="p-5">
      <div className="text-sm text-muted-foreground">{label}</div>
      <div className="mt-2 font-display text-2xl font-semibold">{value}</div>
    </Card>
  );
}

export default function SearchQualityPage() {
  const token = useAppStore((state) => state.adminToken);
  const qualityQuery = useQuery({
    queryKey: ["admin-search-quality", token],
    queryFn: () => getSearchQuality(token ?? ""),
    enabled: Boolean(token)
  });

  const data = qualityQuery.data;

  return (
    <main className="container py-10">
      <AdminNav />
      <div className="mb-8">
        <h1 className="font-display text-3xl font-bold">Search Quality</h1>
        <p className="mt-2 text-muted-foreground">
          Accuracy, image, URL, price, and rejection telemetry from the search-quality validator.
        </p>
      </div>

      {!token ? (
        <Card className="p-6 text-muted-foreground">Login from the admin dashboard to view search-quality diagnostics.</Card>
      ) : qualityQuery.isLoading ? (
        <Card className="p-6 text-muted-foreground">Loading search quality metrics...</Card>
      ) : qualityQuery.isError || !data ? (
        <Card className="p-6 text-muted-foreground">Unable to load search quality metrics.</Card>
      ) : (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <Metric label="Total searches" value={data.total_searches} />
            <Metric label="Average accuracy" value={`${Math.round(data.average_accuracy * 100)}%`} />
            <Metric label="Rejected results" value={data.rejected_result_count} />
            <Metric label="Low confidence" value={data.low_confidence_result_count} />
            <Metric label="Missing images" value={data.missing_image_count} />
            <Metric label="Missing prices" value={data.missing_price_count} />
            <Metric label="Invalid URLs" value={data.invalid_url_count} />
            <Metric label="Marketplace errors" value={data.marketplace_errors} />
          </div>

          <Card className="p-5">
            <h2 className="font-display text-xl font-semibold">Source Distribution</h2>
            <div className="mt-4 grid gap-3 md:grid-cols-3">
              {Object.entries(data.source_distribution).length === 0 ? (
                <div className="text-sm text-muted-foreground">No price snapshots yet. Run a search to populate this.</div>
              ) : (
                Object.entries(data.source_distribution).map(([source, count]) => (
                  <div key={source} className="rounded-2xl bg-muted/50 p-4">
                    <div className="text-sm text-muted-foreground">{source}</div>
                    <div className="font-semibold">{count}</div>
                  </div>
                ))
              )}
            </div>
          </Card>

          <Card className="p-5">
            <h2 className="font-display text-xl font-semibold">Recent Quality Events</h2>
            <div className="mt-4 space-y-3">
              {data.top_failing_queries.length === 0 ? (
                <div className="text-sm text-muted-foreground">No quality events recorded yet.</div>
              ) : (
                data.top_failing_queries.map((event, index) => (
                  <div key={`${event.trace_id}-${index}`} className="rounded-2xl border border-border/70 p-4 text-sm">
                    <div className="font-medium">{String(event.query ?? "Unknown query")}</div>
                    <div className="mt-1 text-muted-foreground">
                      accepted {String(event.accepted_count ?? 0)} / candidates {String(event.candidate_count ?? 0)} · rejected{" "}
                      {String(event.rejected_count ?? 0)} · avg accuracy {Math.round(Number(event.average_accuracy ?? 0) * 100)}%
                    </div>
                  </div>
                ))
              )}
            </div>
          </Card>
        </div>
      )}
    </main>
  );
}
