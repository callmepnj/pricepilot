"use client";

import type { AffiliateLinkRecord } from "@deallens/shared";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, FlaskConical, Trash2 } from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import { toast } from "sonner";

import { AdminNav } from "@/components/admin/admin-nav";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  createAffiliateLink,
  deleteAffiliateLink,
  getAffiliateLinks,
  testAffiliateLink,
  updateAffiliateLink
} from "@/lib/api";
import { useAppStore } from "@/store/app-store";

const networks = ["EarnKaro", "Amazon Associates", "Flipkart Affiliate", "Other"];
const statuses = ["active", "missing", "broken", "disabled"];

const emptyForm = {
  marketplace: "flipkart",
  product_title: "",
  original_url: "",
  affiliate_network: "EarnKaro",
  affiliate_url: "",
  status: "active",
  notes: ""
};

export default function AffiliateLinksPage() {
  const token = useAppStore((state) => state.adminToken);
  const queryClient = useQueryClient();
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [marketplaceFilter, setMarketplaceFilter] = useState("all");
  const [networkFilter, setNetworkFilter] = useState("all");
  const [testUrl, setTestUrl] = useState("https://www.amazon.in/dp/B0CHX1W1XY");
  const [testMarketplace, setTestMarketplace] = useState("amazon");
  const [testResult, setTestResult] = useState<string | null>(null);

  const linksQuery = useQuery({
    queryKey: ["admin-affiliate-links", token],
    queryFn: () => getAffiliateLinks(token ?? ""),
    enabled: Boolean(token)
  });

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["admin-affiliate-links"] });

  const saveMutation = useMutation({
    mutationFn: () => {
      const payload = {
        ...form,
        affiliate_url: form.affiliate_url.trim() || null,
        product_title: form.product_title.trim() || null,
        notes: form.notes.trim() || null
      };
      return editingId ? updateAffiliateLink(token ?? "", editingId, payload) : createAffiliateLink(token ?? "", payload);
    },
    onSuccess: () => {
      toast.success(editingId ? "Affiliate link updated" : "Affiliate link saved");
      setForm(emptyForm);
      setEditingId(null);
      invalidate();
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : "Unable to save affiliate link")
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteAffiliateLink(token ?? "", id),
    onSuccess: () => {
      toast.success("Affiliate link disabled");
      invalidate();
    }
  });

  const testMutation = useMutation({
    mutationFn: () => testAffiliateLink(token ?? "", { marketplace: testMarketplace, original_url: testUrl }),
    onSuccess: (result) => {
      setTestResult(result.resolved_url);
      toast.success("Affiliate test resolved");
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : "Affiliate test failed")
  });

  const links = useMemo(() => linksQuery.data?.links ?? [], [linksQuery.data?.links]);
  const filteredLinks = useMemo(
    () =>
      links.filter((link) => {
        const marketplaceOk = marketplaceFilter === "all" || link.marketplace.toLowerCase() === marketplaceFilter.toLowerCase();
        const networkOk = networkFilter === "all" || link.affiliate_network === networkFilter;
        return marketplaceOk && networkOk;
      }),
    [links, marketplaceFilter, networkFilter]
  );

  const marketplaces = Array.from(new Set(links.map((link) => link.marketplace))).sort();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form.original_url.startsWith("http")) {
      toast.error("Original URL must be a valid http(s) URL");
      return;
    }
    if (form.affiliate_network === "EarnKaro" && !form.affiliate_url.trim()) {
      toast.error("Paste the EarnKaro Profit Link in affiliate_url");
      return;
    }
    saveMutation.mutate();
  }

  function startEdit(link: AffiliateLinkRecord) {
    setEditingId(link.id);
    setForm({
      marketplace: link.marketplace,
      product_title: link.product_title ?? "",
      original_url: link.original_url,
      affiliate_network: link.affiliate_network,
      affiliate_url: link.affiliate_url ?? "",
      status: link.status,
      notes: link.notes ?? ""
    });
  }

  return (
    <main className="container py-10">
      <AdminNav />
      <div className="mb-8 space-y-2">
        <h1 className="font-display text-3xl font-bold">Affiliate Links</h1>
        <p className="max-w-3xl text-muted-foreground">
          Amazon links are generated automatically using your configured Associate Tag. For EarnKaro, create a Profit Link inside EarnKaro,
          then paste it here so Buy buttons can use it safely.
        </p>
      </div>

      {!token ? (
        <Card className="p-6 text-muted-foreground">Login from the admin dashboard to manage affiliate links.</Card>
      ) : (
        <div className="grid gap-6 xl:grid-cols-[420px_1fr]">
          <div className="space-y-6">
            <Card className="space-y-4 p-5">
              <h2 className="font-display text-xl font-semibold">{editingId ? "Edit affiliate link" : "Add affiliate link"}</h2>
              <form className="space-y-3" onSubmit={handleSubmit}>
                <Input value={form.marketplace} onChange={(event) => setForm({ ...form, marketplace: event.target.value })} placeholder="marketplace" />
                <Input value={form.product_title} onChange={(event) => setForm({ ...form, product_title: event.target.value })} placeholder="Product title" />
                <Input value={form.original_url} onChange={(event) => setForm({ ...form, original_url: event.target.value })} placeholder="Original seller URL" />
                <select
                  className="w-full rounded-full border border-input bg-background px-4 py-3 text-sm"
                  value={form.affiliate_network}
                  onChange={(event) => setForm({ ...form, affiliate_network: event.target.value })}
                >
                  {networks.map((network) => (
                    <option key={network}>{network}</option>
                  ))}
                </select>
                <Input value={form.affiliate_url} onChange={(event) => setForm({ ...form, affiliate_url: event.target.value })} placeholder="Affiliate URL or EarnKaro Profit Link" />
                <select
                  className="w-full rounded-full border border-input bg-background px-4 py-3 text-sm"
                  value={form.status}
                  onChange={(event) => setForm({ ...form, status: event.target.value })}
                >
                  {statuses.map((status) => (
                    <option key={status}>{status}</option>
                  ))}
                </select>
                <Input value={form.notes} onChange={(event) => setForm({ ...form, notes: event.target.value })} placeholder="Notes" />
                <div className="flex gap-2">
                  <Button type="submit" disabled={saveMutation.isPending}>
                    <CheckCircle2 className="mr-2 h-4 w-4" />
                    {editingId ? "Update" : "Save"}
                  </Button>
                  {editingId ? (
                    <Button type="button" variant="outline" onClick={() => { setEditingId(null); setForm(emptyForm); }}>
                      Cancel
                    </Button>
                  ) : null}
                </div>
              </form>
            </Card>

            <Card className="space-y-3 p-5">
              <h2 className="font-display text-xl font-semibold">Test link resolver</h2>
              <Input value={testMarketplace} onChange={(event) => setTestMarketplace(event.target.value)} placeholder="amazon" />
              <Input value={testUrl} onChange={(event) => setTestUrl(event.target.value)} placeholder="https://www.amazon.in/dp/B0CHX1W1XY" />
              <Button type="button" onClick={() => testMutation.mutate()} disabled={testMutation.isPending}>
                <FlaskConical className="mr-2 h-4 w-4" />
                Test affiliate link
              </Button>
              {testResult ? <p className="break-all rounded-2xl bg-muted p-3 text-xs text-muted-foreground">{testResult}</p> : null}
            </Card>
          </div>

          <Card className="p-5">
            <div className="mb-4 flex flex-wrap gap-3">
              <select className="rounded-full border border-input bg-background px-4 py-2 text-sm" value={marketplaceFilter} onChange={(event) => setMarketplaceFilter(event.target.value)}>
                <option value="all">All marketplaces</option>
                {marketplaces.map((marketplace) => (
                  <option key={marketplace} value={marketplace}>{marketplace}</option>
                ))}
              </select>
              <select className="rounded-full border border-input bg-background px-4 py-2 text-sm" value={networkFilter} onChange={(event) => setNetworkFilter(event.target.value)}>
                <option value="all">All networks</option>
                {networks.map((network) => (
                  <option key={network} value={network}>{network}</option>
                ))}
              </select>
            </div>
            <div className="space-y-3">
              {filteredLinks.length === 0 ? (
                <div className="rounded-3xl border border-dashed p-8 text-center text-muted-foreground">
                  No manual affiliate links yet. Amazon still resolves automatically from the Associate Tag.
                </div>
              ) : (
                filteredLinks.map((link) => (
                  <div key={link.id} className="rounded-3xl border border-border/70 p-4">
                    <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <div className="font-semibold">{link.product_title || link.marketplace}</div>
                        <div className="text-xs text-muted-foreground">{link.marketplace} · {link.affiliate_network} · {link.status}</div>
                      </div>
                      <div className="flex gap-2">
                        <Button size="sm" variant="outline" onClick={() => startEdit(link)}>Edit</Button>
                        <Button size="sm" variant="outline" onClick={() => deleteMutation.mutate(link.id)}>
                          <Trash2 className="mr-2 h-4 w-4" />
                          Disable
                        </Button>
                      </div>
                    </div>
                    <div className="space-y-1 text-xs text-muted-foreground">
                      <div className="break-all">Original: {link.original_url}</div>
                      <div className="break-all">Affiliate: {link.affiliate_url || "System generated or not configured"}</div>
                      {link.notes ? <div>Notes: {link.notes}</div> : null}
                    </div>
                  </div>
                ))
              )}
            </div>
          </Card>
        </div>
      )}
    </main>
  );
}
