"use client";

import type { AgentTrace } from "@deallens/shared";
import { useQuery } from "@tanstack/react-query";
import { Clock3, Database, GitCompareArrows, Router, SearchCheck } from "lucide-react";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { getAgentTrace } from "@/lib/api";

const icons = [SearchCheck, Router, Database, GitCompareArrows, Clock3];

export function AgentTraceViewer({ initialTraceId }: { initialTraceId?: string }) {
  const [traceId, setTraceId] = useState(initialTraceId ?? "");
  const [submittedTraceId, setSubmittedTraceId] = useState(initialTraceId ?? "");

  useEffect(() => {
    if (initialTraceId) {
      setTraceId(initialTraceId);
      setSubmittedTraceId(initialTraceId);
    }
  }, [initialTraceId]);

  const traceQuery = useQuery({
    queryKey: ["trace", submittedTraceId],
    queryFn: () => getAgentTrace(submittedTraceId),
    enabled: Boolean(submittedTraceId)
  });
  const trace: AgentTrace | undefined = traceQuery.data;

  return (
    <div className="space-y-6">
      <Card className="space-y-4 p-5">
        <div className="font-display text-xl font-semibold">Trace Lookup</div>
        <div className="flex flex-col gap-3 md:flex-row">
          <Input value={traceId} onChange={(event) => setTraceId(event.target.value)} placeholder="Paste a trace ID from search or admin" />
          <Button onClick={() => setSubmittedTraceId(traceId)} disabled={!traceId}>
            Open trace
          </Button>
        </div>
        <p className="text-sm text-muted-foreground">Trace pages open from actual search runs so every step, connector call, and decision stays inspectable.</p>
      </Card>
      {trace ? (
        <>
          <Card className="grid gap-4 p-5 md:grid-cols-4">
            <div>
              <div className="text-sm text-muted-foreground">Query</div>
              <div className="mt-1 font-medium">{trace.query}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Status</div>
              <div className="mt-1 font-medium capitalize">{trace.status}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Results</div>
              <div className="mt-1 font-medium">{trace.final_result_count}</div>
            </div>
            <div>
              <div className="text-sm text-muted-foreground">Latency</div>
              <div className="mt-1 font-medium">{trace.total_latency_ms} ms</div>
            </div>
          </Card>
          <div className="grid gap-5 xl:grid-cols-[1.2fr,0.8fr]">
            <Card className="space-y-5 p-5">
              <div className="font-display text-xl font-semibold">Execution Timeline</div>
              {trace.steps.map((step, index) => {
                const Icon = icons[index % icons.length];
                return (
                  <div key={step.id} className="flex gap-4 rounded-3xl border border-border/70 p-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-muted">
                      <Icon className="h-4 w-4" />
                    </div>
                    <div className="flex-1 space-y-2">
                      <div className="flex items-center justify-between gap-3">
                        <div>
                          <div className="font-medium">{step.agent_name}</div>
                          <div className="text-sm text-muted-foreground">{step.step_name}</div>
                        </div>
                        <div className="text-sm text-muted-foreground">{step.confidence}</div>
                      </div>
                      <pre className="overflow-x-auto rounded-2xl bg-slate-950 p-3 text-xs text-slate-100">
                        {JSON.stringify(step.output_json, null, 2)}
                      </pre>
                    </div>
                  </div>
                );
              })}
            </Card>
            <Card className="space-y-4 p-5">
              <div className="font-display text-xl font-semibold">Connector Calls</div>
              {trace.connector_calls.map((call) => (
                <div key={call.id} className="rounded-3xl border border-border/70 p-4">
                  <div className="flex items-center justify-between">
                    <div className="font-medium capitalize">{call.connector_name}</div>
                    <div className="text-sm text-muted-foreground">{call.latency_ms} ms</div>
                  </div>
                  <pre className="mt-3 overflow-x-auto rounded-2xl bg-slate-950 p-3 text-xs text-slate-100">
                    {JSON.stringify(call.response_summary_json, null, 2)}
                  </pre>
                </div>
              ))}
            </Card>
          </div>
        </>
      ) : traceQuery.isError ? (
        <Card className="p-6 text-muted-foreground">Trace not available yet. Start a search first, then open its trace page from the result summary or admin dashboard.</Card>
      ) : null}
    </div>
  );
}
