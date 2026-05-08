"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { getAdminOverview } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminPage() {
  const token = useAppStore((state) => state.adminToken);
  const overviewQuery = useQuery({
    queryKey: ["admin-overview", token],
    queryFn: () => getAdminOverview(token ?? ""),
    enabled: Boolean(token)
  });
  const overview = overviewQuery.data;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-4xl font-semibold">Admin dashboard</h1>
        <p className="mt-2 text-muted-foreground">Connector health, bot execution, outbound click telemetry, and affiliate readiness in one operational view.</p>
      </div>
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        {overview &&
          Object.entries(overview.totals).map(([key, value]) => (
            <Card key={key} className="p-5">
              <div className="text-sm capitalize text-muted-foreground">{key.replaceAll("_", " ")}</div>
              <div className="mt-2 text-3xl font-semibold">{value}</div>
            </Card>
          ))}
      </div>
      <div className="grid gap-6 xl:grid-cols-[1fr,1fr]">
        <Card className="space-y-4 p-6">
          <div className="font-display text-2xl font-semibold">Connector health</div>
          {overview?.connectors.map((connector) => (
            <div key={connector.marketplace} className="flex flex-wrap items-center justify-between gap-3 rounded-3xl border border-border/70 p-4 text-sm">
              <div>
                <div className="font-medium capitalize">{connector.marketplace}</div>
                <div className="text-muted-foreground">{connector.avg_latency_ms} ms average</div>
              </div>
              <div className="flex gap-2">
                <Badge tone="accent">{connector.mode}</Badge>
                <Badge tone="success">{connector.freshness}</Badge>
              </div>
            </div>
          ))}
        </Card>
        <Card className="space-y-4 p-6">
          <div className="font-display text-2xl font-semibold">Recent traces</div>
          {overview?.recent_traces.map((trace) => (
            <Link key={trace.id} href={`/admin/agent-state?traceId=${trace.id}`} className="block rounded-3xl border border-border/70 p-4">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <div className="font-medium">{trace.query}</div>
                  <div className="text-sm text-muted-foreground">{trace.final_result_count} results</div>
                </div>
                <div className="text-sm text-muted-foreground">{trace.total_latency_ms} ms</div>
              </div>
            </Link>
          ))}
        </Card>
      </div>
    </div>
  );
}
