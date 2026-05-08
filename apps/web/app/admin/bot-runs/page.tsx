"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";

import { Card } from "@/components/ui/card";
import { getBotRuns } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminBotRunsPage() {
  const token = useAppStore((state) => state.adminToken);
  const runsQuery = useQuery({
    queryKey: ["admin-bot-runs", token],
    queryFn: () => getBotRuns(token ?? ""),
    enabled: Boolean(token)
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Bot execution traces</h1>
        <p className="mt-2 text-muted-foreground">Inspect per-bot execution runs with latency, status, token usage, and trace linkage.</p>
      </div>
      <div className="grid gap-4">
        {runsQuery.data?.bot_runs.map((run) => (
          <Card key={run.id} className="grid gap-3 p-5 md:grid-cols-[1.2fr,0.8fr,0.8fr,0.6fr]">
            <div>
              <div className="font-medium">{run.bot_name}</div>
              <div className="text-sm text-muted-foreground">{run.step_name}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Trace</div>
              <Link href={`/admin/agent-state?traceId=${run.trace_id}`} className="text-cyan-600 hover:underline dark:text-cyan-400">
                {run.trace_id.slice(0, 8)}...
              </Link>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Latency / tokens</div>
              <div>{run.latency_ms} ms / {run.tokens_used ?? 0}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Status</div>
              <div>{run.status}</div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
