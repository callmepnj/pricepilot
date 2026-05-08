import React from "react";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { AgentTraceViewer } from "@/components/agent-trace-viewer";

vi.mock("@/lib/api", () => ({
  getAgentTrace: vi.fn(async () => ({
    id: "trace-1",
    query: "iphone 15",
    query_type: "text",
    status: "completed",
    final_result_count: 3,
    started_at: new Date().toISOString(),
    completed_at: new Date().toISOString(),
    total_latency_ms: 321,
    steps: [
      {
        id: "step-1",
        trace_id: "trace-1",
        agent_name: "QueryUnderstandingBot",
        step_name: "run",
        input_json: {},
        output_json: { intent: "product_search" },
        decision_json: {},
        confidence: 0.9,
        status: "success",
        latency_ms: 20,
        created_at: new Date().toISOString()
      }
    ],
    connector_calls: [],
    bot_runs: []
  }))
}));

describe("AgentTraceViewer", () => {
  it("renders the execution timeline", async () => {
    const queryClient = new QueryClient();
    render(
      <QueryClientProvider client={queryClient}>
        <AgentTraceViewer initialTraceId="trace-1" />
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Execution Timeline/i)).toBeInTheDocument();
    expect(screen.getByText(/QueryUnderstandingBot/i)).toBeInTheDocument();
  });
});
