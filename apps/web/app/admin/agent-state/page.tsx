"use client";

import { useSearchParams } from "next/navigation";

import { AgentTraceViewer } from "@/components/agent-trace-viewer";

export default function AdminAgentStatePage() {
  const searchParams = useSearchParams();
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Admin agent state</h1>
        <p className="mt-2 text-muted-foreground">Full trace viewer for bot and agent execution timelines, decisions, and connector activity.</p>
      </div>
      <AgentTraceViewer initialTraceId={searchParams.get("traceId") ?? undefined} />
    </div>
  );
}
