"use client";

import { useQuery } from "@tanstack/react-query";

import { Card } from "@/components/ui/card";
import { getOutboundClicks } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminOutboundClicksPage() {
  const token = useAppStore((state) => state.adminToken);
  const query = useQuery({
    queryKey: ["outbound-clicks", token],
    queryFn: () => getOutboundClicks(token ?? ""),
    enabled: Boolean(token)
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Outbound clicks</h1>
        <p className="mt-2 text-muted-foreground">Click tracking stores hashed IP and user-agent values only and never stores raw IPs.</p>
      </div>
      <div className="grid gap-4">
        {query.data?.clicks.map((click) => (
          <Card key={click.id} className="grid gap-4 p-5 md:grid-cols-5">
            <div className="font-medium">{click.marketplace}</div>
            <div className="text-sm text-muted-foreground">{click.source_page}</div>
            <div className="text-sm">{click.tracking_id ?? "No tracking ID"}</div>
            <div className="text-sm">{click.conversion_status}</div>
            <div className="text-xs text-muted-foreground">{click.clicked_at}</div>
          </Card>
        ))}
      </div>
    </div>
  );
}
