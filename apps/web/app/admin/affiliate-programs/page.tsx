"use client";

import { useQuery } from "@tanstack/react-query";

import { Card } from "@/components/ui/card";
import { getAffiliatePrograms } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminAffiliateProgramsPage() {
  const token = useAppStore((state) => state.adminToken);
  const query = useQuery({
    queryKey: ["affiliate-programs", token],
    queryFn: () => getAffiliatePrograms(token ?? ""),
    enabled: Boolean(token)
  });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-4xl font-semibold">Affiliate programs</h1>
        <p className="mt-2 text-muted-foreground">Monitor application state, integration mode, and readiness for marketplace or network affiliate programs.</p>
      </div>
      <div className="grid gap-4">
        {query.data?.map((program) => (
          <Card key={program.id} className="grid gap-4 p-5 md:grid-cols-4">
            <div>
              <div className="font-medium">{program.program_name}</div>
              <div className="text-sm text-muted-foreground">{program.marketplace}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Status</div>
              <div>{program.application_status}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Mode</div>
              <div>{program.integration_mode}</div>
            </div>
            <div className="text-sm">
              <div className="text-muted-foreground">Affiliate tag</div>
              <div>{program.affiliate_tag ?? "Not configured"}</div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
