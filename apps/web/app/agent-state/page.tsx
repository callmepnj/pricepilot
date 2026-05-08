import { AgentTraceViewer } from "@/components/agent-trace-viewer";

export default async function AgentStatePage({
  searchParams
}: {
  searchParams: Promise<{ traceId?: string }>;
}) {
  const params = await searchParams;
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Agent trace viewer</h1>
        <p className="mt-2 text-muted-foreground">
          Inspect query parsing, marketplace planning, normalization, deduplication, scoring, connector calls, and final ranking decisions.
        </p>
      </div>
      <AgentTraceViewer initialTraceId={params.traceId} />
    </div>
  );
}
