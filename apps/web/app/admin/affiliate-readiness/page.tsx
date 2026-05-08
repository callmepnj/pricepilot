"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { getAffiliateReadiness, updateAffiliateChecklist } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminAffiliateReadinessPage() {
  const token = useAppStore((state) => state.adminToken);
  const queryClient = useQueryClient();
  const readinessQuery = useQuery({
    queryKey: ["affiliate-readiness", token],
    queryFn: () => getAffiliateReadiness(token ?? ""),
    enabled: Boolean(token)
  });
  const mutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) => updateAffiliateChecklist(token ?? "", id, { status }),
    onSuccess: () => {
      toast.success("Checklist updated");
      queryClient.invalidateQueries({ queryKey: ["affiliate-readiness", token] });
    }
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Affiliate readiness</h1>
        <p className="mt-2 text-muted-foreground">Track legal, banking, identity, and site-preparation items without storing sensitive document files.</p>
      </div>
      <div className="grid gap-4">
        {readinessQuery.data?.checklist.map((item) => (
          <Card key={item.id} className="flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="font-medium">{item.item_name}</div>
              <div className="text-sm text-muted-foreground">{item.category} · {item.required_for}</div>
            </div>
            <div className="flex gap-2">
              <span className="rounded-full bg-muted px-3 py-2 text-sm">{item.status}</span>
              <Button variant="outline" onClick={() => mutation.mutate({ id: item.id, status: item.status === "completed" ? "pending" : "completed" })}>
                Toggle
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
