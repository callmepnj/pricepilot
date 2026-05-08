"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { getBots, updateBot } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminBotSettingsPage() {
  const token = useAppStore((state) => state.adminToken);
  const queryClient = useQueryClient();
  const botsQuery = useQuery({
    queryKey: ["admin-bot-settings", token],
    queryFn: () => getBots(token ?? ""),
    enabled: Boolean(token)
  });
  const mutation = useMutation({
    mutationFn: ({ botName, enabled }: { botName: string; enabled: boolean }) => updateBot(token ?? "", botName, { enabled }),
    onSuccess: () => {
      toast.success("Bot updated");
      queryClient.invalidateQueries({ queryKey: ["admin-bot-settings", token] });
      queryClient.invalidateQueries({ queryKey: ["admin-bots", token] });
    }
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Bot settings</h1>
        <p className="mt-2 text-muted-foreground">Enable or disable bots and prepare the control surface for stricter timeout and cost policies.</p>
      </div>
      <div className="grid gap-4">
        {botsQuery.data?.bots.map((bot) => (
          <Card key={bot.id} className="flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="font-medium">{bot.name}</div>
              <div className="text-sm text-muted-foreground">
                Timeout {bot.timeout_ms} ms, fallback {bot.fallback_strategy}, max tokens {bot.max_tokens ?? 0}
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Input value={bot.timeout_ms} readOnly className="w-28" />
              <Button variant={bot.enabled ? "secondary" : "outline"} onClick={() => mutation.mutate({ botName: bot.name, enabled: !bot.enabled })}>
                {bot.enabled ? "Disable" : "Enable"}
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
