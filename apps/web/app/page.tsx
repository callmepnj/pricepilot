import Link from "next/link";
import { ArrowRight, Bot, ChartColumnIncreasing, ImageIcon, Search, ShieldCheck, Sparkles, Store } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

const marketplaces = ["Amazon", "Flipkart", "Myntra", "JioMart", "BigBasket", "Blinkit", "Zepto", "Nykaa"];

export default function HomePage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 lg:px-8 lg:py-16">
      <section className="relative overflow-hidden rounded-[2.5rem] border border-border/70 bg-mesh p-8 shadow-spotlight lg:p-12">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgba(245,158,11,0.16),transparent_26%),radial-gradient(circle_at_80%_10%,rgba(8,145,178,0.16),transparent_28%)]" />
        <div className="relative grid gap-10 lg:grid-cols-[1.15fr,0.85fr]">
          <div className="space-y-6">
            <Badge tone="accent">AI Shopping Intelligence</Badge>
            <div className="space-y-4">
              <h1 className="font-display text-4xl font-bold tracking-tight lg:text-6xl">DealLens AI</h1>
              <p className="max-w-2xl text-lg text-muted-foreground lg:text-xl">
                The AI Shopping Search Engine for Everything. Search by text or image and compare prices, ratings, delivery, reviews, sellers, and availability across marketplaces.
              </p>
            </div>
            <div className="rounded-[2rem] border border-border/70 bg-background/80 p-3">
              <div className="flex flex-col gap-3 lg:flex-row">
                <div className="flex flex-1 items-center gap-3 rounded-[1.5rem] bg-muted/50 px-4 py-3 text-sm text-muted-foreground">
                  <Search className="h-5 w-5" />
                  best running shoes under 3000
                </div>
                <Link href="/search">
                  <Button size="lg" className="w-full lg:w-auto">
                    Search deals
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Button>
                </Link>
                <Link href="/image-search">
                  <Button variant="outline" size="lg" className="w-full lg:w-auto">
                    <ImageIcon className="mr-2 h-4 w-4" />
                    Image upload
                  </Button>
                </Link>
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              {marketplaces.map((name) => (
                <Badge key={name}>{name}</Badge>
              ))}
            </div>
          </div>
          <Card className="grid gap-4 bg-slate-950/95 p-6 text-slate-100">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-slate-400">Best deal surfaced</div>
                <div className="mt-1 font-display text-2xl font-bold">Apple iPhone 15 128GB Black</div>
              </div>
              <Badge tone="success">Deal Score 91</Badge>
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              {[
                ["Lowest effective price", "Flipkart at Rs 70,490"],
                ["Fastest delivery", "Croma same-day"],
                ["Trusted seller", "Appario Retail"],
                ["Price history signal", "Near 30-day low"]
              ].map(([label, value]) => (
                <div key={label} className="rounded-3xl border border-white/10 bg-white/5 p-4">
                  <div className="text-sm text-slate-400">{label}</div>
                  <div className="mt-1 font-medium">{value}</div>
                </div>
              ))}
            </div>
            <div className="rounded-3xl border border-emerald-500/20 bg-emerald-500/10 p-4">
              <div className="text-sm text-emerald-300">Why it ranked first</div>
              <p className="mt-2 text-sm text-slate-200">
                Lowest effective price, strong seller trust, stable price history, and high review confidence across multiple marketplaces.
              </p>
            </div>
          </Card>
        </div>
      </section>

      <section className="mt-14 grid gap-5 lg:grid-cols-4">
        {[
          { icon: Bot, title: "How it works", copy: "Query understanding, marketplace planning, normalization, deduplication, scoring, and transparent trace logging." },
          { icon: Store, title: "Marketplace coverage", copy: "MVP supports mocked Amazon, Flipkart, Myntra, JioMart, BigBasket, Blinkit, and Zepto connectors." },
          { icon: ChartColumnIncreasing, title: "Price intelligence", copy: "Track 30-day movement, detect suspicious discounts, and surface timing signals for buy or wait." },
          { icon: ShieldCheck, title: "Compliance-first", copy: "No scraping or bypassing. Connectors are ready for official APIs, feeds, affiliate programs, and licensed providers." }
        ].map((item) => (
          <Card key={item.title} className="space-y-4 p-6">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-muted">
              <item.icon className="h-5 w-5" />
            </div>
            <div className="font-display text-xl font-semibold">{item.title}</div>
            <p className="text-sm text-muted-foreground">{item.copy}</p>
          </Card>
        ))}
      </section>

      <section className="mt-14 grid gap-6 lg:grid-cols-2">
        <Card className="space-y-5 p-6">
          <div className="font-display text-2xl font-semibold">Price history demo</div>
          <p className="text-muted-foreground">
            DealLens AI separates a genuine drop from a noisy markdown. Every ranked offer includes price-history context and a transparent scoring explanation.
          </p>
          <div className="grid gap-3 sm:grid-cols-3">
            {[
              ["Current price", "Rs 70,490"],
              ["30-day low", "Rs 69,990"],
              ["Recommendation", "Buy now"]
            ].map(([label, value]) => (
              <div key={label} className="rounded-3xl bg-muted/50 p-4">
                <div className="text-sm text-muted-foreground">{label}</div>
                <div className="mt-1 font-semibold">{value}</div>
              </div>
            ))}
          </div>
        </Card>
        <Card className="space-y-5 p-6">
          <div className="font-display text-2xl font-semibold">Deal score explanation</div>
          <div className="grid gap-3">
            {[
              ["Price", "25%"],
              ["Rating + reviews", "25%"],
              ["Delivery + seller trust", "25%"],
              ["Returns + warranty + history", "25%"]
            ].map(([label, value]) => (
              <div key={label} className="flex items-center justify-between rounded-3xl border border-border/60 p-4">
                <span>{label}</span>
                <span className="font-semibold">{value}</span>
              </div>
            ))}
          </div>
        </Card>
      </section>

      <section className="mt-14 rounded-[2.5rem] border border-border/70 bg-card/70 p-8">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="font-display text-3xl font-semibold">Built for AI-assisted shopping decisions</div>
            <p className="mt-2 max-w-3xl text-muted-foreground">
              Compare products, save items, track prices, inspect agent traces, and prepare the integration layer for real marketplace partnerships later.
            </p>
          </div>
          <Link href="/search">
            <Button size="lg">Start the MVP journey</Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
