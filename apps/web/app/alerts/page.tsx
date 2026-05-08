"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { createAlert, deleteAlert, getAlerts } from "@/lib/api";

export default function AlertsPage() {
  const searchParams = useSearchParams();
  const [productId, setProductId] = useState(searchParams.get("product") ?? "prod-iphone-15-128-black");
  const [targetPrice, setTargetPrice] = useState("68000");
  const [email, setEmail] = useState("demo@deallens.ai");
  const queryClient = useQueryClient();
  const alertsQuery = useQuery({
    queryKey: ["alerts"],
    queryFn: getAlerts
  });
  const createMutation = useMutation({
    mutationFn: () => createAlert({ product_id: productId, target_price: Number(targetPrice), email, notification_type: "email" }),
    onSuccess: () => {
      toast.success("Price alert created");
      queryClient.invalidateQueries({ queryKey: ["alerts"] });
    }
  });
  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteAlert(id),
    onSuccess: () => {
      toast.success("Alert removed");
      queryClient.invalidateQueries({ queryKey: ["alerts"] });
    }
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Price alerts</h1>
        <p className="mt-2 text-muted-foreground">Track a target price and keep the alert memory lightweight, non-sensitive, and user-clearable.</p>
      </div>
      <div className="grid gap-6 xl:grid-cols-[420px,1fr]">
        <Card className="space-y-4 p-6">
          <div className="font-display text-2xl font-semibold">Create an alert</div>
          <Input value={productId} onChange={(event) => setProductId(event.target.value)} placeholder="Product ID" />
          <Input value={targetPrice} onChange={(event) => setTargetPrice(event.target.value)} placeholder="Target price" />
          <Input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" />
          <Button className="w-full" onClick={() => createMutation.mutate()}>
            Track price
          </Button>
        </Card>
        <div className="space-y-4">
          {alertsQuery.data?.map((alert) => (
            <Card key={alert.id} className="flex flex-col gap-3 p-5 md:flex-row md:items-center md:justify-between">
              <div>
                <div className="font-medium">{alert.product_id}</div>
                <div className="text-sm text-muted-foreground">
                  Target Rs {alert.target_price} via {alert.notification_type}
                </div>
              </div>
              <Button variant="outline" onClick={() => deleteMutation.mutate(alert.id)}>
                Delete
              </Button>
            </Card>
          )) ?? <Card className="p-5">No alerts yet.</Card>}
        </div>
      </div>
    </div>
  );
}
