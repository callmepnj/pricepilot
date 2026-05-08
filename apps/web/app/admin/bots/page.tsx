"use client";

import { useQuery } from "@tanstack/react-query";

import { Card } from "@/components/ui/card";
import { getBots } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminBotsPage() {
  const token = useAppStore((state) => state.adminToken);
  const botsQuery = useQuery({
    queryKey: ["admin-bots", token],
    queryFn: () => getBots(token ?? ""),
    enabled: Boolean(token)
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Bot dashboard</h1>
        <p className="mt-2 text-muted-foreground">Monitor deterministic, AI-assisted, and full-AI bot performance, latency, fallback count, and cost.</p>
      </div>
      <div className="grid gap-4">
        {botsQuery.data?.bots.map((bot) => (
          <Card key={bot.id} className="grid gap-4 p-5 md:grid-cols-5">
            <div>
              <div className="font-medium">{bot.name}</div>
              <div className="text-sm text-muted-foreground">{bot.bot_type}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Marketplace</div>
              <div>{bot.marketplace ?? "Core"}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Success / error</div>
              <div>{bot.success_rate}% / {bot.error_rate}%</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Latency / tokens</div>
              <div>{bot.avg_latency_ms} ms / {bot.llm_token_usage}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Fallbacks / cost</div>
              <div>{bot.fallback_count} / ${bot.estimated_cost.toFixed(4)}</div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
