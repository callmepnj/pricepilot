"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { getIntegrationModes, updateIntegrationMode } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminIntegrationModesPage() {
  const token = useAppStore((state) => state.adminToken);
  const queryClient = useQueryClient();
  const modesQuery = useQuery({
    queryKey: ["integration-modes", token],
    queryFn: () => getIntegrationModes(token ?? ""),
    enabled: Boolean(token)
  });
  const mutation = useMutation({
    mutationFn: ({ marketplace, mode }: { marketplace: string; mode: string }) => updateIntegrationMode(token ?? "", marketplace, { mode, enabled: true }),
    onSuccess: () => {
      toast.success("Integration mode updated");
      queryClient.invalidateQueries({ queryKey: ["integration-modes", token] });
    }
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Integration modes</h1>
        <p className="mt-2 text-muted-foreground">Switch marketplaces across mock, no-affiliate, affiliate, partner-feed, or disabled modes without changing the UI.</p>
      </div>
      <div className="grid gap-4">
        {modesQuery.data?.map((mode) => (
          <Card key={String(mode.marketplace)} className="flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="font-medium capitalize">{String(mode.marketplace)}</div>
              <div className="text-sm text-muted-foreground">Current mode: {String(mode.mode)}</div>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => mutation.mutate({ marketplace: String(mode.marketplace), mode: "mock" })}>
                Mock
              </Button>
              <Button variant="outline" onClick={() => mutation.mutate({ marketplace: String(mode.marketplace), mode: "no_affiliate" })}>
                No affiliate
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
